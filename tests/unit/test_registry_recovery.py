import sqlite3
from test_reconciliation import setup
from test_parser_storage import RAW
from patent_collector.reconciliation import reconcile
from patent_collector.reference_registry import registry
from patent_collector.registry_recovery import pending


def test_pending_replay(tmp_path, monkeypatch):
    import patent_collector.reconciliation as module
    p=setup(tmp_path)
    with sqlite3.connect(p) as db: db.execute('DELETE FROM document_asset')
    original=module.registry
    def fail(root, refresh=False, minimum=0):
        if refresh: raise OSError('injected failure')
        return original(root)
    monkeypatch.setattr(module,'registry',fail)
    r=reconcile(tmp_path,True,0)
    assert r['applied']==1 and r['issues'] and pending(tmp_path)
    monkeypatch.setattr(module,'registry',original)
    r=reconcile(tmp_path,True,0)
    assert r['applied']==0 and not r['issues'] and not pending(tmp_path)


def test_zero_asset_registry(tmp_path):
    setup(tmp_path,RAW.replace(b'<img file="a.TIF"/>',b''))
    assert not registry(tmp_path)['issues']


def test_logical_change(tmp_path):
    p=setup(tmp_path)
    registry(tmp_path,True,0)
    with sqlite3.connect(p) as db: db.execute("UPDATE document_revision SET payload='{}'")
    assert registry(tmp_path)['registry_status']=='STALE'


def test_process_exit_after_commit(tmp_path):
    import subprocess, sys, os
    p=setup(tmp_path)
    with sqlite3.connect(p) as db: db.execute('DELETE FROM document_asset')
    script='''import os, sys
from pathlib import Path
import patent_collector.reconciliation as m
original=m.registry
def crash(root, refresh=False, minimum=0):
    if refresh: os._exit(73)
    return original(root)
m.registry=crash
m.reconcile(Path(sys.argv[1]),True,0)
'''
    result=subprocess.run([sys.executable,'-c',script,str(tmp_path)],env=dict(os.environ,PYTHONPATH='src'))
    assert result.returncode==73 and pending(tmp_path)
    r=reconcile(tmp_path,True,0)
    assert r['applied']==0 and not r['issues'] and not pending(tmp_path)
