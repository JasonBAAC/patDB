import pytest, subprocess, sys, os
from test_parser_storage import RAW
from patent_collector.pipeline import collect
from patent_collector.integrity import audit
from patent_collector.core import sha256_bytes
from patent_collector.journal import recover

@pytest.mark.parametrize('damage',['missing','corrupt'])
def test_repair(tmp_path,damage):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    a=tmp_path/'a.TIF'; a.write_bytes(b'image')
    assert collect(tmp_path,[f],2026,0)['succeeded']==1
    a.unlink(); assert collect(tmp_path,[f],2026,0)['skipped']==1
    p=tmp_path/'assets/sha256'/sha256_bytes(b'image')
    if damage=='missing': p.unlink()
    else: p.write_bytes(b'bad')
    assert audit(tmp_path)['issues'][0]['type']==damage
    assert len(audit(tmp_path,True,0)['repaired'])==1
    assert p.read_bytes()==b'image'
    assert not audit(tmp_path)['issues']

def test_orphan(tmp_path):
    p=tmp_path/'assets/sha256/orphan'; p.parent.mkdir(parents=True); p.write_bytes(b'x')
    assert audit(tmp_path)['unreferenced_candidates']==['orphan']
    assert p.exists()

def test_process_exit(tmp_path):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    code='''import os,sys
from pathlib import Path
from patent_collector import journal
from patent_collector.pipeline import collect
original=journal.stage
def crash(db,year,digest,state):
    if state=='DB_COMMITTED': os._exit(77)
    original(db,year,digest,state)
journal.stage=crash
collect(Path(sys.argv[1]),[Path(sys.argv[2])],2026,0)
'''
    r=subprocess.run([sys.executable,'-c',code,str(tmp_path),str(f)],env={**os.environ,'PYTHONPATH':os.path.abspath('src')})
    assert r.returncode==77
    assert recover(tmp_path,0)['recovered']==1
    assert recover(tmp_path,0)['pending']==0
