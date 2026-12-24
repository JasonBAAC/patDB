import json
import pytest
from pathlib import Path
from test_parser_storage import RAW
from patent_collector.providers import UsptoFixture, KiprisCpcAdapter, ingest_cpc, asset_manifest
from patent_collector.api import Client, OfflineTransport, Response, Kipris
from patent_collector.storage import Store

def test_us_adapter():
    assert UsptoFixture().parse(RAW)['identifier']['country']=='US'

def test_cpc_revision(tmp_path):
    raw=Path('tests/fixtures/kr_cpc.xml').read_bytes()
    client=Client(OfflineTransport([Response(200,raw)]*2),tmp_path,minimum=0)
    adapter=KiprisCpcAdapter(Kipris(client,'fixture'))
    for _ in range(2):
        assert ingest_cpc(tmp_path,adapter,'1020060118886',2006,0)==1
    s=Store(tmp_path,'KR',2006)
    try:
        # CPC is an application-scoped dataset, kept apart from the document row (DEC-002)
        assert s.db.execute('SELECT COUNT(*) FROM document_revision').fetchone()==(0,)
        row=s.db.execute("SELECT payload FROM application_dataset WHERE application_key='KR1020060118886' AND is_current=1").fetchone()
        assert json.loads(row[0])['classifications'][0]['role'] is None
    finally: s.close()

def test_asset_manifest(tmp_path):
    (tmp_path/'a.TIF').write_bytes(b'fixture')
    rows=asset_manifest({'assets':[{'tag':'img','attributes':{'file':'a.TIF'}},{'tag':'us-chemistry','attributes':{'mol-file':'missing.MOL'}}]},tmp_path)
    assert [r['status'] for r in rows]==['PRESENT','MISSING']
    assert len(rows[0]['sha256'])==64

def test_asset_escape(tmp_path):
    with pytest.raises(ValueError): asset_manifest({'assets':[{'tag':'img','attributes':{'file':'../x'}}]},tmp_path)
