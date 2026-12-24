import os, sqlite3, subprocess, sys
import pytest
from patent_collector.quarantine import quarantine, inventory, reclamation_plan, duplicate_analysis, recover_quarantine

def seed(root):
    p=root/'assets/sha256/temp'; p.parent.mkdir(parents=True); p.write_bytes(b'abc'); return p

def test_inventory_corruption(tmp_path):
    seed(tmp_path); i=quarantine(tmp_path,'assets/sha256/temp',0)
    assert not inventory(tmp_path)['issues']
    (tmp_path/'quarantine/files'/i).write_bytes(b'bad')
    assert inventory(tmp_path)['issues']; assert not reclamation_plan(tmp_path)['candidates']

def test_retention(tmp_path):
    seed(tmp_path); quarantine(tmp_path,'assets/sha256/temp',0)
    assert not reclamation_plan(tmp_path)['candidates']
    with sqlite3.connect(tmp_path/'quarantine.sqlite') as db: db.execute('UPDATE quarantine SET created_at=1')
    r=reclamation_plan(tmp_path); assert r['estimated_bytes']==3 and not r['deletion_enabled']

def test_duplicates(tmp_path):
    p=seed(tmp_path); p.with_name('other').write_bytes(b'abc'); os.link(p,p.with_name('link'))
    assert duplicate_analysis(tmp_path)['groups'][0]['duplicate_logical_bytes']==3

@pytest.mark.parametrize('restore_mode',[False,True])
def test_process_exit(tmp_path,restore_mode):
    p=seed(tmp_path); ident=quarantine(tmp_path,'assets/sha256/temp',0) if restore_mode else ''
    code='''import os,sys
from pathlib import Path
from patent_collector import quarantine as q
original=q.move
def crash(*args):
    original(*args); os._exit(77)
q.move=crash
root=Path(sys.argv[1])
if sys.argv[2]: q.restore(root,sys.argv[2])
else: q.quarantine(root,'assets/sha256/temp',0)
'''
    env=dict(os.environ,PYTHONPATH=os.path.abspath('src'))
    assert subprocess.run([sys.executable,'-c',code,str(tmp_path),ident],env=env).returncode==77
    assert not recover_quarantine(tmp_path)['failed']; assert p.read_bytes()==b'abc'
