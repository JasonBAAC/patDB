import os, subprocess, sys
from pathlib import Path
import pytest
from test_parser_storage import RAW
from patent_collector import journal
from patent_collector.core import sha256_bytes

@pytest.mark.parametrize('point',['before','after'])
def test_intent_crash(tmp_path,point):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    a=tmp_path/'a.TIF'; a.write_bytes(b'image')
    script='''import os,sys
from patent_collector import integrity
from patent_collector.pipeline import collect
original=integrity.snapshot
def crash(*args):
    if sys.argv[2]=='after': original(*args)
    os._exit(73)
integrity.snapshot=crash
collect(sys.argv[1],[sys.argv[1]+'/source.xml'],2026,0)
'''
    r=subprocess.run([sys.executable,'-c',script,str(tmp_path),point],env=dict(os.environ,PYTHONPATH=str(Path('src').resolve())),timeout=20)
    assert r.returncode==73
    f.unlink()
    if point=='after': a.unlink()
    assert journal.recover(tmp_path,0)['recovered']==1
    assert journal.recover(tmp_path,0)['pending']==0
    assert (tmp_path/'assets/sha256'/sha256_bytes(b'image')).read_bytes()==b'image'

def test_inventory_pending_reference(tmp_path):
    import json
    from patent_collector.integrity import audit
    h=sha256_bytes(b'image')
    folder=tmp_path/'assets/sha256'; folder.mkdir(parents=True)
    (folder/h).write_bytes(b'image'); (folder/'tmp-partial').write_bytes(b'x')
    db=journal.connect(tmp_path)
    db.execute('INSERT INTO recovery_asset_intent VALUES (?,?,?)',(2026,h,json.dumps([{'status':'PRESENT','sha256':h}]))); db.commit(); db.close()
    report=audit(tmp_path)
    assert h not in report['unreferenced_candidates']
    assert report['temporary_candidates']==['assets/sha256/tmp-partial']
    assert report['asset_and_recovery_bytes']==6
