"""Canonical 압축 JSONL 저장소 (Q31-D, DEC-003 기준 데이터, DEC-004 삭제 없음, Q3-C 출원 단위)."""
import gzip
import json

import pytest

from patent_collector.canonical import CanonicalStore
from patent_collector.core import CoreError, ErrorCode, sha256_bytes

TRACE = dict(raw_sha256=['a' * 64], parser_version='us-0.1', schema_version='1', job_id='job-1')


def rec(number='1020060118886', country='KR', **payload):
    return dict(country=country, application_number=number, payload=payload or {'title': 't'}, **TRACE)


def test_append_writes_gzip_jsonl_segment(tmp_path):
    s = CanonicalStore(tmp_path, minimum=0)
    out = s.append([rec(title='a'), rec('1020060118887', title='b')])
    assert [r['revision'] for r in out] == [1, 1]
    seg = sorted((tmp_path / 'canonical' / 'KR').glob('*.jsonl.gz'))
    assert len(seg) == 1
    lines = [json.loads(l) for l in gzip.decompress(seg[0].read_bytes()).decode().splitlines()]
    assert [l['application_number'] for l in lines] == ['1020060118886', '1020060118887']
    for l in lines:
        body = json.dumps(l['payload'], ensure_ascii=False, sort_keys=True).encode()
        assert l['payload_sha256'] == sha256_bytes(body)
        assert {'raw_sha256', 'parser_version', 'schema_version', 'job_id', 'created_at'} <= set(l)


def test_revisions_increment_and_identical_payload_is_skipped(tmp_path):
    s = CanonicalStore(tmp_path, minimum=0)
    s.append([rec(title='a')])
    assert s.append([rec(title='a')]) == []  # Q139: 원본 해시·변경 감지
    assert [r['revision'] for r in s.append([rec(title='b')])] == [2]
    assert s.latest('KR', '1020060118886')['payload'] == {'title': 'b'}
    assert [r['revision'] for r in s.history('KR', '1020060118886')] == [1, 2]


def test_existing_segments_never_modified_and_no_delete_api(tmp_path):
    s = CanonicalStore(tmp_path, minimum=0)
    s.append([rec(title='a')])
    first = next((tmp_path / 'canonical' / 'KR').glob('*.jsonl.gz'))
    before = first.read_bytes()
    s.append([rec(title='b')])
    assert first.read_bytes() == before
    assert len(list((tmp_path / 'canonical' / 'KR').glob('*.jsonl.gz'))) == 2
    assert not any(hasattr(s, n) for n in ('delete', 'remove', 'purge', 'compact'))


def test_duplicate_key_within_batch_rejected(tmp_path):
    with pytest.raises(ValueError):
        CanonicalStore(tmp_path, minimum=0).append([rec(title='a'), rec(title='b')])


@pytest.mark.parametrize('bad', [
    dict(country='kr'), dict(country='KOR'), dict(application_number=''), dict(application_number='12 3'),
    dict(application_number='../x'), dict(job_id=None), dict(raw_sha256=[]), dict(payload='x')])
def test_invalid_records_rejected(tmp_path, bad):
    r = rec(); r.update(bad)
    with pytest.raises(ValueError):
        CanonicalStore(tmp_path, minimum=0).append([r])
    assert not (tmp_path / 'canonical').exists() or not list((tmp_path / 'canonical').rglob('*.jsonl.gz'))


def test_insufficient_disk_writes_nothing(tmp_path):
    with pytest.raises(CoreError) as e:
        CanonicalStore(tmp_path, minimum=10**18).append([rec()])
    assert e.value.code == ErrorCode.DISK
    assert not list(tmp_path.rglob('*.jsonl.gz'))


def test_countries_kept_in_separate_directories(tmp_path):
    s = CanonicalStore(tmp_path, minimum=0)
    s.append([rec(), rec('17123456', country='US')])
    assert {p.parent.name for p in (tmp_path / 'canonical').rglob('*.jsonl.gz')} == {'KR', 'US'}
    assert s.latest('US', '17123456')['country'] == 'US'
    assert s.latest('US', 'missing') is None
