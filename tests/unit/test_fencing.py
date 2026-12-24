import sqlite3
from datetime import date
import pytest
from patent_collector.fencing import fenced, commit
from patent_collector.operations import Operations
from patent_collector.core import CoreError

def test_expired_commit_and_takeover(tmp_path, monkeypatch):
    import patent_collector.operations as module
    clock=[100.0]
    monkeypatch.setattr(module.time,'time',lambda:clock[0])
    op=Operations(tmp_path,0)
    job=op.plan('US',date(2026,7,1),date(2026,7,1))
    tid,_,_,token=op.acquire(job,5)
    db=sqlite3.connect(':memory:')
    db.execute('CREATE TABLE data(x)')
    db.execute('INSERT INTO data VALUES (1)')
    clock[0]=106
    with fenced(lambda:op.renew(tid,token,5)):
        with pytest.raises(CoreError): commit(db)
    db.rollback()
    assert db.execute('SELECT * FROM data').fetchall()==[]
    _,_,_,new=op.acquire(job,5)
    assert new!=token
    with pytest.raises(CoreError): op.finish(tid,token,True)
    with fenced(lambda:op.renew(tid,new,5)):
        db.execute('INSERT INTO data VALUES (2)'); commit(db)
    op.finish(tid,new,True)
    assert op.report(job)=={'SUCCEEDED':1}
    db.close(); op.close()

def test_guard_reset():
    db=sqlite3.connect(':memory:')
    def fail(): raise RuntimeError('expired')
    with pytest.raises(RuntimeError):
        with fenced(fail): commit(db)
    commit(db); db.close()
