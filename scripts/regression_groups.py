"""Resumable, single-writer isolated regression runner."""
import argparse, hashlib, importlib.metadata, json, os, signal, subprocess, sys, time, tempfile, xml.etree.ElementTree as ET
from pathlib import Path
from contextlib import contextmanager
import sqlite3, uuid
from validate_release import atomic_report, ROOT


def fingerprint(timeout):
    h=hashlib.sha256()
    for p in sorted([ROOT/'pyproject.toml']+[p for d in ('src','tests','scripts','configs','prd') for p in (ROOT/d).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc']):
        h.update(str(p.relative_to(ROOT)).encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
    h.update(repr((sys.version,sys.executable,sys.platform,timeout,sorted((d.metadata['Name'],d.version) for d in importlib.metadata.distributions()))).encode())
    return h.hexdigest()


def run_group(path, timeout):
    start=time.monotonic(); row={'module':path.name,'stats':{}}
    with tempfile.TemporaryDirectory() as d:
        xml=Path(d)/'result.xml'
        with open(Path(d)/'output','w+b') as log:
            proc=None
            try:
                proc=subprocess.Popen([sys.executable,'-m','pytest','-q',str(path),'--durations=10','-o','faulthandler_timeout=15','--junitxml',str(xml)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,start_new_session=os.name!='nt',creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name=='nt' else 0)
                row['returncode']=proc.wait(timeout=timeout)
                if xml.exists():
                    suites=list(ET.parse(xml).iter('testsuite'))
                    row['stats']={k:sum(int(s.get(k,0)) for s in suites) for k in ('tests','failures','errors','skipped')}
            except (subprocess.TimeoutExpired,OSError,ET.ParseError,KeyboardInterrupt) as e:
                row.update(returncode=None,error=type(e).__name__+': '+str(e))
                if proc is not None and proc.poll() is None:
                    if os.name=='nt':
                        subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,timeout=10)
                    else:
                        try: os.killpg(proc.pid,signal.SIGKILL)
                        except ProcessLookupError: pass
                    if proc.poll() is None: proc.kill()
                    proc.wait(timeout=10)
                if isinstance(e,KeyboardInterrupt): raise
            log.seek(0,2); log.seek(max(0,log.tell()-8000)); row['output']=log.read().decode(errors='replace')
    row['seconds']=round(time.monotonic()-start,2)
    return row


def summarize(rows, names, fp):
    groups=[rows[n] for n in names if n in rows]
    stats={k:sum(g['stats'].get(k,0) for g in groups) for k in ('tests','failures','errors','skipped')}
    complete=len(groups)==len(names) and bool(names)
    ready=complete and all(g.get('returncode')==0 and g['stats'].get('tests',0)>0 for g in groups) and not any(stats[k] for k in ('failures','errors','skipped'))
    return dict(fingerprint=fp,groups=groups,stats=stats,complete=complete,isolated_tests_passed=ready,production_enabled=False)


@contextmanager
def report_lock(path):
    path=Path(path).resolve()
    db=sqlite3.connect(str(path)+'.lock.sqlite',timeout=0)
    try:
        try: db.execute('BEGIN EXCLUSIVE')
        except sqlite3.OperationalError as exc: raise RuntimeError('Report already locked or unavailable') from exc
        yield
    finally: db.close()


def load_rows(path, fp, paths):
    if not path.exists(): return {}
    try:
        old=json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(old,dict): raise ValueError('Invalid report')
        if old.get('fingerprint')!=fp: return {}
        rows={}
        for g in old['groups']:
            n=g['module']; stats=g['stats']
            if n not in paths or n in rows or not isinstance(stats,dict): raise ValueError('Invalid group')
            if any(type(v) is not int or v<0 for v in stats.values()): raise ValueError('Invalid counts')
            if g.get('returncode')==0 and any(k not in stats for k in ('tests','failures','errors','skipped')): raise ValueError('Missing counts')
            rows[n]=g
        return rows
    except (ValueError,KeyError,TypeError,AttributeError):
        path.rename(path.with_name(path.name+'.corrupt-'+uuid.uuid4().hex))
        return {}


def main():
    p=argparse.ArgumentParser(); p.add_argument('--timeout',type=int,default=30); p.add_argument('--report',type=Path,required=True); p.add_argument('--resume',action='store_true'); p.add_argument('--retry-failed',action='store_true'); p.add_argument('--module',action='append'); p.add_argument('--max-groups',type=int); a=p.parse_args()
    if a.timeout<=0 or (a.max_groups is not None and a.max_groups<=0): p.error('positive limits required')
    paths={x.name:x for x in sorted((ROOT/'tests/unit').glob('test_*.py'))}; names=list(paths)
    if set(a.module or [])-set(names): p.error('unknown module')
    a.report=a.report.resolve()
    try:
        with report_lock(a.report): return execute(a,paths,names)
    except RuntimeError as exc:
        print(str(exc),file=sys.stderr); return 1


def execute(a,paths,names):
    fp=fingerprint(a.timeout)
    rows=load_rows(a.report,fp,paths) if a.resume else {}
    atomic_report(a.report,summarize(rows,names,fp))
    count=0
    for n in names:
        if a.module and n not in a.module: continue
        if n in rows and not (a.retry_failed and (rows[n].get('returncode')!=0 or rows[n]['stats'].get('skipped',0) or not rows[n]['stats'].get('tests'))): continue
        if a.max_groups is not None and count>=a.max_groups: break
        rows[n]=run_group(paths[n],a.timeout); count+=1
        if fingerprint(a.timeout)!=fp:
            atomic_report(a.report,summarize({},names,fingerprint(a.timeout))); return 1
        atomic_report(a.report,summarize(rows,names,fp))
    return 0 if summarize(rows,names,fp)['isolated_tests_passed'] else 1
if __name__=='__main__': raise SystemExit(main())
