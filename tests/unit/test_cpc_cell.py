"""KIPRIS CPC 응답을 정리해 출원 Row의 한 셀(`cpc`)에 '|' 구분자로 저장 (소유자 결정 2026-12-24).
정리: Q55-KR-CPC 공백 제거 code, 응답 순서 유지, 완전히 같은 code의 중복 제거."""
import json
from pathlib import Path

from patent_collector.api import Client, Kipris, OfflineTransport, Response
from patent_collector.core import Classification, sha256_bytes
from patent_collector.parser import parse_kipris
from patent_collector.providers import KiprisCpcAdapter, cpc_cell
from patent_collector.storage import Store

DOC = Path('tests/fixtures/kr_open_patent_synthetic.xml').read_bytes()
EXPECTED = 'H04L1/0009|H04W72/042|H04W72/1289|H04W72/0446|H04L1/0025|H04W28/06|H04L1/0003|H04L1/1812'


def test_cpc_cell_cleans_and_joins():
    cls = [Classification('H04L 1/0009', '(2013.01)'), Classification(' H04W  72/042 '), Classification('H04L 1/0009', '(2020.01)')]
    assert cpc_cell(cls) == 'H04L1/0009|H04W72/042'
    assert cpc_cell([]) is None


def test_adapter_record_carries_cpc_cell(tmp_path):
    raw = Path('tests/fixtures/kr_cpc.xml').read_bytes()
    client = Client(OfflineTransport([Response(200, raw)]), tmp_path, minimum=0)
    record, _ = KiprisCpcAdapter(Kipris(client, 'fixture')).fetch('1020060118886')
    assert record['cpc'] == EXPECTED


def dataset(cell, raw=b'<response/>'):
    return {'identifier': {'country': 'KR', 'number': '1020140022331', 'kind_code': 'CPC'}, 'source_provider': 'KIPRIS',
            'raw_sha256': sha256_bytes(raw), 'dataset': 'application_cpc', 'classifications': [], 'cpc': cell}, raw


def current(store):
    rev, payload = store.db.execute('SELECT revision,payload FROM document_revision WHERE is_current=1').fetchone()
    return rev, json.loads(payload).get('cpc')


def test_cpc_after_document_updates_row(tmp_path):
    store = Store(tmp_path, 'KR', 2015, minimum=0)
    try:
        assert store.put(parse_kipris(DOC), DOC) == 1
        store.put(*dataset('A|B'))
        assert current(store) == (2, 'A|B')
        store.put(*dataset('A|B'))
        assert current(store) == (2, 'A|B')  # idempotent
        store.put(*dataset('A|C', b'<response>2</response>'))
        assert current(store) == (3, 'A|C')
        assert store.put(parse_kipris(DOC), DOC) == 3  # re-put of same document keeps merged cell
    finally:
        store.close()


def test_cpc_before_document_is_merged_on_insert(tmp_path):
    store = Store(tmp_path, 'KR', 2015, minimum=0)
    try:
        store.put(*dataset('A|B'))
        assert store.db.execute('SELECT COUNT(*) FROM document_revision').fetchone() == (0,)
        assert store.put(parse_kipris(DOC), DOC) == 1
        assert current(store) == (1, 'A|B')
    finally:
        store.close()


def test_cpc_update_carries_assets_to_new_revision(tmp_path):
    store = Store(tmp_path, 'KR', 2015, minimum=0)
    try:
        rows = [{'tag': 'img', 'attribute': 'file', 'source_name': 'pat00001.tif', 'status': 'MISSING', 'sha256': None, 'size': None, 'relative_path': None}]
        store.put(parse_kipris(DOC), DOC, asset_rows=rows)
        store.put(*dataset('A|B'))
        got = store.db.execute('SELECT revision,ordinal FROM document_asset ORDER BY revision').fetchall()
        assert got == [(1, 0), (2, 0)]
    finally:
        store.close()
