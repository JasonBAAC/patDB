import sqlite3
from patent_collector.reference_registry import registry
from patent_collector.references import reference_report


def test_registry_refresh_and_stale(tmp_path):
    assert registry(tmp_path)['registry_status']=='MISSING'
    assert registry(tmp_path,True,0)['registry_status']=='REFRESHED'
    assert registry(tmp_path)['registry_status']=='CURRENT'
    p=tmp_path/'db'/'unknown'; p.parent.mkdir(); p.write_bytes(b'x')
    r=registry(tmp_path)
    assert r['registry_status']=='STALE' and r['issues'] and not r['deletion_enabled']


def test_registry_detects_corruption(tmp_path):
    registry(tmp_path,True,0)
    with sqlite3.connect(tmp_path/'reference-registry.sqlite') as db:
        db.execute("UPDATE census SET payload='bad'")
    assert registry(tmp_path)['registry_status']=='CORRUPT'


def test_missing_recovery_bytes(tmp_path):
    with sqlite3.connect(tmp_path/'collection.sqlite') as db:
        db.execute('CREATE TABLE recovery_asset_manifest(year,digest,payload)')
        db.execute('INSERT INTO recovery_asset_manifest VALUES (?,?,?)',(2026,'a'*64,'[]'))
    assert registry(tmp_path)['issues']


def test_db_symlink(tmp_path):
    target=tmp_path/'other'; target.mkdir(); (tmp_path/'db').symlink_to(target, target_is_directory=True)
    assert reference_report(tmp_path)['issues']
