"""Canonical → DuckDB 독립 적재 (DEC-003). 분할: COUNTRY_YEAR [Q67][DEC-006], 연도 = 문헌 발행연도 [Q127-D],
연도 미확인은 UNKNOWN [Q131-D], 이동 시 이전 분할은 논리 삭제 [Q143-D]. Canonical은 읽기만 한다 [DEC-004]."""
import pytest

duckdb = pytest.importorskip('duckdb')

from patent_collector.canonical import CanonicalStore
from patent_collector.duckdb_loader import load_duckdb

TRACE = dict(raw_sha256=['a' * 64], parser_version='us-0.1', schema_version='1', job_id='job-1')


def put(root, number, date, **extra):
    payload = dict(publication_date=date, title='t', **extra)
    return CanonicalStore(root, minimum=0).append([dict(country='US', application_number=number, payload=payload, **TRACE)])


def rows(root, part):
    path = root / f'db/duckdb/US/{part}.duckdb'
    if not path.exists():
        return []
    with duckdb.connect(str(path), read_only=True) as db:
        return db.execute('SELECT application_number,revision,is_current FROM application_current ORDER BY application_number').fetchall()


def test_loads_latest_revision_into_year_partitions(tmp_path):
    put(tmp_path, 'US18123456', '2024-05-01')
    put(tmp_path, 'US18123457', '2026-07-07')
    report = load_duckdb(tmp_path, 'US', minimum=0)
    assert report['inserted'] == 2 and report['partitions'] == ['2024', '2026']
    assert rows(tmp_path, 2024) == [('US18123456', 1, True)]
    assert rows(tmp_path, 2026) == [('US18123457', 1, True)]


def test_second_run_is_idempotent_and_canonical_untouched(tmp_path):
    put(tmp_path, 'US18123456', '2024-05-01')
    seg = next((tmp_path / 'canonical/US').glob('*.jsonl.gz'))
    before = seg.read_bytes()
    load_duckdb(tmp_path, 'US', minimum=0)
    report = load_duckdb(tmp_path, 'US', minimum=0)
    assert (report['inserted'], report['updated'], report['retired'], report['unchanged']) == (0, 0, 0, 1)
    assert seg.read_bytes() == before


def test_new_revision_updates_row(tmp_path):
    put(tmp_path, 'US18123456', '2024-05-01')
    load_duckdb(tmp_path, 'US', minimum=0)
    put(tmp_path, 'US18123456', '2024-05-01', note='changed')
    assert load_duckdb(tmp_path, 'US', minimum=0)['updated'] == 1
    assert rows(tmp_path, 2024) == [('US18123456', 2, True)]


def test_year_change_moves_row_and_retires_old_partition(tmp_path):
    put(tmp_path, 'US18123456', '2024-05-01')
    load_duckdb(tmp_path, 'US', minimum=0)
    put(tmp_path, 'US18123456', '2026-07-07')  # e.g. grant replaces publication
    report = load_duckdb(tmp_path, 'US', minimum=0)
    assert report['retired'] == 1
    assert rows(tmp_path, 2024) == [('US18123456', 1, False)]
    assert rows(tmp_path, 2026) == [('US18123456', 2, True)]


@pytest.mark.parametrize('date', [None, '', 'unknown', '20240501'])
def test_missing_or_invalid_date_goes_to_unknown(tmp_path, date):
    put(tmp_path, 'US18123456', date)
    assert load_duckdb(tmp_path, 'US', minimum=0)['partitions'] == ['UNKNOWN']
    assert rows(tmp_path, 'UNKNOWN') == [('US18123456', 1, True)]


def test_partition_ahead_of_canonical_is_an_error(tmp_path):
    put(tmp_path, 'US18123456', '2024-05-01')
    load_duckdb(tmp_path, 'US', minimum=0)
    with duckdb.connect(str(tmp_path / 'db/duckdb/US/2024.duckdb')) as db:
        db.execute("UPDATE application_current SET revision=9")
    with pytest.raises(ValueError, match='ahead'):
        load_duckdb(tmp_path, 'US', minimum=0)


def test_rejects_invalid_country(tmp_path):
    with pytest.raises(ValueError):
        load_duckdb(tmp_path, '../US', minimum=0)


def test_legacy_document_keyed_partition_refused_and_untouched(tmp_path):
    put(tmp_path, 'US18123456', '2024-05-01')
    path = tmp_path / 'db/duckdb/US/2024.duckdb'
    path.parent.mkdir(parents=True)
    with duckdb.connect(str(path)) as db:
        db.execute('CREATE TABLE document_revision(document_key VARCHAR, revision INTEGER, raw_sha256 VARCHAR, payload VARCHAR, is_current BOOLEAN)')
        db.execute("""INSERT INTO document_revision VALUES ('["US","1","B2"]',1,'x','{}',true)""")
    before = path.read_bytes()
    with pytest.raises(ValueError, match='Legacy'):
        load_duckdb(tmp_path, 'US', minimum=0)
    assert path.read_bytes() == before
