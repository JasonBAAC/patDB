"""KR 문헌 수집 Pipeline (원문 PART 4 공개일 검색, PART 9 전문파일정보, 5.2 Fulltext Resolver).
모든 호출은 OfflineTransport로 검증. 실제 HTTP 전송은 test_http_transport.py."""
import json
from pathlib import Path

import pytest

from patent_collector.api import Client, OfflineTransport, Response
from patent_collector.canonical import CanonicalStore
from patent_collector.core import CoreError, ErrorCode, sha256_bytes
from patent_collector.kr_pipeline import (KiprisLive, application_type, collect_kr, discover,
                                          parse_discovery, parse_fulltext_info)
from patent_collector.storage import Store

DOC = Path('tests/fixtures/kr_open_patent_1020140022331.xml').read_bytes()
KEY = 'TESTKEY-not-real-1234567890'


def item(app, open_no='1020150101093'):
    return (f'<PatentUtilityInfo><ApplicationNumber>{app}</ApplicationNumber><ApplicationDate>2014.02.26</ApplicationDate>'
            f'<InventionName>가상</InventionName><OpeningNumber>{open_no}</OpeningNumber><SerialNumber>1</SerialNumber></PatentUtilityInfo>')


def page(apps, total, start=1, code='00'):
    body = ''.join(item(a) for a in apps)
    return (f'<?xml version="1.0" encoding="UTF-8"?><response><header><resultCode>{code}</resultCode><resultMsg>NORMAL SERVICE.</resultMsg></header>'
            f'<body><items>{body}<TotalSearchCount>{total}</TotalSearchCount><SearchStartNumber>{start}</SearchStartNumber></items></body></response>').encode()


def info(*paths):
    entries = ''.join(f'<filePathInfo><docName>1020140022331.xml</docName><path>{p}</path></filePathInfo>' for p in paths)
    return f'<?xml version="1.0" encoding="UTF-8"?><response><header><resultCode>00</resultCode></header><body><items>{entries}</items></body></response>'.encode()


FILE_URL = 'http://plus.kipris.or.kr/openapi/fileToss.jsp?arg=abc123secret'


def api(tmp_path, responses):
    t = OfflineTransport([Response(200, r) if isinstance(r, bytes) else r for r in responses])
    return KiprisLive(Client(t, tmp_path, minimum=0, sleep=lambda s: None), KEY, sleep=lambda s: None), t


def test_application_type_rules():
    # 원문 4.3: 10 특허 수집, 20 실용신안 제외, 기타 별도 유형
    assert [application_type(a) for a in ('1020140022331', '2020200004187', '3020200000001')] == ['PATENT', 'UTILITY', 'OTHER']


def test_parse_discovery_and_fulltext_info():
    d = parse_discovery(page(['1020140022331', '2020200004187'], 2))
    assert (d['total'], d['start'], [i['application_number'] for i in d['items']]) == (2, 1, ['1020140022331', '2020200004187'])
    assert parse_fulltext_info(info('U1', 'U2')) == [{'doc_name': '1020140022331.xml', 'path': 'U1'}, {'doc_name': '1020140022331.xml', 'path': 'U2'}]
    with pytest.raises(CoreError) as e:
        parse_discovery(page([], 0, code='30'))
    assert e.value.code == ErrorCode.API


def test_discovery_pages_filters_and_dedups(tmp_path):
    a, t = api(tmp_path, [page(['1020140022331', '2020200004187'], 4), page(['1020140022331', '1020050050026'], 4, start=2)])  # SearchStartNumber = docsStart-1 (실측)
    r = discover(a, '20150903')
    assert [c.params['docsStart'] for c in t.calls] == ['1', '3']  # K-DISC-001, next = start + returned
    assert all(c.params['openDate'] == '20150903' for c in t.calls)
    assert (r['total'], r['returned'], r['unique']) == (4, 4, 3)  # K-DISC-004, K-DISC-006
    assert r['patents'] == ['1020140022331', '1020050050026'] and r['excluded'] == {'UTILITY': 1, 'OTHER': 0}  # K-DISC-005


@pytest.mark.parametrize('pages,reason', [
    ([page(['1020140022331'], 3), page(['1020140022331'], 3, start=1)], 'repeat'),      # K-DISC-003
    ([page(['1020140022331'], 3), page([], 3, start=1)], 'empty'),                      # K-DISC-008
    ([page(['1020140022331'], 3), page(['1020050050026'], 4, start=1)], 'total'),       # K-DISC-007
])
def test_discovery_anomalies_refused(tmp_path, pages, reason):
    a, _ = api(tmp_path, pages)
    with pytest.raises(CoreError) as e:
        discover(a, '20150903')
    assert e.value.code == ErrorCode.VALIDATION


