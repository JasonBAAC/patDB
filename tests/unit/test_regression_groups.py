import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
from regression_groups import summarize, fingerprint

def test_partial_and_complete():
    row={'module':'a','returncode':0,'stats':{'tests':2}}
    assert not summarize({'a':row},['a','b'],'x')['isolated_tests_passed']
    assert summarize({'a':row},['a'],'x')['isolated_tests_passed']
    row['stats']['skipped']=1
    assert not summarize({'a':row},['a'],'x')['isolated_tests_passed']

def test_fingerprint_timeout():
    assert fingerprint(30)==fingerprint(30)
    assert fingerprint(30)!=fingerprint(31)

def test_report_lock(tmp_path):
    import pytest
    from regression_groups import report_lock
    p=tmp_path/'report.json'
    with report_lock(p):
        with pytest.raises(RuntimeError):
            with report_lock(p): pass
    with report_lock(p): pass


def test_corrupt_checkpoint(tmp_path):
    from regression_groups import load_rows
    p=tmp_path/'report.json'; p.write_text('{broken')
    assert load_rows(p,'fp',{'a':None})=={}
    assert not p.exists()
    assert len(list(tmp_path.glob('*.corrupt-*')))==1


def test_invalid_checkpoint(tmp_path):
    import json
    from regression_groups import load_rows
    p=tmp_path/'report.json'
    p.write_text(json.dumps({'fingerprint':'fp','groups':[{'module':'a','stats':{'tests':-1}}]}))
    assert load_rows(p,'fp',{'a':None})=={}


def test_cross_process_lock(tmp_path):
    import subprocess
    from regression_groups import report_lock
    p=tmp_path/'report.json'
    cmd=[sys.executable,'-c','from regression_groups import report_lock; import sys;\nwith report_lock(sys.argv[1]): pass',str(p)]
    with report_lock(p):
        result=subprocess.run(cmd,cwd=Path(__file__).resolve().parents[2]/'scripts',capture_output=True,timeout=10)
        assert result.returncode!=0 and b'Report already locked' in result.stderr
    assert subprocess.run(cmd,cwd=Path(__file__).resolve().parents[2]/'scripts',timeout=10).returncode==0


def test_timeout_terminates_child(tmp_path):
    from regression_groups import run_group
    p=tmp_path/'test_sleep.py'
    p.write_text('import time\ndef test_sleep(): time.sleep(60)\n')
    row=run_group(p,1)
    assert row['returncode'] is None and 'TimeoutExpired' in row['error']
    assert row['seconds']<15


def test_source_change_invalidates_checkpoint(tmp_path,monkeypatch):
    import regression_groups as r
    import json
    monkeypatch.setattr(r,'ROOT',tmp_path)
    (tmp_path/'pyproject.toml').write_text('old')
    fp=r.fingerprint(30)
    p=tmp_path/'report.json'
    p.write_text(json.dumps({'fingerprint':fp,'groups':[{'module':'a','returncode':0,'stats':{'tests':1,'failures':0,'errors':0,'skipped':0}}]}))
    assert r.load_rows(p,fp,{'a':None})
    (tmp_path/'pyproject.toml').write_text('new')
    assert r.load_rows(p,r.fingerprint(30),{'a':None})=={}
