from test_parser_storage import RAW
from patent_collector.pipeline import collect
from patent_collector.migration import migrate
from patent_collector.journal import connect, recover
from patent_collector.core import sha256_bytes

def test_migrate(tmp_path):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    a=tmp_path/'a.TIF'; a.write_bytes(b'image')
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    db=connect(tmp_path); db.execute('DELETE FROM recovery_asset_manifest'); db.commit(); db.close()
    backup=tmp_path/'recovery/assets'/sha256_bytes(b'image'); backup.unlink(); a.unlink(); f.unlink()
    assert migrate(tmp_path,0)['migrated']==1
    assert backup.read_bytes()==b'image'
    assert migrate(tmp_path,0)['unchanged']==1

def test_missing_evidence(tmp_path):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    db=connect(tmp_path); db.execute('DELETE FROM recovery_asset_manifest'); db.execute("UPDATE recovery_journal SET state='PREPARED'"); db.commit(); db.close()
    import sqlite3
    with sqlite3.connect(tmp_path/'db/sqlite/US/2026.sqlite') as part: part.execute('DELETE FROM document_asset')
    assert migrate(tmp_path,0)['unresolved']==1
    assert recover(tmp_path,0)['failed']==1

def test_dry_run(tmp_path):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    (tmp_path/'a.TIF').write_bytes(b'image')
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    db=connect(tmp_path); db.execute('DELETE FROM recovery_asset_manifest'); db.commit(); db.close()
    backup=tmp_path/'recovery/assets'/sha256_bytes(b'image'); backup.unlink()
    before=(tmp_path/'collection.sqlite').read_bytes()
    result=migrate(tmp_path,0,True)
    assert result['planned']==1 and result['migrated']==0
    assert not backup.exists() and (tmp_path/'collection.sqlite').read_bytes()==before
    assert migrate(tmp_path,0)['migrated']==1

def test_missing_schema_no_creation(tmp_path):
    result=migrate(tmp_path,0,True)
    assert result['unresolved']==1
    assert not (tmp_path/'collection.sqlite').exists()

def test_capacity_blocks_before_snapshot(tmp_path, monkeypatch):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    (tmp_path/'a.TIF').write_bytes(b'image')
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    db=connect(tmp_path); db.execute('DELETE FROM recovery_asset_manifest'); db.commit(); db.close()
    backup=tmp_path/'recovery/assets'/sha256_bytes(b'image'); backup.unlink()
    import patent_collector.migration as m
    import pytest
    plan=m.migrate(tmp_path,0,True)
    assert plan['estimated_total_bytes'] > plan['estimated_snapshot_bytes']
    def check(root, minimum, incoming=0):
        if incoming: raise OSError('capacity blocked')
    monkeypatch.setattr(m,'require_space',check)
    with pytest.raises(OSError): m.migrate(tmp_path,0)
    assert not backup.exists()
