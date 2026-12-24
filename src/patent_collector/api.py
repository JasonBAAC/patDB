"""Offline-first API contracts. No live transport is enabled in this release."""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol
from datetime import date
import json
import time
import xml.etree.ElementTree as ET
from .core import CoreError, ErrorCode, Classification, atomic_create, safe_path, sha256_bytes, normalize_date

@dataclass(frozen=True)
class Request:
    provider: str
    operation: str
    method: str
    path: str
    params: dict = field(default_factory=dict, repr=False)
    body: dict | None = field(default=None, repr=False)
    headers: dict = field(default_factory=dict, repr=False)

@dataclass(frozen=True)
class Response:
    status: int
    body: bytes = field(repr=False)
    headers: dict = field(default_factory=dict, repr=False)

class Transport(Protocol):
    def __call__(self, request: Request, timeout: float) -> Response: ...

class OfflineTransport:
    def __init__(self, responses): self.responses=iter(responses); self.calls=[]
    def __call__(self, request, timeout):
        self.calls.append(request)
        item=next(self.responses)
        if isinstance(item, Exception): raise item
        return item

class _NoRedirect(__import__('urllib.request').request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs): return None  # Q226-D: never follow redirects


class HttpTransport:
    """Live HTTP transport. HTTPS with certificate verification by default (Q225-D); plain HTTP only
    for hosts listed in http_exceptions. Requests stay on the registered provider host, scheme and
    port, and redirects are never followed (Q226-D). Off unless a Client is built with live=True."""
    def __init__(self, bases, *, http_exceptions=frozenset()):
        from urllib.parse import urlsplit
        import ssl, urllib.request
        self.bases = {}
        for provider, base in bases.items():
            u = urlsplit(base)
            if u.scheme not in ('https', 'http') or not u.hostname or u.path not in ('', '/') or u.query or u.username or u.password:
                raise CoreError(ErrorCode.CONFIG)
            if u.scheme == 'http' and u.hostname not in http_exceptions: raise CoreError(ErrorCode.CONFIG)
            self.bases[provider] = u
        self.opener = urllib.request.build_opener(_NoRedirect, urllib.request.HTTPSHandler(context=ssl.create_default_context()))

    def __call__(self, request, timeout):
        from urllib.parse import urlencode, urlunsplit
        import urllib.error, urllib.request
        base = self.bases.get(request.provider)
        if base is None: raise CoreError(ErrorCode.CONFIG)
        path = request.path
        if not path.startswith('/') or path.startswith('//') or '..' in path.split('/') or '?' in path or '#' in path or '\\' in path:
            raise CoreError(ErrorCode.INPUT)
        if request.method != 'GET' or request.body is not None: raise CoreError(ErrorCode.INPUT)
        url = urlunsplit((base.scheme, base.netloc, path, urlencode(request.params), ''))
        req = urllib.request.Request(url, headers=dict(request.headers), method='GET')
        try:
            with self.opener.open(req, timeout=timeout) as r:
                return Response(r.status, r.read(), dict(r.headers))
        except urllib.error.HTTPError as e:
            return Response(e.code, e.read() or b'', dict(e.headers or {}))
        except urllib.error.URLError as e:
            raise ConnectionError(type(e.reason).__name__) from None


class Quota:
    """Conservative in-memory budget; no automatic reset or persistence."""
    def __init__(self, limit=1_200_000):
        if limit < 1: raise ValueError('Invalid limit')
        self.limit=limit; self.used=0
    def consume(self):
        if self.used>=self.limit: raise CoreError(ErrorCode.QUOTA)
        self.used+=1

