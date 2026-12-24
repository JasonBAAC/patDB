import shutil, importlib.util, os
import argparse, json, subprocess, sys, tempfile, time
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[1]
def gate(stats, engine, code):
    return bool(engine and code == 0 and stats.get('tests',0)>0 and all(stats.get(k)==0 for k in ('failures','errors','skipped')))
def diagnostics(stats, engine, code, free, minimum, plugin):
    issues=[]
    if not engine: issues.append('DUCKDB_UNAVAILABLE')
    if code != 0: issues.append('PYTEST_FAILED')
    if not stats.get('tests'): issues.append('RESULTS_MISSING')
    for k in ('failures','errors','skipped'):
        if stats.get(k,0): issues.append('TEST_'+k.upper())
    if free < minimum: issues.append('DISK_SPACE_LOW')
    if not plugin: issues.append('TIMEOUT_PLUGIN_MISSING')
    return issues

def atomic_report(path, data):
    path=Path(path)
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
            tmp=Path(f.name)
            json.dump(data,f,indent=2)
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if tmp is not None: tmp.unlink(missing_ok=True)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--timeout',type=int,default=180); p.add_argument('--report',type=Path,required=True); p.add_argument('--test-timeout',type=int,default=60); p.add_argument('--storage-root',type=Path,default=ROOT); p.add_argument('--minimum-free',type=int,default=10_000_000_000); a=p.parse_args()
    if a.timeout<=0 or a.test_timeout<=0 or a.minimum_free<0: p.error('timeout must be positive')
    free=shutil.disk_usage(a.storage_root).free
    plugin=importlib.util.find_spec("pytest_timeout") is not None
    extra=["--timeout",str(a.test_timeout)] if plugin else []
    engine=None
    try:
        import duckdb
        with duckdb.connect(':memory:') as c: c.execute('SELECT 1').fetchone()
        engine=duckdb.__version__
    except Exception as exc: engine_error=str(exc)
    else: engine_error=None
    stats={}; timings=[]; code=None; error=None; start=time.monotonic()
    with tempfile.TemporaryDirectory() as d:
        xml=Path(d)/'results.xml'
        try:
            code=subprocess.run([sys.executable,'-m','pytest','-q','--durations=20','-o','faulthandler_timeout=30','--junitxml',str(xml)]+extra,cwd=ROOT,timeout=a.timeout).returncode
            if xml.exists():
                root=ET.parse(xml).getroot(); suites=[root] if root.tag=='testsuite' else root.findall('testsuite')
                stats={k:sum(int(s.get(k,0)) for s in suites) for k in ('tests','failures','errors','skipped')}
                timings=[{'test':t.get('classname')+'::'+t.get('name'),'seconds':float(t.get('time',0))} for t in root.iter('testcase')]
        except (subprocess.TimeoutExpired,OSError,ET.ParseError) as e: error=str(e); code=None
    issues=diagnostics(stats,engine,code,free,a.minimum_free,plugin)
    ready=gate(stats,engine,code) and not issues
    atomic_report(a.report,dict(platform=sys.platform,issues=issues,duckdb_error=engine_error,free_bytes=free,minimum_free_bytes=a.minimum_free,test_timeout_plugin=plugin,duckdb=engine,stats=stats,returncode=code,error=error,seconds=round(time.monotonic()-start,2),timings=timings,regression_gate_passed=ready,production_enabled=False))
    return 0 if ready else 1
if __name__=='__main__': raise SystemExit(main())
