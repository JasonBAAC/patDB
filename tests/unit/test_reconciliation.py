import sqlite3
from contextlib import closing
from test_parser_storage import RAW
from patent_collector.pipeline import collect
from patent_collector.reconciliation import reconcile


def setup(root, raw=RAW):
    f=root/'source.xml'; f.write_bytes(raw); (root/'a.TIF').write_bytes(b'image')
    assert collect(root,[f],2026,0)['succeeded']==1
    return root/'db/sqlite/US/2026.sqlite'


def test_backfill(tmp_path):
    p=setup(tmp_path)
    assert not reconcile(tmp_path)['issues']
    with closing(sqlite3.connect(p)) as db, db: db.execute('DELETE FROM document_asset')
    assert len(reconcile(tmp_path)['planned'])==1
    assert reconcile(tmp_path,True,0)['applied']==1
    assert reconcile(tmp_path,True,0)['applied']==0


def test_wrong_ordinal(tmp_path):
    p=setup(tmp_path)
    with closing(sqlite3.connect(p)) as db, db: db.execute('UPDATE document_asset SET ordinal=2')
    assert reconcile(tmp_path,True,0)['issues']


def test_corrupt_snapshot(tmp_path):
    p=setup(tmp_path)
    with closing(sqlite3.connect(p)) as db, db: db.execute('DELETE FROM document_asset')
    next((tmp_path/'recovery/assets').iterdir()).write_bytes(b'bad')
    r=reconcile(tmp_path,True,0); assert r['issues'] and r['applied']==0


def test_zero_assets(tmp_path):
    setup(tmp_path,RAW.replace(b'<img file="a.TIF"/>',b''))
    assert not reconcile(tmp_path)['issues']


def test_partial_backfill(tmp_path):
    p=setup(tmp_path,RAW.replace(b'<img file="a.TIF"/>',b'<img file="a.TIF"/><img file="a.TIF"/>'))
    with closing(sqlite3.connect(p)) as db, db: db.execute('DELETE FROM document_asset WHERE ordinal=0')
    assert reconcile(tmp_path)['planned'][0]['count']==1
    assert reconcile(tmp_path,True,0)['applied']==1
    assert not reconcile(tmp_path)['issues']


def test_missing_manifest(tmp_path):
    setup(tmp_path)
    with closing(sqlite3.connect(tmp_path/'collection.sqlite')) as db, db: db.execute('DELETE FROM recovery_asset_manifest')
    assert reconcile(tmp_path,True,0)['issues']


def test_rollback(tmp_path):
    p=setup(tmp_path,RAW.replace(b'<img file="a.TIF"/>',b'<img file="a.TIF"/><img file="a.TIF"/>'))
    with closing(sqlite3.connect(p)) as db, db:
        db.execute('DELETE FROM document_asset')
        db.execute("CREATE TRIGGER fail_insert BEFORE INSERT ON document_asset WHEN NEW.ordinal=1 BEGIN SELECT RAISE(ABORT,'test'); END")
    r=reconcile(tmp_path,True,0)
    assert r['issues'] and r['applied']==0
    with closing(sqlite3.connect(p)) as db: assert db.execute('SELECT count(*) FROM document_asset').fetchone()==(0,)


def test_registry_integration(tmp_path):
    p=setup(tmp_path)
    with closing(sqlite3.connect(p)) as db, db: db.execute('DELETE FROM document_asset')
    r=reconcile(tmp_path,True,0)
    assert r['applied']==1 and r['registry_after']=='REFRESHED'
    assert r['fingerprint_before']!=r['fingerprint_after']
    assert reconcile(tmp_path)['registry_after']=='CURRENT'
    assert r['mirror']['partitions'][0]['status']=='NOT_LOADED'


def test_task_conflict(tmp_path):
    p=setup(tmp_path)
    with closing(sqlite3.connect(p)) as db, db: db.execute('DELETE FROM document_asset')
    with closing(sqlite3.connect(tmp_path/'collection.sqlite')) as db, db: db.execute("UPDATE task SET status='FAILED'")
    r=reconcile(tmp_path,True,0)
    assert r['issues'] and not r['applied']


def test_orphan_mirror(tmp_path):
    from patent_collector.consistency import mirror_report
    p=tmp_path/'db/duckdb/US/2026.duckdb'; p.parent.mkdir(parents=True); p.touch()
    assert mirror_report(tmp_path)['issues']
