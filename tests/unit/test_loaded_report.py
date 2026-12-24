"""sync_partition 제거 후: 적재된 분할(DuckDB·SQLite application_current)을 Canonical과 대조하는 읽기 전용 점검."""
import sqlite3

import pytest
from test_parser_storage import RAW

from patent_collector.cli import main
from patent_collector.consistency import mirror_report
from patent_collector.duckdb_loader import load_duckdb, load_sqlite
from patent_collector.pipeline import collect
import patent_collector.pipeline as pipeline


def setup(tmp_path, raw=RAW):
    f = tmp_path / 'a.xml'
    f.write_bytes(raw)
    collect(tmp_path, [f], 2026, 0)


def statuses(rep):
    return {p['partition']: p['status'] for p in rep['partitions']}


def test_loaded_partitions_current(tmp_path):
    pytest.importorskip('duckdb')
    setup(tmp_path)
    load_duckdb(tmp_path, 'US', 0); load_sqlite(tmp_path, 'US', 0)
    rep = mirror_report(tmp_path)
    assert rep['issues'] == [] and statuses(rep) == {'duckdb/US/2026': 'CURRENT', 'sqlite/US/2026': 'CURRENT'}


def test_collection_only_partition_not_loaded(tmp_path):
    setup(tmp_path)
    rep = mirror_report(tmp_path)
    assert rep['issues'] == [] and statuses(rep) == {'sqlite/US/2026': 'NOT_LOADED'}


def test_stale_after_new_canonical_revision_is_not_an_issue(tmp_path):
    setup(tmp_path); load_sqlite(tmp_path, 'US', 0)
    setup(tmp_path, RAW.replace(b'Test', b'Changed'))
    rep = mirror_report(tmp_path)
    assert rep['issues'] == [] and statuses(rep) == {'sqlite/US/2026': 'STALE'}
    load_sqlite(tmp_path, 'US', 0)
    assert statuses(mirror_report(tmp_path)) == {'sqlite/US/2026': 'CURRENT'}


def test_tampered_payload_is_an_issue(tmp_path):
    setup(tmp_path); load_sqlite(tmp_path, 'US', 0)
    with sqlite3.connect(tmp_path / 'db/sqlite/US/2026.sqlite') as db:
        db.execute("UPDATE application_current SET payload='{}'")
    rep = mirror_report(tmp_path)
    assert rep['issues'] and statuses(rep) == {'sqlite/US/2026': 'ERROR'}


def test_orphan_duckdb_file_is_an_issue(tmp_path):
    p = tmp_path / 'db/duckdb/US/2026.duckdb'; p.parent.mkdir(parents=True); p.touch()
    assert mirror_report(tmp_path)['issues']


def test_sync_partition_removed():
    assert not hasattr(pipeline, 'sync_partition')
    with pytest.raises(SystemExit):
        main(['sync', '--workspace', 'w', 'US', '2026'])
