import os, subprocess, sys
from pathlib import Path
import pytest
from test_parser_storage import RAW
from patent_collector import journal
from patent_collector.storage import Store

@pytest.mark.parametrize('point',['before','after'])
def test_process_death_at_revision_commit(tmp_path,point):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    (tmp_path/'a.TIF').write_bytes(b'fixture asset')
    script='''import os,sys
from patent_collector import storage
from patent_collector.pipeline import collect
original=storage.commit
def crash(db):
    if db.in_transaction and db.execute("SELECT count(*) FROM document_revision").fetchone()[0]:
        if sys.argv[2]=='after': original(db)
        os._exit(73)
    original(db)
storage.commit=crash
collect(sys.argv[1],[sys.argv[1]+'/source.xml'],2026,0)
'''
    env=dict(os.environ,PYTHONPATH=str(Path('src').resolve()))
    result=subprocess.run([sys.executable,'-c',script,str(tmp_path),point],env=env,timeout=20)
    assert result.returncode==73
    f.unlink(); (tmp_path/'a.TIF').unlink()
    assert journal.recover(tmp_path,0)['recovered']==1
    assert journal.recover(tmp_path,0)['pending']==0
    s=Store(tmp_path,'US',2026,minimum=0)
    try:
        for table in ('document_revision','outbox','document_asset'):
            assert s.db.execute('SELECT count(*) FROM '+table).fetchone()==(1,)
    finally: s.close()

def test_barrier_blocks_transfer(tmp_path):
    from patent_collector.operations import Operations
    from datetime import date
    import sqlite3
    a=Operations(tmp_path,0); b=Operations(tmp_path,0)
    try:
        job=a.plan('US',date(2026,1,1),date(2026,1,1)); tid,_,_,token=a.acquire(job)
        b.db.execute('PRAGMA busy_timeout=0')
        with a.commit_barrier(tid,token):
            with pytest.raises(sqlite3.OperationalError): b.acquire(job)
        assert b.acquire(job) is None
    finally: a.close(); b.close()
