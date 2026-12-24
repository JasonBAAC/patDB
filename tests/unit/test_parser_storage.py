import pytest
from patent_collector.parser import parse_uspto, parse_xml, parse_kipris_cpc
from patent_collector.storage import Store, save_manifest
from patent_collector.core import CoreError
from pathlib import Path
RAW=b'''<us-patent-grant><us-bibliographic-data-grant><publication-reference><document-id><country>US</country><doc-number>12674003</doc-number><kind>B2</kind><date>20260707</date></document-id></publication-reference><application-reference appl-type="utility"><document-id><country>US</country><doc-number>17/123,456</doc-number><date>20220101</date></document-id></application-reference><invention-title>Test</invention-title></us-bibliographic-data-grant><description><heading>Detail</heading><p id="p1">NH<sub>2</sub><?in-line-formulae end="tail"?>-X<figref idref="DRAWINGS">Fig 1</figref><img file="a.TIF"/></p></description><claims><claim num="00001" id="c1"><claim-text>A<sub>2</sub></claim-text></claim><claim num="00002"><claim-text>See <claim-ref idref="c1">1</claim-ref>.</claim-text></claim></claims></us-patent-grant>'''
def test_parser():
    r=parse_uspto(RAW); assert r['claims'][0]['text']=='A2'; assert r['claims'][1]['references']==['c1']; assert '<?in-line-formulae' in r['description_xml']; assert r['sections'][1]['text']=='NH2-XFig 1'; assert r['assets'][0]['attributes']['file']=='a.TIF'
def test_application():
    assert parse_uspto(RAW.replace(b'patent-grant',b'patent-application').replace(b'data-grant',b'data-application'))['title']=='Test'
@pytest.mark.parametrize('raw',[b'<!DOCTYPE x><x/>',b'<x>',b'<x/>',b'\x00<x/>'])
def test_bad(raw):
    with pytest.raises(CoreError): parse_uspto(raw)
def test_cpc(): assert len(parse_kipris_cpc(Path('tests/fixtures/kr_cpc.xml').read_bytes()))==8
@pytest.mark.parametrize('backend',['sqlite','duckdb'])
def test_store(tmp_path,backend):
    if backend=='duckdb': pytest.importorskip('duckdb')
    s=Store(tmp_path,'US',2026,backend,minimum=0)
    try:
        r=parse_uspto(RAW); assert s.put(r,RAW)==1; assert s.put(r,RAW)==1
        raw=RAW.replace(b'Test',b'Changed'); assert s.put(parse_uspto(raw),raw)==2
        assert s.db.execute('SELECT count(*) FROM document_revision WHERE is_current=true').fetchone()[0]==1
        with pytest.raises(ValueError): s.put(r,raw)
    finally: s.close()
def test_manifest(tmp_path):
    a=save_manifest(tmp_path,RAW,'USPTO','documents',200,0); b=save_manifest(tmp_path,RAW,'USPTO','documents',200,0)
    assert a['raw_path']==b['raw_path'] and a['event_id']!=b['event_id']; assert len(list((tmp_path/'manifests').glob('*.json')))==2
