import sqlite3
import pytest
from test_restore_cancel import setup
from patent_collector.restore_staging import prepare_restore
from patent_collector.restore_commit import prepare_commit, execute_restore
from patent_collector.restore_state import load
from patent_collector.operation_journal import OperationJournal


def ready(root):
    candidate = setup(root)
    directory, _ = prepare_restore(root, candidate, minimum_free=0)
    prepare_commit(root)
    return directory


def test_execute(tmp_path):
    directory = ready(tmp_path)
    live = tmp_path / 'mirror-operations.sqlite'
    before = live.read_bytes()
    assert execute_restore(tmp_path, offline_confirmed=True, minimum_free=0) == directory
    assert load(tmp_path) is None
    assert live.read_bytes() != before
    assert (directory / 'original.sqlite').exists()
    assert (directory / 'verified-intent.json').exists()
    OperationJournal(tmp_path).close()


def test_execute_requires_confirmation(tmp_path):
    ready(tmp_path)
    with pytest.raises(ValueError, match='offline'):
        execute_restore(tmp_path)
    assert load(tmp_path)['state'] == 'COMMIT_PENDING'

@pytest.mark.parametrize('boundary', ['before','after'])
def test_replace_process_death(tmp_path, boundary):
    import subprocess, sys, os
    from pathlib import Path
    directory = ready(tmp_path)
    code = '''import os,sys
from patent_collector.restore_commit import execute_restore
real=os.replace
def replace(a,b):
    if str(b).endswith('mirror-operations.sqlite'):
        if sys.argv[2]=='after': real(a,b)
        os._exit(74)
    return real(a,b)
os.replace=replace
execute_restore(sys.argv[1],offline_confirmed=True,minimum_free=0)
'''
    result = subprocess.run([sys.executable,'-c',code,str(tmp_path),boundary],env=dict(os.environ,PYTHONPATH=str(Path('src').resolve())),timeout=15)
    assert result.returncode == 74
    assert load(tmp_path)['state'] == 'REPLACE_PENDING'
    with pytest.raises(ValueError,match='active restore'):
        OperationJournal(tmp_path)
    assert execute_restore(tmp_path,offline_confirmed=True,minimum_free=0) == directory
    assert load(tmp_path) is None


def test_execute_epoch_and_snapshot(tmp_path):
    directory = ready(tmp_path)
    candidate = directory / 'candidate.sqlite'
    before = candidate.read_bytes()
    with sqlite3.connect(candidate) as db:
        epochs = db.execute('select epoch from page_generation').fetchall()
    execute_restore(tmp_path,offline_confirmed=True,minimum_free=0)
    with sqlite3.connect(tmp_path / 'mirror-operations.sqlite') as db:
        assert db.execute('select epoch from page_generation').fetchall() != epochs
    assert candidate.read_bytes() == before
