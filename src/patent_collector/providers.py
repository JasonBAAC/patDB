"""Offline provider adapters; CPC is a separate application-scoped dataset."""
from typing import Protocol
from pathlib import Path
from dataclasses import asdict
from .parser import parse_uspto
from .core import safe_path, sha256_file
from .storage import Store

class DocumentAdapter(Protocol):
    def parse(self, raw: bytes) -> dict: ...

class UsptoFixture:
    def parse(self, raw):
        return parse_uspto(raw, allow_external_dtd=True)

def cpc_cell(classifications):
    """Owner decision 2026-12-24: CPC codes in one cell joined by '|'. Codes cleaned per Q55-KR-CPC
    (whitespace removed), response order kept, exact duplicate codes dropped; None when empty."""
    seen=[]
    for c in classifications:
        if c.code not in seen: seen.append(c.code)
    return '|'.join(seen) or None

class KiprisCpcAdapter:
    def __init__(self, api): self.api=api
    def fetch(self, application_number):
        codes=self.api.cpc(application_number)
        manifest=self.api.client.last_manifest
        return {'identifier':{'country':'KR','number':application_number,'kind_code':'CPC'},'source_provider':'KIPRIS','raw_sha256':manifest['raw_sha256'],'dataset':'application_cpc','cpc':cpc_cell(codes),'classifications':[dict(asdict(c),code=c.code,version=c.version) for c in codes]}, manifest

def ingest_cpc(root, adapter, application_number, year, minimum=10_000_000_000):
    record, manifest=adapter.fetch(application_number)
    raw=safe_path(Path(root),manifest['raw_path']).read_bytes()
    store=Store(root,'KR',year,minimum=minimum)
    try:
        rev=store.put(record,raw)
        from .canonical import publish_current
        from .storage import application_key
        publish_current(root,store,application_key(record),f'cpc:{year}',minimum)
        return rev
    finally: store.close()

def asset_manifest(record, directory):
    """Inventory only; never downloads or deletes assets."""
    rows=[]
    for asset in record.get('assets',[]):
        for key in ('file','cdx-file','mol-file'):
            name=asset['attributes'].get(key)
            if not name: continue
            path=safe_path(Path(directory),name)
            present=path.is_file()
            rows.append({'tag':asset['tag'],'attribute':key,'source_name':name,'status':'PRESENT' if present else 'MISSING','sha256':sha256_file(path) if present else None,'size':path.stat().st_size if present else None})
    return rows
