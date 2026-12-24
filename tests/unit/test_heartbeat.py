import subprocess, sys, time, os
from datetime import date
from patent_collector.operations import Operations
from patent_collector.heartbeat import Heartbeat
from patent_collector.core import CoreError
import pytest

def test_independent_renewal(tmp_path):
    op=Operations(tmp_path,0)
    job=op.plan('US',date(2026,7,1),date(2026,7,1))
    tid,_,_,token=op.acquire(job,0.6)
    with Heartbeat(tmp_path,tid,token,0.6):
        time.sleep(1.2)
        assert op.acquire(job,1) is None
    op.finish(tid,token,True)
    op.close()

def test_process_kill_takeover(tmp_path):
    op=Operations(tmp_path,0)
    job=op.plan('US',date(2026,7,1),date(2026,7,1))
    code='from patent_collector.operations import Operations; import sys,time; o=Operations(sys.argv[1],0); print(o.acquire(sys.argv[2],1)[3],flush=True); time.sleep(60)'
    env=dict(os.environ,PYTHONPATH=os.path.abspath('src'))
    p=subprocess.Popen([sys.executable,'-c',code,str(tmp_path),job],stdout=subprocess.PIPE,text=True,env=env)
    try: old=p.stdout.readline().strip(); assert old
    finally: p.kill(); p.wait(timeout=5); p.stdout.close()
    time.sleep(1.1)
    tid,_,_,new=op.acquire(job,5)
    assert int(new.split(':')[0])==int(old.split(':')[0])+1
    with pytest.raises(CoreError): op.finish(tid,old,True)
    op.finish(tid,new,True); op.close()
