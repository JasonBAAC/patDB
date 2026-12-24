import os
import subprocess
import sys
from pathlib import Path
import pytest
from test_restore_execute import ready
from patent_collector.restore_commit import execute_restore
from patent_collector.restore_rollback import rollback_restore
from patent_collector.restore_state import load
from patent_collector.operation_journal import OperationJournal


def crash(root, module, function, boundary):
    code = f'''import os,sys
from patent_collector.{module} import {function}
real=os.replace
def replace(a,b):
    if str(b).endswith('mirror-operations.sqlite'):
        if sys.argv[2]=='after': real(a,b)
        os._exit(75)
    return real(a,b)
os.replace=replace
{function}(sys.argv[1],offline_confirmed=True,minimum_free=0)
'''
    assert subprocess.run([sys.executable,'-c',code,str(root),boundary],env=dict(os.environ,PYTHONPATH=str(Path('src').resolve())),timeout=15).returncode == 75

@pytest.mark.parametrize('boundary',['before','after'])
def test_rollback_crash(tmp_path,boundary):
    directory=ready(tmp_path)
    crash(tmp_path,'restore_commit','execute_restore','after')
    original=(directory/'original.sqlite').read_bytes()
    crash(tmp_path,'restore_rollback','rollback_restore',boundary)
    assert load(tmp_path)['state']=='ROLLBACK_PENDING'
    with pytest.raises(ValueError,match='active restore'):
        OperationJournal(tmp_path)
    assert rollback_restore(tmp_path,offline_confirmed=True,minimum_free=0)==directory
    assert load(tmp_path) is None
    assert (directory/'original.sqlite').read_bytes()==original
    assert list(directory.glob('failed-live-*.sqlite'))
    OperationJournal(tmp_path).close()

def test_rollback_tamper(tmp_path):
    directory=ready(tmp_path)
    crash(tmp_path,'restore_commit','execute_restore','after')
    (directory/'original.sqlite').write_bytes(b'bad')
    with pytest.raises(ValueError,match='hash mismatch'):
        rollback_restore(tmp_path,offline_confirmed=True,minimum_free=0)
    assert load(tmp_path)['state']=='REPLACE_PENDING'
