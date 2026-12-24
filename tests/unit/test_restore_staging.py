import hashlib
import sqlite3
import pytest
from patent_collector.operation_journal import OperationJournal
from patent_collector.restore_staging import prepare_restore


def test_prepare_preserves_live(tmp_path):
    source = tmp_path / 'source'; source.mkdir()
    OperationJournal(source).close()
    OperationJournal(tmp_path).close()
    live = tmp_path / 'mirror-operations.sqlite'
    before = live.read_bytes()
    directory, hashes = prepare_restore(tmp_path, source / live.name, minimum_free=0)
    assert live.read_bytes() == before
    import json
    assert json.loads((directory / "prepared.json").read_text())["sha256"] == hashes
    for name in ('original', 'candidate'):
        assert hashlib.sha256((directory / (name + '.sqlite')).read_bytes()).hexdigest() == hashes[name]


def test_schema_mismatch_retains_live(tmp_path):
    source = tmp_path / 'source'; source.mkdir()
    OperationJournal(source).close()
    OperationJournal(tmp_path).close()
    live = tmp_path / 'mirror-operations.sqlite'
    before = live.read_bytes()
    with sqlite3.connect(source / live.name) as db:
        db.execute('CREATE TABLE extra(x)')
    with pytest.raises(ValueError, match='schema mismatch'):
        prepare_restore(tmp_path, source / live.name, minimum_free=0)
    assert live.read_bytes() == before
