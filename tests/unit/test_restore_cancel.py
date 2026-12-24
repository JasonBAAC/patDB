import pytest
import sqlite3
from patent_collector.operation_journal import OperationJournal
from patent_collector.restore_staging import prepare_restore
from patent_collector.restore_state import load
from patent_collector.restore_cancel import cancel_restore


def setup(root):
    source = root / 'source'; source.mkdir()
    OperationJournal(source).close()
    OperationJournal(root).close()
    return source / 'mirror-operations.sqlite'


def test_cancel(tmp_path):
    candidate = setup(tmp_path)
    directory, _ = prepare_restore(tmp_path, candidate, minimum_free=0)
    live = tmp_path / candidate.name
    before = live.read_bytes()
    cancel_restore(tmp_path)
    assert load(tmp_path) is None
    assert live.read_bytes() == before
    assert (directory / 'cancelled.json').exists()
    assert (directory / 'original.sqlite').exists()
    OperationJournal(tmp_path).close()


def test_changed_live(tmp_path):
    candidate = setup(tmp_path)
    prepare_restore(tmp_path, candidate, minimum_free=0)
    with sqlite3.connect(tmp_path / candidate.name) as db:
        db.execute('CREATE TABLE changed(x)')
    with pytest.raises(ValueError, match='changed'):
        cancel_restore(tmp_path)
    assert load(tmp_path) is not None


def test_tampered_snapshot(tmp_path):
    candidate = setup(tmp_path)
    directory, _ = prepare_restore(tmp_path, candidate, minimum_free=0)
    with (directory / 'candidate.sqlite').open('ab') as f: f.write(b'x')
    with pytest.raises(ValueError, match='hash mismatch'):
        cancel_restore(tmp_path)
    assert load(tmp_path) is not None


def test_early_failure_cancel(tmp_path, monkeypatch):
    candidate = setup(tmp_path)
    import patent_collector.restore_staging as staging
    def fail(*args): raise RuntimeError('injected')
    monkeypatch.setattr(staging, '_snapshot', fail)
    with pytest.raises(RuntimeError):
        prepare_restore(tmp_path, candidate, minimum_free=0)
    cancel_restore(tmp_path)
    OperationJournal(tmp_path).close()


def test_legacy_intent_blocked(tmp_path):
    import json
    from patent_collector.restore_state import NAME
    candidate = setup(tmp_path)
    prepare_restore(tmp_path, candidate, minimum_free=0)
    path = tmp_path / NAME
    state = json.loads(path.read_text()); del state['live']
    path.write_text(json.dumps(state))
    with pytest.raises(ValueError, match='baseline missing'):
        cancel_restore(tmp_path)
    assert load(tmp_path) is not None


def test_sidecar_blocked(tmp_path):
    candidate = setup(tmp_path)
    directory, _ = prepare_restore(tmp_path, candidate, minimum_free=0)
    (directory / 'candidate.sqlite-wal').write_bytes(b'unexpected')
    with pytest.raises(ValueError, match='sidecar'):
        cancel_restore(tmp_path)
    assert load(tmp_path) is not None


def test_cancel_process_death(tmp_path):
    import subprocess, sys, os
    candidate = setup(tmp_path)
    directory, _ = prepare_restore(tmp_path, candidate, minimum_free=0)
    code = "import os,sys; import patent_collector.restore_cancel as c; c.os.rename=lambda *a: os._exit(73); c.cancel_restore(sys.argv[1])"
    env = dict(os.environ, PYTHONPATH=str(__import__('pathlib').Path('src').resolve()))
    result = subprocess.run([sys.executable, '-c', code, str(tmp_path)], env=env, timeout=10)
    assert result.returncode == 73
    assert load(tmp_path)['state'] == 'CANCEL_PENDING'
    assert (directory / 'cancelled.json').exists()
    with pytest.raises(ValueError, match='active restore'):
        OperationJournal(tmp_path)
    cancel_restore(tmp_path)
    assert load(tmp_path) is None


def test_commit_intent(tmp_path):
    from patent_collector.restore_commit import prepare_commit
    candidate = setup(tmp_path)
    directory, _ = prepare_restore(tmp_path, candidate, minimum_free=0)
    live = tmp_path / candidate.name
    before = live.read_bytes()
    assert prepare_commit(tmp_path) == directory
    assert prepare_commit(tmp_path) == directory
    assert load(tmp_path)['state'] == 'COMMIT_PENDING'
    assert live.read_bytes() == before
    assert cancel_restore(tmp_path) == directory
    assert load(tmp_path) is None
    assert live.read_bytes() == before


def test_commit_tamper(tmp_path):
    from patent_collector.restore_commit import prepare_commit
    candidate = setup(tmp_path)
    directory, _ = prepare_restore(tmp_path, candidate, minimum_free=0)
    with (directory / 'candidate.sqlite').open('ab') as f: f.write(b'x')
    with pytest.raises(ValueError, match='hash mismatch'):
        prepare_commit(tmp_path)
    assert load(tmp_path)['state'] == 'STAGED'
