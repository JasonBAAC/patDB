import sqlite3
import pytest
from patent_collector.operation_journal import OperationJournal
from patent_collector.restore_preflight import validate_candidate


def test_valid_candidate(tmp_path):
    OperationJournal(tmp_path).close()
    path = tmp_path / 'mirror-operations.sqlite'
    before = path.read_bytes()
    assert validate_candidate(path) == ['operation']
    assert path.read_bytes() == before


def test_legacy_candidate(tmp_path):
    path = tmp_path / 'legacy.sqlite'
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE operation(id TEXT)')
    db.close()
    with pytest.raises(ValueError, match='migration'):
        validate_candidate(path)