class Client:
    def __init__(self, transport, root: Path, minimum=10_000_000_000, *, quota=None, sleep=time.sleep, attempts=3, timeout=30, live=False):
        if not (isinstance(transport, OfflineTransport) or (live is True and isinstance(transport, HttpTransport))): raise CoreError(ErrorCode.GATE)
        if attempts<1 or timeout<=0: raise ValueError('Invalid retry configuration')
        self.transport=transport; self.root=root; self.minimum=minimum
        self.quota=quota if quota is not None else Quota(); self.sleep=sleep; self.attempts=attempts; self.timeout=timeout
    def send(self, req):
        for i in range(self.attempts):
            if req.provider=='USPTO' and req.operation=='documents': self.quota.consume()
            try: res=self.transport(req,self.timeout)
            except (TimeoutError, ConnectionError): res=None
            if res is not None:
                from .storage import save_manifest
                self.last_manifest=save_manifest(self.root,res.body,req.provider,req.operation,res.status,self.minimum)
                if 200<=res.status<300: return res.body
                if res.status in (401,403): raise CoreError(ErrorCode.AUTH)
                if res.status not in (408,429,500,502,503,504): raise CoreError(ErrorCode.API)
            if i+1<self.attempts:
                delay=2**i
                if res is not None:
                    retry=next((v for k,v in res.headers.items() if k.lower()=='retry-after'),'')
                    if str(retry).isdigit(): delay=max(delay,int(retry))
                    if delay>120: raise CoreError(ErrorCode.QUOTA if res.status==429 else ErrorCode.API)
                self.sleep(delay)
        raise CoreError(ErrorCode.QUOTA if res is not None and res.status==429 else ErrorCode.API)

class Kipris:
    def __init__(self, client, key): self.client=client; self.key=key
    def cpc(self, application_number):
        if not application_number.isascii() or not application_number.isdigit(): raise CoreError(ErrorCode.INPUT)
        if not self.key: raise CoreError(ErrorCode.AUTH)
        raw=self.client.send(Request('KIPRIS','cpc','GET','/openapi/rest/patUtiModInfoSearchSevice/patentCpcInfo',{'applicationNumber':application_number,'accessKey':self.key}))
        return parse_cpc(raw)

def parse_cpc(raw):
    try: raw.decode("utf-8")
    except UnicodeError: raise CoreError(ErrorCode.VALIDATION) from None
    if b"\x00" in raw: raise CoreError(ErrorCode.VALIDATION)
    if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper(): raise CoreError(ErrorCode.VALIDATION)
    try: root=ET.fromstring(raw)
    except ET.ParseError: raise CoreError(ErrorCode.VALIDATION) from None
    if root.tag!='response': raise CoreError(ErrorCode.VALIDATION)
    code=root.findtext('header/resultCode')
    if code not in ('', '00', '0'): raise CoreError(ErrorCode.API)
    items=root.find('body/items')
    if items is None: raise CoreError(ErrorCode.VALIDATION)
    out=[]
    for item in items.findall('patentCpcInfo'):
        code=item.findtext('CooperativepatentclassificationNumber')
        if not code or not code.strip(): raise CoreError(ErrorCode.VALIDATION)
        out.append(Classification(code,item.findtext('CooperativepatentclassificationDate')))
    return tuple(out)

class Uspto:
    def __init__(self, client, key): self.client=client; self.key=key
    def _headers(self):
        if not self.key: raise CoreError(ErrorCode.AUTH)
        return {'X-API-KEY':self.key,'Accept':'application/json'}
    def search(self, start, end, *, offset=0, limit=100):
        a,b=normalize_date(start),normalize_date(end)
        if a is None or b is None or a>b or offset<0 or not 1<=limit<=100: raise CoreError(ErrorCode.INPUT)
        # Candidate request shape, not a verified provider contract.
        body={'rangeFilters':[{'field':'applicationMetaData.earliestPublicationDate','valueFrom':a.isoformat(),'valueTo':b.isoformat()}],'pagination':{'offset':offset,'limit':limit}}
        return self._json(Request('USPTO','search','POST','',body=body,headers=self._headers()))
    def pages(self,start,end,*,limit=100,max_pages=100):
        if max_pages<1: raise CoreError(ErrorCode.INPUT)
        for i in range(max_pages):
            page=self.search(start,end,offset=i*limit,limit=limit)
            rows=page.get('patentFileWrapperDataBag')
            if not isinstance(rows,list) or len(rows)>limit: raise CoreError(ErrorCode.VALIDATION)
            yield rows
            if len(rows)<limit: return
        raise CoreError(ErrorCode.PARTIAL)
    def documents(self, application_number):
        if not application_number.isascii() or not application_number.isdigit(): raise CoreError(ErrorCode.INPUT)
        return self._json(Request('USPTO','documents','GET','',params={'applicationNumber':application_number},headers=self._headers()))
    def _json(self,req):
        try: data=json.loads(self.client.send(req))
        except (ValueError,UnicodeError): raise CoreError(ErrorCode.VALIDATION) from None
        if not isinstance(data,dict): raise CoreError(ErrorCode.VALIDATION)
        return data
