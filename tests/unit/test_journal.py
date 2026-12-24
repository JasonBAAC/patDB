import pytest
from test_parser_storage import RAW
from patent_collector.pipeline import collect
from patent_collector import journal
from patent_collector.storage import Store

@pytest.mark.parametrize('point',['BLOB_READY','DB_COMMITTED','COMPLETED'])
def test_replay(tmp_path,monkeypatch,point):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    original=journal.stage
    def crash(db,year,digest,state):
        if state==point: raise KeyboardInterrupt()
        original(db,year,digest,state)
    monkeypatch.setattr(journal,'stage',crash)
    with pytest.raises(KeyboardInterrupt): collect(tmp_path,[f],2026,0)
    f.unlink()
    monkeypatch.setattr(journal,'stage',original)
    assert journal.recover(tmp_path,0)['recovered']==1
    assert journal.recover(tmp_path,0)['pending']==0
    s=Store(tmp_path,'US',2026,minimum=0)
    try: assert s.db.execute('SELECT count(*) FROM document_revision').fetchone()==(1,)
    finally: s.close()

def test_backfill(tmp_path):
    from patent_collector.parser import parse_uspto
    s=Store(tmp_path,'US',2026,minimum=0)
    r=parse_uspto(RAW); r['application_reference']={'country':'US','doc-number':'123'}
    s.put(r,RAW); s.db.execute('DELETE FROM application_relation'); s.db.commit(); s.close()
    assert journal.backfill_relations(tmp_path,'US',2026,0)==1
    assert journal.backfill_relations(tmp_path,'US',2026,0)==0
