import sqlite3
import pytest
from patent_collector.operation_journal import OperationJournal, fingerprint, tracked


def test_restart(tmp_path):
    j=OperationJournal(tmp_path)
    a=j.start('US',2026,'a'); j.close()
    j=OperationJournal(tmp_path)
    b=j.start('US',2026,'b'); j.finish(b,'VERIFIED')
    assert j.db.execute('SELECT state FROM operation WHERE id=?',(a,)).fetchone()==('INTERRUPTED',)
    with pytest.raises(ValueError): j.finish(b,'FAILED')
    j.close()


def test_failure(tmp_path):
    with pytest.raises(RuntimeError):
        with tracked(tmp_path,'US',2026,'a'): raise RuntimeError('secret')
    j=OperationJournal(tmp_path)
    assert j.db.execute('SELECT state,error FROM operation').fetchone()==('FAILED','RuntimeError')
    j.close()


def test_fingerprint():
    db=sqlite3.connect(':memory:'); db.execute('CREATE TABLE t(x TEXT)')
    db.execute('INSERT INTO t VALUES (?)', ('{"b":2,"a":1}',))
    q='SELECT x FROM t ORDER BY x'; a=fingerprint(db,q,(0,))
    db.execute('UPDATE t SET x=?', ('{ "a":1,"b":2 }',))
    assert fingerprint(db,q,(0,))==a
    db.execute('UPDATE t SET x=?', ('{"a":2}',))
    assert fingerprint(db,q,(0,))!=a
