import sqlite3
import pytest
from test_parser_storage import RAW
from patent_collector.storage import Store
from patent_collector.parser import parse_uspto
from patent_collector.pipeline import collect
from patent_collector import recovery


def test_atomic_rollback_and_retry(tmp_path, monkeypatch):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    original=recovery.write_assets
    def fail(*args):
        original(*args)
        raise sqlite3.OperationalError('injected failure')
    monkeypatch.setattr(recovery,'write_assets',fail)
    assert collect(tmp_path,[f],2026,0)['failed']==1
    s=Store(tmp_path,'US',2026,minimum=0)
    try:
        assert s.db.execute('SELECT count(*) FROM document_revision').fetchone()[0]==0
        assert s.db.execute('SELECT count(*) FROM outbox').fetchone()[0]==0
    finally: s.close()
    monkeypatch.setattr(recovery,'write_assets',original)
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    assert collect(tmp_path,[f],2026,0)['skipped']==1


def test_relation_and_revision_rollback(tmp_path, monkeypatch):
    s=Store(tmp_path,'US',2026,minimum=0)
    try:
        r=parse_uspto(RAW); r['application_reference']={'country':'US','doc-number':'12345678'}
        assert s.put(r,RAW,asset_rows=[])==1
        assert s.db.execute('SELECT application_number FROM application_relation').fetchone()==('12345678',)
        raw=RAW.replace(b'Test',b'Changed'); r2=parse_uspto(raw)
        def fail(*args): raise sqlite3.OperationalError('injected')
        monkeypatch.setattr(recovery,'write_assets',fail)
        with pytest.raises(sqlite3.Error): s.put(r2,raw,asset_rows=[])
        assert s.db.execute('SELECT revision,is_current FROM document_revision').fetchall()==[(1,1)]
        assert s.db.execute('SELECT count(*) FROM outbox').fetchone()[0]==1
    finally: s.close()
