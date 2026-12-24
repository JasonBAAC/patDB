"""Offline XML extraction; preserve mixed content as XML and ordered text."""
import re
import xml.etree.ElementTree as ET
from .core import DocumentId, normalize_date, sha256_bytes, CoreError, ErrorCode
from .api import parse_cpc
from dataclasses import asdict

def parse_xml(raw, *, allow_external_dtd=False):
    try:
        raw.decode('utf-8')
        if allow_external_dtd:
            raw=re.sub(rb"\A((?:<\?xml[^?]*\?>)?\s*)<!DOCTYPE\s+(us-patent-grant|us-patent-application)\s+(?:SYSTEM\s+['\"][^'\"<>\[\]]+['\"]|PUBLIC\s+['\"][^'\"<>\[\]]+['\"]\s+['\"][^'\"<>\[\]]+['\"])\s*>", rb"\1", raw, count=1)
        if b'\x00'  in raw or b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper(): raise ValueError()
        return ET.fromstring(raw, parser=ET.XMLParser(target=ET.TreeBuilder(insert_pis=True, insert_comments=True)))
    except (ValueError, ET.ParseError): raise CoreError(ErrorCode.VALIDATION) from None

def text(node):
    if node is None: return None
    return ''.join(node.itertext()) if len(node)==0 else (node.text or '')+''.join((text(c) if isinstance(c.tag,str) else '')+(c.tail or '') for c in node)

def xml(node):
    return ET.tostring(node, encoding='unicode') if node is not None else None

def cpc_roles(bib):
    """Q61-D: role from main-cpc / further-cpc ancestry (원문 9261~9262); otherwise absent (None)."""
    roles={}
    for tag,role in (('main-cpc','MAIN'),('further-cpc','FURTHER')):
        for group in bib.iter(tag):
            for n in group.iter('classification-cpc'): roles[id(n)]=role
    return roles

def parse_uspto(raw, *, allow_external_dtd=False):
    root=parse_xml(raw, allow_external_dtd=allow_external_dtd)
    if root.tag not in ('us-patent-grant','us-patent-application'): raise CoreError(ErrorCode.VALIDATION)
    bib=root.find('us-bibliographic-data-grant' if root.tag.endswith('grant') else 'us-bibliographic-data-application')
    if bib is None: raise CoreError(ErrorCode.VALIDATION)
    pub=bib.find('publication-reference/document-id')
    if pub is None: raise CoreError(ErrorCode.VALIDATION)
    try:
        ident=DocumentId(pub.findtext('country') or '',pub.findtext('doc-number') or '',pub.findtext('kind'))
        day=normalize_date(pub.findtext('date'))
    except ValueError: raise CoreError(ErrorCode.VALIDATION) from None
    desc=root.find('description')
    roles=cpc_roles(bib)
    claims=[]
    for c in root.findall('claims/claim'):
        claims.append({'number':c.get('num'),'id':c.get('id'),'text':text(c),'xml':xml(c),'references':[r.get('idref') for r in c.iter('claim-ref')], 'status':None})
    return {'identifier':asdict(ident),'source_provider':'USPTO','document_type':'GRANT' if root.tag=='us-patent-grant' else 'PUBLICATION','raw_sha256':sha256_bytes(raw),'publication_date':day.isoformat() if day else None,'title':text(bib.find('invention-title')),'abstract':text(root.find('abstract')),'abstract_xml':xml(root.find('abstract')),'claims':claims,'description_xml':xml(desc),'sections':[{'tag':n.tag,'attributes':dict(n.attrib),'text':text(n),'xml':xml(n)} for n in desc if isinstance(n.tag,str)] if desc is not None else [],'application_reference': {k:bib.findtext('application-reference/document-id/'+k) for k in ('country','doc-number','kind','date')},'bibliography_xml':xml(bib),'parties':[{ 'tag':n.tag,'xml':xml(n)} for n in bib.iter() if n.tag in ('applicant','assignee','inventor')],'classifications':[{'tag':n.tag,'xml':xml(n),'role':roles.get(id(n))} for n in bib.iter() if n.tag in ('classification-ipcr','classification-cpc','classification-ipc','classification-national')],'assets':[{'tag':n.tag,'attributes':dict(n.attrib)} for n in root.iter() if n.tag in ('img','us-chemistry','sequence-list')],'references':[{'tag':n.tag,'attributes':dict(n.attrib),'text':text(n)} for n in root.iter() if n.tag in ('claim-ref','figref') or 'idref' in n.attrib]}

def parse_kipris_cpc(raw):
    return [dict(asdict(c),code=c.code,version=c.version) for c in parse_cpc(raw)]
