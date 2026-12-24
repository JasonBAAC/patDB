import json
import pytest
from patent_collector.operation_journal import OperationJournal
from patent_collector.revision_recovery import RevisionJournal, verify_revision
from patent_collector.core import sha256_bytes


def test_checkpoint(tmp_path):
    op=OperationJournal(tmp_path)
    ident=op.start('US',2026,'hash')
    j=RevisionJournal(op.db,ident)
    j.prepare('key',1)
    op.close()
    op=OperationJournal(tmp_path)
    assert op.db.execute('SELECT state FROM revision_checkpoint').fetchone()==('PREPARED',)
    j=RevisionJournal(op.db,ident)
    j.committed('key',1)
    with pytest.raises(ValueError): j.committed('key',1)
    op.close()


def test_evidence(tmp_path):
    raw=b'<xml/>'; h=sha256_bytes(raw)
    p=tmp_path/'recovery/raw'/f'{h}.xml'; p.parent.mkdir(parents=True); p.write_bytes(raw)
    blob=b'image'; b=sha256_bytes(blob)
    a=tmp_path/'assets/sha256'/b; a.parent.mkdir(parents=True); a.write_bytes(blob)
    assets=[('key',1,0,json.dumps(dict(status='PRESENT',sha256=b,relative_path=f'assets/sha256/{b}')))]
    payload=json.dumps(dict(raw_sha256=h))
    verify_revision(tmp_path,h,payload,assets)
    a.write_bytes(b'bad')
    with pytest.raises(ValueError): verify_revision(tmp_path,h,payload,assets)
    p.unlink()
    with pytest.raises(ValueError): verify_revision(tmp_path,h,payload,[])


def test_read_only_report(tmp_path):
    from patent_collector.revision_recovery import report_journal
    assert not report_journal(tmp_path)['exists']
    assert not list(tmp_path.iterdir())
    op=OperationJournal(tmp_path); ident=op.start('US',2026,'hash')
    RevisionJournal(op.db,ident).prepare('key',1); op.close()
    result=report_journal(tmp_path,1)
    assert result['operations'][0]['state']=='RUNNING'
    assert result['checkpoints'][0]['state']=='PREPARED'


@pytest.mark.parametrize('point',['before','after'])
def test_mirror_process_death(tmp_path,point):
    pytest.importorskip('duckdb')
    import os, subprocess, sys
    from pathlib import Path
    from test_reconciliation import setup
    from patent_collector.pipeline import sync_partition
    setup(tmp_path)
    script='''import os,sys
from patent_collector import pipeline
original=pipeline.commit
def crash(db):
    if type(db).__module__.startswith(('duckdb','_duckdb')):
        if db.execute('SELECT count(*) FROM applied_events').fetchone()[0]:
            if sys.argv[2]=='after': original(db)
            os._exit(73)
    original(db)
pipeline.commit=crash
from pathlib import Path
pipeline.sync_partition(Path(sys.argv[1]),'US',2026,0)
'''
    result=subprocess.run([sys.executable,'-c',script,str(tmp_path),point],env=dict(os.environ,PYTHONPATH=str(Path('src').resolve())),timeout=30)
    assert result.returncode==73
    sync_partition(tmp_path,'US',2026,0)
    from patent_collector.revision_recovery import report_journal
    assert {r['state'] for r in report_journal(tmp_path)['operations']}=={'INTERRUPTED','VERIFIED'}

def test_negative_journal_offset(tmp_path):
    import pytest
    from patent_collector.revision_recovery import report_journal
    with pytest.raises(ValueError): report_journal(tmp_path,offset=-1)

def test_multiple_journal_pages(tmp_path):
    from patent_collector.revision_recovery import report_journal
    op=OperationJournal(tmp_path)
    for i in range(5):
        ident=op.start('US',2026,str(i))
        RevisionJournal(op.db,ident).prepare('key',1)
    op.close()
    full=report_journal(tmp_path,10)
    for key in ('operations','checkpoints'):
        assert len(full[key])==5
        assert sum((report_journal(tmp_path,2,i)[key] for i in (0,2,4)),[])==full[key]
        assert not report_journal(tmp_path,2,6)[key]
