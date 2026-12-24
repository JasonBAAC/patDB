import pytest
from test_restore_execute import ready
from test_restore_rollback import crash
from patent_collector.restore_commit import execute_restore
from patent_collector.restore_cancel import cancel_restore
from patent_collector.restore_rollback import rollback_restore
from patent_collector.operation_journal import OperationJournal

@pytest.mark.parametrize('action', ['restore','cancel','rollback'])
def test_retry(tmp_path, action):
    directory = ready(tmp_path)
    if action == 'rollback':
        crash(tmp_path,'restore_commit','execute_restore','after')
    fn = {'restore':execute_restore,'cancel':cancel_restore,'rollback':rollback_restore}[action]
    kwargs = {} if action == 'cancel' else dict(offline_confirmed=True,minimum_free=0)
    assert fn(tmp_path, operation_id=directory.name, **kwargs) == directory
    op = OperationJournal(tmp_path); op.start('US',2026,'new'); op.close()
    live = tmp_path/'mirror-operations.sqlite'; before = live.read_bytes()
    assert fn(tmp_path, operation_id=directory.name, **kwargs) == directory
    assert live.read_bytes() == before
    with pytest.raises(ValueError):
        fn(tmp_path, operation_id='../bad', **kwargs)


def test_wrong_active(tmp_path):
    ready(tmp_path)
    with pytest.raises(ValueError, match='Different active'):
        cancel_restore(tmp_path, operation_id='restore-prepared-other')


def test_tampered_receipt(tmp_path):
    directory=ready(tmp_path)
    cancel_restore(tmp_path)
    (directory/'cancelled.json').write_text('{}')
    with pytest.raises(ValueError, match='receipt'):
        cancel_restore(tmp_path, operation_id=directory.name)

@pytest.mark.parametrize('kind',['operations','checkpoints'])
@pytest.mark.parametrize('action',['restore','rollback'])
def test_cursor_invalidation(tmp_path, monkeypatch, kind, action):
    from patent_collector.pagination import journal_page
    from patent_collector.revision_recovery import RevisionJournal
    from patent_collector.restore_staging import prepare_restore
    from patent_collector.restore_commit import prepare_commit
    from test_restore_cancel import setup
    monkeypatch.setenv('PATENT_COLLECTOR_CURSOR_KEY','test-key-'*5)
    candidate=setup(tmp_path)
    for root in (tmp_path, candidate.parent):
        op=OperationJournal(root)
        for i in range(3):
            ident=op.start('US',2026,str(i)); RevisionJournal(op.db,ident).prepare('key',1)
        op.close()
    cursor=journal_page(tmp_path,kind,1)['next_cursor']; assert cursor
    prepare_restore(tmp_path,candidate,minimum_free=0); prepare_commit(tmp_path)
    if action=='rollback':
        crash(tmp_path,'restore_commit','execute_restore','after')
        rollback_restore(tmp_path,offline_confirmed=True,minimum_free=0)
    else:
        execute_restore(tmp_path,offline_confirmed=True,minimum_free=0)
    with pytest.raises(ValueError,match='restart'):
        journal_page(tmp_path,kind,1,cursor)