def test_collect_kr_end_to_end(tmp_path):
    a, t = api(tmp_path, [page(['1020140022331'], 1), info(FILE_URL), DOC])
    r = collect_kr(tmp_path, a, '20150903', minimum=0)
    assert (r['succeeded'], r['deferred'], r['failed']) == (1, 0, 0)
    assert t.calls[1].params == {'applicationNumber': '1020140022331', 'accessKey': KEY}
    assert t.calls[2].path == '/openapi/fileToss.jsp' and t.calls[2].params == {'arg': 'abc123secret'}
    s = Store(tmp_path, 'KR', 2015, minimum=0)
    try:
        assert s.db.execute('SELECT document_key,is_current FROM document_revision').fetchall() == [('KR1020140022331', 1)]
    finally:
        s.close()
    rec = CanonicalStore(tmp_path, 0).latest('KR', 'KR1020140022331')
    assert rec['raw_sha256'] == [sha256_bytes(DOC)] and rec['job_id'] == 'collect-kr:20150903'


def test_rerun_skips_succeeded_application(tmp_path):
    a, _ = api(tmp_path, [page(['1020140022331'], 1), info(FILE_URL), DOC])
    collect_kr(tmp_path, a, '20150903', minimum=0)
    a, t = api(tmp_path, [page(['1020140022331'], 1)])
    assert collect_kr(tmp_path, a, '20150903', minimum=0)['skipped'] == 1 and len(t.calls) == 1


def test_secrets_never_written_to_manifests_or_report(tmp_path):
    a, _ = api(tmp_path, [page(['1020140022331'], 1), info(FILE_URL), DOC])
    r = collect_kr(tmp_path, a, '20150903', minimum=0)
    text = json.dumps(r) + ''.join(p.read_text() for p in (tmp_path / 'manifests').glob('*.json'))
    assert KEY not in text and 'abc123secret' not in text


def test_unparseable_fulltext_is_deferred_and_raw_kept(tmp_path):
    other = b'<?xml version="1.0" encoding="UTF-8"?><KR_GrantPatent/>'
    a, _ = api(tmp_path, [page(['1020140022331'], 1), info(FILE_URL), other])
    r = collect_kr(tmp_path, a, '20150903', minimum=0)
    assert (r['succeeded'], r['deferred']) == (0, 1)  # 원문 5.2 Deferred Queue
    assert any(p.read_bytes() == other for p in (tmp_path / 'raw').rglob('*.bin'))  # DEC-004


def test_no_fulltext_files_is_deferred(tmp_path):
    a, _ = api(tmp_path, [page(['1020140022331'], 1), info()])
    assert collect_kr(tmp_path, a, '20150903', minimum=0)['deferred'] == 1


def test_document_for_other_application_fails(tmp_path):
    a, _ = api(tmp_path, [page(['1020050050026'], 1), info(FILE_URL), DOC])
    r = collect_kr(tmp_path, a, '20150903', minimum=0)
    assert r['failed'] == 1 and r['errors'] == {'1020050050026': 'VALIDATION'}


@pytest.mark.parametrize('url', ['http://evil.example/openapi/fileToss.jsp?arg=x', 'ftp://plus.kipris.or.kr/x',
                                 'http://plus.kipris.or.kr:8080/openapi/fileToss.jsp?arg=x', 'http://plus.kipris.or.kr/other.jsp?arg=x'])
def test_download_url_outside_registry_refused(tmp_path, url):
    a, t = api(tmp_path, [page(['1020140022331'], 1), info(url)])
    r = collect_kr(tmp_path, a, '20150903', minimum=0)
    assert r['failed'] == 1 and len(t.calls) == 2  # Q226: never requested


def test_limit_and_rate(tmp_path):
    waits = []
    t = OfflineTransport([Response(200, page(['1020140022331', '1020050050026'], 2)), Response(200, info(FILE_URL)), Response(200, DOC)])
    clock = iter(range(0, 1000))
    a = KiprisLive(Client(t, tmp_path, minimum=0, sleep=lambda s: None), KEY, sleep=waits.append,
                   clock=lambda: next(clock) * 0.001, per_second=10)
    r = collect_kr(tmp_path, a, '20150903', minimum=0, limit=1)
    assert r['succeeded'] == 1 and r['remaining'] == 1 and len(t.calls) == 3
    assert waits and all(w <= 0.1 for w in waits)  # 10 req/s => >=0.1 s spacing


def test_kipris_live_requires_key(tmp_path):
    with pytest.raises(CoreError) as e:
        KiprisLive(Client(OfflineTransport([]), tmp_path, minimum=0), '')
    assert e.value.code == ErrorCode.AUTH


def test_more_records_than_total_refused(tmp_path):
    a, _ = api(tmp_path, [page(['1020140022331', '1020050050026'], 1)])
    with pytest.raises(CoreError):
        discover(a, '20150903')  # K-DISC-004


