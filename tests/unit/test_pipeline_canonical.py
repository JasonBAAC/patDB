"""수집 Pipeline → Canonical JSON 기록 (DEC-003), Canonical → SQLite/DuckDB 독립 적재."""
import json
import sqlite3
from pathlib import Path

import pytest
from test_parser_storage import RAW

from patent_collector import __version__
from patent_collector.api import Client, Kipris, OfflineTransport, Response
from patent_collector.canonical import CanonicalStore
from patent_collector.core import sha256_bytes
from patent_collector.duckdb_loader import load_duckdb, load_sqlite
from patent_collector.parser import parse_kipris
from patent_collector.pipeline import CANONICAL_SCHEMA_VERSION, collect
from patent_collector.providers import KiprisCpcAdapter, ingest_cpc
from patent_collector.storage import Store

KEY = 'US17123456'
PUB = RAW.replace(b'us-patent-grant', b'us-patent-application').replace(b'us-bibliographic-data-grant', b'us-bibliographic-data-application')


def run(tmp_path, raw, name='a.xml'):
    f = tmp_path / name
    f.write_bytes(raw)
    return collect(tmp_path / 'work', [f], 2026, 0)


def current_payload(root, country='US', year=2026, key=KEY):
    s = Store(root, country, year, minimum=0)
    try:
        return json.loads(s.db.execute('SELECT payload FROM document_revision WHERE document_key=? AND is_current=1', (key,)).fetchone()[0])
    finally:
        s.close()


def test_collect_writes_current_row_to_canonical(tmp_path):
    assert run(tmp_path, RAW)['succeeded'] == 1
    root = tmp_path / 'work'
    [rec] = CanonicalStore(root, 0).history('US', KEY)
    assert rec['revision'] == 1 and rec['payload'] == current_payload(root)
    assert rec['raw_sha256'] == [sha256_bytes(RAW)]
    assert (rec['parser_version'], rec['schema_version'], rec['job_id']) == (__version__, CANONICAL_SCHEMA_VERSION, 'collect:2026')


def test_rerun_and_changed_content(tmp_path):
    run(tmp_path, RAW)
    assert run(tmp_path, RAW)['skipped'] == 1
    root = tmp_path / 'work'
    assert len(CanonicalStore(root, 0).history('US', KEY)) == 1
    run(tmp_path, RAW.replace(b'Test', b'Changed'))
    h = CanonicalStore(root, 0).history('US', KEY)
    assert [r['revision'] for r in h] == [1, 2] and h[-1]['payload'] == current_payload(root)


def test_grant_preferred_in_canonical(tmp_path):
    run(tmp_path, RAW)
    run(tmp_path, PUB, 'p.xml')  # publication after grant does not replace the row
    [rec] = CanonicalStore(tmp_path / 'work', 0).history('US', KEY)
    assert rec['payload']['document_type'] == 'GRANT'


def test_canonical_failure_recovered_on_rerun(tmp_path, monkeypatch):
    calls = []
    real = CanonicalStore.append

    def failing(self, records):
        calls.append(1)
        if len(calls) == 1:
            raise OSError('disk')
        return real(self, records)
    monkeypatch.setattr(CanonicalStore, 'append', failing)
    assert run(tmp_path, RAW)['failed'] == 1
    assert CanonicalStore(tmp_path / 'work', 0).history('US', KEY) == []
    run(tmp_path, RAW)
    assert len(CanonicalStore(tmp_path / 'work', 0).history('US', KEY)) == 1


def test_cpc_merge_published_with_both_raw_hashes(tmp_path):
    doc = Path('tests/fixtures/kr_open_patent_1020140022331.xml').read_bytes()
    cpc = Path('tests/fixtures/kr_cpc.xml').read_bytes()
    root = tmp_path / 'work'
    s = Store(root, 'KR', 2015, minimum=0)
    try:
        s.put(parse_kipris(doc), doc)
    finally:
        s.close()
    client = Client(OfflineTransport([Response(200, cpc)]), root, minimum=0)
    ingest_cpc(root, KiprisCpcAdapter(Kipris(client, 'fixture')), '1020140022331', 2015, 0)
    rec = CanonicalStore(root, 0).latest('KR', 'KR1020140022331')
    assert rec['payload']['cpc'].startswith('H04L1/0009|')
    assert rec['raw_sha256'] == [sha256_bytes(doc), sha256_bytes(cpc)] and rec['job_id'] == 'cpc:2015'


def test_cpc_before_document_publishes_nothing(tmp_path):
    root = tmp_path / 'work'
    client = Client(OfflineTransport([Response(200, Path('tests/fixtures/kr_cpc.xml').read_bytes())]), root, minimum=0)
    ingest_cpc(root, KiprisCpcAdapter(Kipris(client, 'fixture')), '1020140022331', 2015, 0)
    assert CanonicalStore(root, 0).history('KR', 'KR1020140022331') == []


def sqlite_rows(path):
    with sqlite3.connect(path) as db:
        return db.execute('SELECT application_number,revision,payload_sha256,payload,is_current FROM application_current ORDER BY 1').fetchall()


def test_load_sqlite_from_canonical(tmp_path):
    run(tmp_path, RAW)
    root = tmp_path / 'work'
    rep = load_sqlite(root, 'US', minimum=0)
    assert (rep['inserted'], rep['partitions']) == (1, ['2026'])
    rows = sqlite_rows(root / 'db/sqlite/US/2026.sqlite')
    assert [(r[0], r[1], r[4]) for r in rows] == [(KEY, 1, 1)]
    assert json.loads(rows[0][3]) == current_payload(root)
    assert load_sqlite(root, 'US', minimum=0)['unchanged'] == 1


def test_sqlite_and_duckdb_loaded_independently_match(tmp_path):
    duckdb = pytest.importorskip('duckdb')
    run(tmp_path, RAW)
    run(tmp_path, RAW.replace(b'Test', b'Changed'))
    root = tmp_path / 'work'
    load_sqlite(root, 'US', minimum=0)
    load_duckdb(root, 'US', minimum=0)
    with duckdb.connect(str(root / 'db/duckdb/US/2026.duckdb'), read_only=True) as db:
        d = db.execute('SELECT application_number,revision,payload_sha256,payload,is_current FROM application_current ORDER BY 1').fetchall()
    assert [(a, b, c, e, bool(f)) for a, b, c, e, f in sqlite_rows(root / 'db/sqlite/US/2026.sqlite')] == d


def test_load_sqlite_refuses_legacy_partition(tmp_path):
    path = tmp_path / 'db/sqlite/US/2026.sqlite'
    path.parent.mkdir(parents=True)
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE document_revision(document_key TEXT, revision INTEGER, raw_sha256 TEXT, payload TEXT, is_current INTEGER)')
        db.execute("INSERT INTO document_revision VALUES ('[\"US\",\"1\",\"B2\"]',1,'x','{}',1)")
    before = path.read_bytes()
    CanonicalStore(tmp_path, 0).append([dict(country='US', application_number=KEY, payload={'publication_date': '2026-01-01'},
                                             raw_sha256=['0' * 64], parser_version='t', schema_version='1', job_id='t')])
    with pytest.raises(ValueError, match='Legacy'):
        load_sqlite(tmp_path, 'US', minimum=0)
    assert path.read_bytes() == before
