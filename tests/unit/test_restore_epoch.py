import sqlite3
import pytest
from patent_collector.operation_journal import OperationJournal
from patent_collector.revision_recovery import RevisionJournal
from patent_collector.pagination import journal_page
from patent_collector.page_generation import rotate_epochs, token

@pytest.mark.parametrize('kind',['operations','checkpoints'])
def test_restore_epoch(tmp_path,monkeypatch,kind):
    monkeypatch.setenv('PATENT_COLLECTOR_CURSOR_KEY','test-key-'*5)
    op=OperationJournal(tmp_path)
    for i in range(3):
        ident=op.start('US',2026,str(i)); RevisionJournal(op.db,ident).prepare('key',1)
    op.db.commit(); op.close()
    path=tmp_path/'mirror-operations.sqlite'
    old=journal_page(tmp_path,kind,1)['next_cursor']
    backup=sqlite3.connect(':memory:')
    with sqlite3.connect(path) as db: db.backup(backup)
    with sqlite3.connect(path) as db: backup.backup(db)
    backup.close()
    assert rotate_epochs(tmp_path)==2
    with pytest.raises(ValueError,match='restart'): journal_page(tmp_path,kind,1,old)
    assert journal_page(tmp_path,kind,1)['next_cursor']

def test_rotation_atomic(tmp_path):
    op=OperationJournal(tmp_path); ident=op.start('US',2026,'a'); RevisionJournal(op.db,ident).prepare('key',1)
    op.db.commit(); before=token(op.db,'operation')
    op.db.execute("UPDATE page_generation SET epoch='bad' WHERE name='revision_checkpoint'"); op.db.commit()
    with pytest.raises(ValueError): rotate_epochs(tmp_path)
    assert token(op.db,'operation')==before
    op.close()

def test_missing_no_create(tmp_path):
    with pytest.raises(ValueError): rotate_epochs(tmp_path)
    assert not list(tmp_path.iterdir())
