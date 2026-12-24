import runpy
from pathlib import Path
gate=runpy.run_path(str(Path(__file__).resolve().parents[2]/'scripts/validate_release.py'))['gate']
def test_gate():
    good=dict(tests=1,failures=0,errors=0,skipped=0)
    assert gate(good,'1.2',0)
    assert not gate(good,None,0)
    assert not gate(good,'1.2',None)
    assert not gate({},'1.2',0)
    for k in ('failures','errors','skipped'):
        assert not gate(good|{k:1},'1.2',0)

def test_diagnostics():
    mod=runpy.run_path(str(Path(__file__).resolve().parents[2]/'scripts/validate_release.py'))
    assert mod['diagnostics']({},None,None,0,10,False)==['DUCKDB_UNAVAILABLE','PYTEST_FAILED','RESULTS_MISSING','DISK_SPACE_LOW','TIMEOUT_PLUGIN_MISSING']
    assert mod['diagnostics'](dict(tests=1,failures=0,errors=0,skipped=0),'1',0,10,10,True)==[]

def test_atomic_report(tmp_path):
    import json
    mod=runpy.run_path(str(Path(__file__).resolve().parents[2]/'scripts/validate_release.py'))
    p=tmp_path/'report.json'; p.write_text('old')
    mod['atomic_report'](p,{'ok':True})
    assert json.loads(p.read_text())=={'ok':True}
    assert list(tmp_path.iterdir())==[p]
