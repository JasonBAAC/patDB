import subprocess,sys,os,sqlite3
from test_parser_storage import RAW
from patent_collector.pipeline import collect
from patent_collector.journal import recover
from patent_collector.core import sha256_bytes
from patent_collector.integrity import audit

def test_replay_without_sources(tmp_path):
    f=tmp_path/'source.xml'; f.write_bytes(RAW)
    a=tmp_path/'a.TIF'; a.write_bytes(b'image')
    code='''import os,sys
from patent_collector import journal
from patent_collector.pipeline import collect
from pathlib import Path
original=journal.stage
def crash(db,year,digest,state):
    if state=='BLOB_READY': os._exit(77)
    original(db,year,digest,state)
journal.stage=crash
collect(Path(sys.argv[1]),[Path(sys.argv[2])],2026,0)
'''
    assert subprocess.run([sys.executable,'-c',code,str(tmp_path),str(f)],env={**os.environ,'PYTHONPATH':os.path.abspath('src')}).returncode==77
    f.unlink(); a.unlink(); (tmp_path/'assets/sha256'/sha256_bytes(b'image')).unlink()
    assert recover(tmp_path,0)['recovered']==1
    assert not audit(tmp_path)['issues']
    assert recover(tmp_path,0)['pending']==0

def test_writer_exclusion(tmp_path):
    import pytest
    db=sqlite3.connect(tmp_path/'writer-lock.sqlite'); db.execute('BEGIN EXCLUSIVE')
    try:
        with pytest.raises(sqlite3.OperationalError): recover(tmp_path,0)
    finally: db.close()
    assert recover(tmp_path,0)['pending']==0