def test_search_start_echo_rule():
    """실측(2026-12-24, openDate 20150903): docsStart는 1부터 세는 Record 위치, Page 30건,
    SearchStartNumber = docsStart-1 (docsStart=1이면 1)."""
    from patent_collector.kr_pipeline import expected_search_start
    assert [expected_search_start(d) for d in (1, 2, 3, 31, 61)] == [1, 1, 2, 30, 60]


def test_unexpected_search_start_refused(tmp_path):
    a, _ = api(tmp_path, [page(['1020140022331'], 2), page(['1020050050026'], 2, start=2)])  # docsStart=2 must echo 1
    with pytest.raises(CoreError):
        discover(a, '20150903')


def test_fulltext_info_live_element_name():
    """실측(2026-12-24): 실제 응답 요소는 fullTextFileInfo (원문 9.3 샘플은 filePathInfo). 둘 다 허용."""
    raw = ('<?xml version="1.0" encoding="UTF-8"?>\r\n<response><header><resultCode>00</resultCode><resultMsg>success</resultMsg></header>'
           '<body><items><fullTextFileInfo ><docName>1020140083007.xml</docName><path>U1</path></fullTextFileInfo >'
           '<fullTextFileInfo ><docName>1020140083007.xml</docName><path>U2</path></fullTextFileInfo ></items></body></response>').encode()
    assert [e['path'] for e in parse_fulltext_info(raw)] == ['U1', 'U2']


def test_report_counts_patents_instead_of_listing(tmp_path):
    a, _ = api(tmp_path, [page(['1020140022331'], 1), info(FILE_URL), DOC])
    assert collect_kr(tmp_path, a, '20150903', minimum=0)['patents'] == 1


GRANT = Path('tests/fixtures/kr_register_patent_1020140083007.xml').read_bytes()
OPEN = Path('tests/fixtures/kr_open_patent_1020140083007.xml').read_bytes()


def test_grant_and_publication_files_grant_row(tmp_path):
    a, _ = api(tmp_path, [page(['1020140083007'], 1), info(FILE_URL, FILE_URL), GRANT, OPEN])  # 실측 순서: 등록, 공개
    r = collect_kr(tmp_path, a, '20150903', minimum=0)
    assert (r['succeeded'], r['partial']) == (1, 0)
    rec = CanonicalStore(tmp_path, 0).latest('KR', 'KR1020140083007')
    assert rec['payload']['document_type'] == 'GRANT' and rec['payload']['publication_date'] == '2016-12-07'


def test_partly_unparseable_is_partial_and_retried(tmp_path):
    other = b'<?xml version="1.0" encoding="UTF-8"?><KR_CorrectionPatent/>'
    a, _ = api(tmp_path, [page(['1020140083007'], 1), info(FILE_URL, FILE_URL), other, OPEN])
    r = collect_kr(tmp_path, a, '20150903', minimum=0)
    assert (r['succeeded'], r['partial']) == (0, 1)
    assert CanonicalStore(tmp_path, 0).latest('KR', 'KR1020140083007') is not None  # parsed document still stored
    a, t = api(tmp_path, [page(['1020140083007'], 1), info(FILE_URL, FILE_URL), GRANT, OPEN])
    assert collect_kr(tmp_path, a, '20150903', minimum=0)['succeeded'] == 1 and len(t.calls) == 4  # not skipped


def apps(n):
    return [f'10201400{i:05d}' for i in range(n)]


def bulk_api(tmp_path, numbers, per_app):
    """discovery (one page) then fulltext info + download per application, in order."""
    responses = [page(numbers, len(numbers))]
    for n in numbers[:per_app]:
        responses += [info()]  # no full text -> DEFERRED, 1 call per application
    return api(tmp_path, responses)


def test_repeat_processes_all_in_batches(tmp_path):
    nums = apps(5)
    a, t = bulk_api(tmp_path, nums, 5)
    seen = []
    r = collect_kr(tmp_path, a, '20150903', minimum=0, limit=2, repeat=True, on_batch=seen.append)
    assert (r['deferred'], r['remaining']) == (5, 0)
    assert [b['size'] for b in r['batches']] == [2, 2, 1] and [b['batch'] for b in seen] == [1, 2, 3]
    assert len(t.calls) == 1 + 5  # one discovery, each application attempted once per run


def test_without_repeat_only_first_batch(tmp_path):
    a, t = bulk_api(tmp_path, apps(5), 2)
    r = collect_kr(tmp_path, a, '20150903', minimum=0, limit=2)
    assert (r['deferred'], r['remaining'], len(r['batches'])) == (2, 3, 1)


def test_repeat_requires_limit(tmp_path):
    a, _ = bulk_api(tmp_path, apps(1), 0)
    with pytest.raises(CoreError):
        collect_kr(tmp_path, a, '20150903', minimum=0, repeat=True)
