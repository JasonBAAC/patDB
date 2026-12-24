import os, subprocess, sys
from pathlib import Path
import pytest
from test_parser_storage import RAW
from patent_collector import journal
from patent_collector.pipeline import collect
from patent_collector.migration import migrate
from patent_collector.core import sha256_bytes

@pytest.mark.parametrize('point',['before','after'])
def test_asset_publication_crash(tmp_path,point):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    a=tmp_path/'a.TIF'; a.write_bytes(b'image')
    script='''import os,sys
from patent_collector import journal
from patent_collector.pipeline import collect
original=journal.atomic_create
def crash(path,data,minimum):
    if path.parent.name=='sha256':
        if sys.argv[2]=='after': original(path,data,minimum)
        os._exit(73)
    return original(path,data,minimum)
journal.atomic_create=crash
collect(sys.argv[1],[sys.argv[1]+'/source.xml'],2026,0)
'''
    r=subprocess.run([sys.executable,'-c',script,str(tmp_path),point],env=dict(os.environ,PYTHONPATH=str(Path('src').resolve())),timeout=20)
    assert r.returncode==73
    f.unlink(); a.unlink()
    assert journal.recover(tmp_path,0)['recovered']==1
    assert journal.recover(tmp_path,0)['pending']==0
    assert (tmp_path/'assets/sha256'/sha256_bytes(b'image')).read_bytes()==b'image'


def test_migration_snapshot_crash(tmp_path):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    (tmp_path/'a.TIF').write_bytes(b'image')
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    db=journal.connect(tmp_path); db.execute('DELETE FROM recovery_asset_manifest'); db.commit(); db.close()
    (tmp_path/'recovery/assets'/sha256_bytes(b'image')).unlink()
    script='''import os,sys
from patent_collector import migration
original=migration.snapshot
def crash(*args):
    original(*args); os._exit(73)
migration.snapshot=crash
migration.migrate(sys.argv[1],0)
'''
    r=subprocess.run([sys.executable,'-c',script,str(tmp_path)],env=dict(os.environ,PYTHONPATH=str(Path('src').resolve())),timeout=20)
    assert r.returncode==73
    assert migrate(tmp_path,0)['migrated']==1
    assert migrate(tmp_path,0)['unchanged']==1
