import argparse, json, os, re, shutil, sqlite3, sys
from pathlib import Path
from importlib.resources import files
import yaml
import jsonschema
from . import __version__
RES = files('patent_collector').joinpath('resources')

from .config import load_config
from .core import Credentials, CoreError, ErrorCode, disk_level

def init_workspace(root):
    for name in ('raw','assets','db','logs','tmp','configs'):
        (root/name).mkdir(parents=True, exist_ok=True)
    try:
        with (root/'configs/default.yaml').open('x', encoding='utf-8') as f:
            f.write(RES.joinpath('default.yaml').read_text())
    except FileExistsError:
        pass

MAX_LIVE_LIMIT = 100  # DEC-012: at most 100 applications per batch


def main(argv=None):
    p = argparse.ArgumentParser(prog='patent-collector')
    p.add_argument('--config', type=Path)
    s = p.add_subparsers(dest='command', required=True)
    s.add_parser('version')
    q=s.add_parser('schema-probe'); q.add_argument('--database',type=Path,required=True)
    for name in ('quarantine-asset','restore-asset','recover-quarantine','storage-capacity'):
        q=s.add_parser(name); q.add_argument('--workspace',type=Path,required=True)
        if name=='quarantine-asset': q.add_argument('relative')
        if name=='restore-asset': q.add_argument('ident')
    for name in ('quarantine-list','reclamation-plan','duplicate-assets','asset-references'):
        q=s.add_parser(name); q.add_argument('--workspace',type=Path,required=True)
        if name=='reclamation-plan': q.add_argument('--days',type=int,default=30)
    q=s.add_parser('reference-registry'); q.add_argument('--workspace',type=Path,required=True); q.add_argument('--refresh',action='store_true')
    q=s.add_parser("reconcile-references"); q.add_argument("--workspace",type=Path,required=True); q.add_argument("--apply",action="store_true")
    q=s.add_parser('audit-assets'); q.add_argument('--workspace',type=Path,required=True); q.add_argument('--repair',action='store_true')
    q=s.add_parser('migrate-legacy'); q.add_argument('--workspace',type=Path,required=True); q.add_argument('--dry-run',action='store_true')
    q=s.add_parser('rotate-journal-epochs'); q.add_argument('--workspace',type=Path,required=True); q.add_argument('--offline-confirmed',action='store_true',required=True)
    q=s.add_parser('journal-page'); q.add_argument('--workspace',type=Path,required=True); q.add_argument('--table',choices=['operations','checkpoints'],required=True); q.add_argument('--limit',type=int,default=100); q.add_argument('--cursor')
    q=s.add_parser('recovery-journal'); q.add_argument('--workspace',type=Path,required=True); q.add_argument('--limit',type=int,default=100); q.add_argument('--offset',type=int,default=0)
    s.add_parser('recover').add_argument('--workspace',type=Path,required=True)
    for name in ('init','doctor'):
        s.add_parser(name).add_argument('--workspace',type=Path,default=Path('workspace'))
    f=s.add_parser('collect-fixtures'); f.add_argument('--workspace',type=Path,required=True); f.add_argument('--year',type=int,required=True); f.add_argument('files',type=Path,nargs='+')
    for name in ('plan','job-report','job-retry','audit-partition','backfill-relations'):
        q=s.add_parser(name); q.add_argument('--workspace',type=Path,required=True)
        if name=='plan':
            q.add_argument('country'); q.add_argument('start'); q.add_argument('end'); q.add_argument('--days',type=int,default=7)
        elif name in ('audit-partition','backfill-relations'):
            q.add_argument('country'); q.add_argument('year',type=int)
        else: q.add_argument('job')
    k=s.add_parser('collect-kr'); k.add_argument('--workspace',type=Path,required=True); k.add_argument('--open-date',required=True)
    k.add_argument('--live',action='store_true'); k.add_argument('--limit',type=int); k.add_argument('--repeat',action='store_true')
    r=s.add_parser('reparse'); r.add_argument('--workspace',type=Path,required=True); r.add_argument('--country',required=True)
    l=s.add_parser('load'); l.add_argument('--workspace',type=Path,required=True); l.add_argument('--country',required=True)
    l.add_argument('--target',choices=('all','sqlite','duckdb'),default='all')
    w=s.add_parser('run-job'); w.add_argument('--workspace',type=Path,required=True); w.add_argument('job'); w.add_argument('files',type=Path,nargs='+')
    c = s.add_parser('config').add_subparsers(dest='action',required=True)
    c.add_parser('show'); c.add_parser('validate')
    a = p.parse_args(argv)
    try:
        if a.command == 'version':
            print(__version__); return 0
        if a.command=='schema-probe':
            from .schema_probe import inspect_schema
            result=inspect_schema(a.database); print(json.dumps(result)); return 0 if result['status']=='STRUCTURE_PRESENT' else 10
        cfg = load_config(a.config)
        if a.command=='rotate-journal-epochs':
            from .page_generation import rotate_epochs
            print(json.dumps({'rotated':rotate_epochs(a.workspace)})); return 0
        if a.command=="reconcile-references":
            from .reconciliation import reconcile
            result=reconcile(a.workspace,a.apply,cfg["min_free_bytes"])
            print(json.dumps(result)); return 10 if result["issues"] else 0
        if a.command=='reference-registry':
            from .reference_registry import registry
            result=registry(a.workspace,a.refresh,cfg['min_free_bytes'])
            print(json.dumps(result)); return 10 if result['issues'] or result['registry_status'] not in ('CURRENT','REFRESHED') else 0
        if a.command in ('quarantine-list','reclamation-plan','duplicate-assets','asset-references'):
            from .references import reference_report
            from .quarantine import inventory, reclamation_plan, duplicate_analysis
            result=inventory(a.workspace) if a.command=='quarantine-list' else reclamation_plan(a.workspace,a.days) if a.command=='reclamation-plan' else reference_report(a.workspace) if a.command=='asset-references' else duplicate_analysis(a.workspace)
            print(json.dumps(result)); return 10 if result.get('issues') else 0
        if a.command in ('quarantine-asset','restore-asset','recover-quarantine','storage-capacity'):
            from .quarantine import quarantine, restore, recover_quarantine, capacity
            if a.command=='quarantine-asset': result={'id':quarantine(a.workspace,a.relative,cfg['min_free_bytes'])}
            elif a.command=='restore-asset': restore(a.workspace,a.ident); result={'restored':a.ident}
            elif a.command=='recover-quarantine': result=recover_quarantine(a.workspace)
            else: result=capacity(a.workspace,cfg['min_free_bytes'])
            print(json.dumps(result)); return 10 if result.get('failed') or result.get('disk_ok') is False else 0
        if a.command in ('plan','job-report','job-retry'):
            from .operations import Operations
            from datetime import date
            op=Operations(a.workspace,cfg['min_free_bytes'])
            try:
                result=op.plan(a.country,date.fromisoformat(a.start),date.fromisoformat(a.end),a.days) if a.command=='plan' else op.report(a.job) if a.command=='job-report' else op.retry(a.job)
                print(json.dumps(result)); return 0
            finally: op.close()
        if a.command=='run-job':
            from .worker import run_job
            result=run_job(a.workspace,a.job,a.files,cfg['min_free_bytes']); print(json.dumps(result)); return 10 if result['states'].get('FAILED') else 0
        if a.command=='audit-partition':
            from .stabilize import audit_partition
            result=audit_partition(a.workspace,a.country,a.year,cfg['min_free_bytes']); print(json.dumps(result)); return 10 if result['issues'] else 0
        if a.command=='backfill-relations':
            from .journal import backfill_relations
            print(json.dumps({'inserted':backfill_relations(a.workspace,a.country,a.year,cfg['min_free_bytes'])})); return 0
        if a.command=='audit-assets':
            from .integrity import audit
            result=audit(a.workspace,a.repair,cfg['min_free_bytes']); print(json.dumps(result)); return 10 if result['issues'] else 0
        if a.command=='journal-page':
            from .pagination import journal_page
            print(json.dumps(journal_page(a.workspace,a.table,a.limit,a.cursor))); return 0
        if a.command=='recovery-journal':
            from .revision_recovery import report_journal
            print(json.dumps(report_journal(a.workspace,a.limit,a.offset))); return 0
        if a.command=='migrate-legacy':
            from .migration import migrate
            result=migrate(a.workspace,cfg['min_free_bytes'],a.dry_run); print(json.dumps(result)); return 10 if result['unresolved'] else 0
        if a.command=='recover':
            from .journal import recover
            result=recover(a.workspace,cfg['min_free_bytes']); print(json.dumps(result)); return 10 if result['failed'] else 0
        if a.command == 'reparse':
            if a.country != 'KR': return 2  # only KIPRIS documents are re-parsed for now
            from .reparse import reparse_kr
            result=reparse_kr(a.workspace,cfg['min_free_bytes']); print(json.dumps(result)); return 10 if result['failed'] or result['missing_raw'] else 0
        if a.command == 'load':
            from .duckdb_loader import load_sqlite, load_duckdb
            from .consistency import mirror_report
            result={}
            if a.target in ('all','sqlite'): result['sqlite']=load_sqlite(a.workspace,a.country,cfg['min_free_bytes'])
            if a.target in ('all','duckdb'): result['duckdb']=load_duckdb(a.workspace,a.country,cfg['min_free_bytes'])
            check=mirror_report(a.workspace)
            result['issues']=[i for i in check['issues'] if i['source'].split('/')[1:2]==[a.country]]
            result['partitions']=[p for p in check['partitions'] if p['partition'].split('/')[1:2]==[a.country]]
            print(json.dumps(result)); return 10 if result['issues'] else 0
        if a.command == 'collect-kr':
            # Live KIPRIS calls need --live; while production is disabled only bounded runs are allowed.
            if not a.live or a.limit is None: return int(ErrorCode.GATE)
            if not 1<=a.limit<=MAX_LIVE_LIMIT or not re.fullmatch(r'\d{8}',a.open_date): return int(ErrorCode.INPUT)
            key=Credentials.from_env().kipris
            if not key: return int(ErrorCode.AUTH)
            from .api import Client, HttpTransport
            from .kr_pipeline import HOST, KIPRIS_BASE, KiprisLive, collect_kr
            client=Client(HttpTransport({'KIPRIS':KIPRIS_BASE},http_exceptions={HOST}),a.workspace,cfg['min_free_bytes'],live=True)
            progress=lambda b: print(json.dumps(b),file=sys.stderr,flush=True)
            result=collect_kr(a.workspace,KiprisLive(client,key),a.open_date,cfg['min_free_bytes'],limit=a.limit,repeat=a.repeat,on_batch=progress)
            print(json.dumps(result,ensure_ascii=False)); return 10 if result['failed'] else 0
        if a.command == 'collect-fixtures':
            from .pipeline import collect
            if not 1000<=a.year<=9999: return 2
            result=collect(a.workspace,a.files,a.year,cfg['min_free_bytes']); print(json.dumps(result)); return 10 if result['failed'] else 0
        if a.command == 'init':
            init_workspace(a.workspace); print(a.workspace)
        elif a.command == 'doctor':
            root = a.workspace.resolve()
            while not root.exists(): root = root.parent
            free = shutil.disk_usage(root).free
            db = sqlite3.connect(':memory:')
            try: db.execute('SELECT 1').fetchone()
            finally: db.close()
            credentials = Credentials.from_env()
            result = dict(python=sys.version.split()[0], sqlite=sqlite3.sqlite_version, free_bytes=free, disk_level=disk_level(free).value, disk_ok=free>=cfg['min_free_bytes'], kipris_key_present=bool(credentials.kipris), uspto_key_present=bool(credentials.uspto), production_enabled=False, api_tested=False)
            print(json.dumps(result,indent=2)); return 0 if result['disk_ok'] else 1
        elif a.action == 'show': print(json.dumps(cfg,indent=2))
        else: print('Configuration valid; production disabled')
        return 0
    except (CoreError, ValueError, ImportError, OSError, UnicodeError, yaml.YAMLError, jsonschema.ValidationError, sqlite3.Error) as exc:
        name=f'CoreError({exc.code.name})' if isinstance(exc,CoreError) else type(exc).__name__
        print('Operation failed: '+name,file=sys.stderr); return 2
