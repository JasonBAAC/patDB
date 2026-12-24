import pytest
from test_restore_execute import ready
from patent_collector import restore_commit
from patent_collector.restore_policy import restore_with_recovery
from patent_collector.restore_state import load
from patent_collector.operation_journal import OperationJournal


def test_auto_rollback(tmp_path, monkeypatch):
    directory = ready(tmp_path)
    real = restore_commit.validate_candidate
    def validate(path):
        state = load(tmp_path)
        if path == tmp_path / 'mirror-operations.sqlite' and state['state'] == 'RESTORED':
            raise ValueError('injected verification failure')
        return real(path)
    monkeypatch.setattr(restore_commit, 'validate_candidate', validate)
    result = restore_with_recovery(tmp_path, offline_confirmed=True, minimum_free=0, operation_id=directory.name)
    assert result.outcome == 'ROLLED_BACK'
    assert load(tmp_path) is None
    assert (directory / 'rolled-back-intent.json').exists()
    OperationJournal(tmp_path).close()


def test_precommit_failure_not_rolled_back(tmp_path):
    directory = ready(tmp_path)
    (directory / 'candidate.sqlite').write_bytes(b'bad')
    with pytest.raises(ValueError, match='hash mismatch'):
        restore_with_recovery(tmp_path, offline_confirmed=True, minimum_free=0, operation_id=directory.name)
    assert load(tmp_path)['state'] == 'COMMIT_PENDING'


def test_success(tmp_path):
    directory = ready(tmp_path)
    assert restore_with_recovery(tmp_path, offline_confirmed=True, minimum_free=0, operation_id=directory.name).outcome == 'VERIFIED'


def test_rollback_failure_keeps_access_blocked(tmp_path, monkeypatch):
    directory = ready(tmp_path)
    real = restore_commit.validate_candidate
    def validate(path):
        if path == tmp_path / 'mirror-operations.sqlite' and load(tmp_path)['state'] == 'RESTORED':
            (directory / 'original.sqlite').write_bytes(b'bad')
            raise ValueError('injected verification failure')
        return real(path)
    monkeypatch.setattr(restore_commit, 'validate_candidate', validate)
    with pytest.raises(ValueError, match='Original snapshot hash mismatch'):
        restore_with_recovery(tmp_path, offline_confirmed=True, minimum_free=0, operation_id=directory.name)
    assert load(tmp_path)['state'] == 'RESTORED'
    with pytest.raises(ValueError, match='active restore'):
        OperationJournal(tmp_path)
