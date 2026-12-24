import pytest
from patent_collector.pagination import journal_page
from patent_collector.operation_journal import OperationJournal
from patent_collector.revision_recovery import RevisionJournal, report_journal

@pytest.mark.parametrize('kind',['operations','checkpoints'])
def test_tied_pages(tmp_path,kind):
    op=OperationJournal(tmp_path)
    for i in range(7):
        ident=op.start('US',2026,str(i))
        for rev in (1,2): RevisionJournal(op.db,ident).prepare('key',rev)
    for table in ('operation','revision_checkpoint'): op.db.execute('UPDATE '+table+" SET updated='same'")
    op.db.commit(); op.close()
    expected=report_journal(tmp_path,100)[kind]; rows=[]; token=None
    for _ in range(20):
        page=journal_page(tmp_path,kind,3,token); rows.extend(page['items']); token=page['next_cursor']
        if token is None: break
    assert rows==expected and token is None

@pytest.mark.parametrize('token',['','!!!','e30','a'*17000])
def test_invalid_cursor(tmp_path,token):
    with pytest.raises(ValueError): journal_page(tmp_path,'operations',cursor=token)

def test_scope(tmp_path):
    from patent_collector.pagination import encode
    with pytest.raises(ValueError): journal_page(tmp_path,'operations',cursor=encode('checkpoints',['a','b','c',1]))

def test_missing_readonly(tmp_path):
    assert not journal_page(tmp_path,'operations')['exists']
    assert not list(tmp_path.iterdir())

@pytest.fixture(autouse=True)
def cursor_key(monkeypatch):
    monkeypatch.setenv('PATENT_COLLECTOR_CURSOR_KEY','test-key-'*5)

def test_signed_cursor(tmp_path):
    op=OperationJournal(tmp_path)
    for i in range(3): op.start('US',2026,str(i))
    token=journal_page(tmp_path,'operations',1)['next_cursor']
    with pytest.raises(ValueError): journal_page(tmp_path,'operations',1,token[:-1]+('a' if token[-1]!='a' else 'b'))
    other=tmp_path/'other'; other.mkdir()
    with pytest.raises(ValueError): journal_page(other,'operations',1,token)
    op.start('US',2026,'new'); op.close()
    with pytest.raises(ValueError,match='restart'): journal_page(tmp_path,'operations',1,token)

def test_page_index(tmp_path):
    op=OperationJournal(tmp_path)
    ident=op.start('US',2026,'a'); RevisionJournal(op.db,ident)
    for table,order in [('operation','updated DESC,id ASC'),('revision_checkpoint','updated DESC,operation_id ASC,document_key ASC,revision ASC')]:
        plan=str(op.db.execute('EXPLAIN QUERY PLAN SELECT * FROM '+table+' ORDER BY '+order+' LIMIT 10').fetchall())
        assert 'idx_'+table+'_page' in plan and 'TEMP B-TREE' not in plan
    op.close()

@pytest.mark.parametrize('action',["UPDATE operation SET error='changed'", 'DELETE FROM operation', "INSERT INTO operation VALUES ('external','US',2026,'DONE','h','now',NULL)"])
def test_external_generation(tmp_path,action):
    import sqlite3
    op=OperationJournal(tmp_path)
    for i in range(3): op.start('US',2026,str(i))
    cursor=journal_page(tmp_path,'operations',1)['next_cursor']
    op.close()
    with sqlite3.connect(tmp_path/'mirror-operations.sqlite') as db:
        db.execute(action)
    with pytest.raises(ValueError,match='restart'): journal_page(tmp_path,'operations',1,cursor)

def test_generation_rollback(tmp_path):
    op=OperationJournal(tmp_path)
    for i in range(3): op.start('US',2026,str(i))
    cursor=journal_page(tmp_path,'operations',1)['next_cursor']
    op.db.execute("UPDATE operation SET error='changed'"); op.db.rollback(); op.close()
    assert journal_page(tmp_path,'operations',1,cursor)['items']

@pytest.mark.parametrize('damage', ['DROP TRIGGER page_gen_operation_update', "UPDATE page_generation SET generation=-1 WHERE name='operation'", "UPDATE page_generation SET epoch='bad' WHERE name='operation'"])
def test_generation_damage(tmp_path,damage):
    op=OperationJournal(tmp_path)
    for i in range(3): op.start('US',2026,str(i))
    op.db.execute(damage); op.db.commit(); op.close()
    with pytest.raises(ValueError,match='integrity'): journal_page(tmp_path,'operations',1)

def test_replaced_trigger(tmp_path):
    op=OperationJournal(tmp_path)
    op.start('US',2026,'a')
    op.db.execute('DROP TRIGGER page_gen_operation_update')
    op.db.execute('CREATE TRIGGER page_gen_operation_update AFTER UPDATE ON operation BEGIN SELECT 1; END')
    op.db.commit(); op.close()
    with pytest.raises(ValueError,match='integrity'): journal_page(tmp_path,'operations')

def test_cursor_expiry(tmp_path,monkeypatch):
    import patent_collector.pagination as p
    op=OperationJournal(tmp_path)
    for i in range(3): op.start('US',2026,str(i))
    op.close()
    monkeypatch.setattr(p.time,'time',lambda:1000)
    cursor=journal_page(tmp_path,'operations',1)['next_cursor']
    monkeypatch.setattr(p.time,'time',lambda:4601)
    with pytest.raises(ValueError,match='expired'): journal_page(tmp_path,'operations',1,cursor)

@pytest.mark.parametrize('kind,table,key', [('operations','operation','updated'),('checkpoints','revision_checkpoint','document_key')])
def test_null_sort_key(tmp_path,kind,table,key):
    op=OperationJournal(tmp_path)
    ident=op.start('US',2026,'a')
    RevisionJournal(op.db,ident).prepare('key',1)
    op.db.execute(f'UPDATE {table} SET {key}=NULL'); op.db.commit(); op.close()
    with pytest.raises(ValueError,match='NULL'): journal_page(tmp_path,kind)

def test_file_replacement(tmp_path):
    import shutil
    op=OperationJournal(tmp_path)
    for i in range(3): op.start('US',2026,str(i))
    op.close()
    cursor=journal_page(tmp_path,'operations',1)['next_cursor']
    path=tmp_path/'mirror-operations.sqlite'
    replacement=tmp_path/'replacement.sqlite'
    shutil.copyfile(path,replacement); replacement.replace(path)
    with pytest.raises(ValueError,match='restart'): journal_page(tmp_path,'operations',1,cursor)
