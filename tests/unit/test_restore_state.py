import pytest
from patent_collector.operation_journal import OperationJournal
from patent_collector.restore_staging import prepare_restore
from patent_collector.restore_state import inspect_restore, load, NAME
from patent_collector.maintenance import journal_guard


def setup(root):
    source = root / 'source'; source.mkdir()
    OperationJournal(source).close()
    OperationJournal(root).close()
    return source / 'mirror-operations.sqlite'


def test_staged_blocks_access(tmp_path):
    candidate = setup(tmp_path)
    prepare_restore(tmp_path, candidate, minimum_free=0)
    assert inspect_restore(tmp_path)['state'] == 'STAGED'
    with pytest.raises(ValueError, match='active restore'):
        OperationJournal(tmp_path)
    with pytest.raises(ValueError, match='active restore'):
        with journal_guard(tmp_path, exclusive=True): pass


def test_snapshot_tamper(tmp_path):
    candidate = setup(tmp_path)
    directory, _ = prepare_restore(tmp_path, candidate, minimum_free=0)
    with (directory / 'candidate.sqlite').open('ab') as f: f.write(b'x')
    with pytest.raises(ValueError, match='hash mismatch'):
        inspect_restore(tmp_path)


def test_interrupted_backup(tmp_path, monkeypatch):
    candidate = setup(tmp_path)
    import patent_collector.restore_staging as staging
    def fail(*args): raise RuntimeError('injected')
    monkeypatch.setattr(staging, '_snapshot', fail)
    with pytest.raises(RuntimeError, match='injected'):
        prepare_restore(tmp_path, candidate, minimum_free=0)
    assert load(tmp_path)['state'] == 'PREPARED'
    with pytest.raises(ValueError, match='active restore'):
        OperationJournal(tmp_path)


def test_corrupt_state_blocks(tmp_path):
    setup(tmp_path)
    (tmp_path / NAME).write_text('{')
    with pytest.raises(ValueError, match='invalid state'):
        OperationJournal(tmp_path)
