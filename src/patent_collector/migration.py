"""Conservative legacy manifest migration from committed revision evidence."""
import json, re, sqlite3
from .locking import writer
from .journal import connect
from .core import safe_path, sha256_file, require_space, CoreError
from .integrity import snapshot

def _migrate(root, minimum=10_000_000_000, dry_run=False):
    from .schema_probe import inspect_schema
    probe=inspect_schema(safe_path(root,'collection.sqlite'))
    if probe['status']!='STRUCTURE_PRESENT':
        return dict(migrated=0,unchanged=0,unresolved=1,planned=0,issues=[{'error':'Schema preflight failed'}],schema=probe,dry_run=dry_run,production_enabled=False)
    if not dry_run: require_space(root, minimum)
    if dry_run:
        db=sqlite3.connect(safe_path(root,"collection.sqlite").as_uri()+"?mode=ro",uri=True)
    else: db=connect(root)
    report=dict(migrated=0, unchanged=0, unresolved=0, production_enabled=False, planned=0, issues=[], dry_run=dry_run)
    report.update(schema=probe, estimated_snapshot_bytes=0, estimated_manifest_bytes=0)
    counted=set()
    try:
        for year,digest,source,state in db.execute('SELECT year,digest,source,state FROM recovery_journal ORDER BY year,digest'):
            try:
                if not re.fullmatch('[0-9a-f]{64}',digest): raise ValueError('Invalid digest')
                if db.execute('SELECT 1 FROM recovery_asset_manifest WHERE year=? AND digest=?',(year,digest)).fetchone():
                    report['unchanged']+=1; continue
                if state!='COMPLETED': raise ValueError('Journal not completed')
                if db.execute('SELECT 1 FROM recovery_asset_intent WHERE year=? AND digest=?',(year,digest)).fetchone(): raise ValueError('Pending intent')
                if db.execute('SELECT status FROM task WHERE year=? AND digest=?',(year,digest)).fetchone()!=('SUCCEEDED',): raise ValueError('Task not succeeded')
                raw=safe_path(root,f'recovery/raw/{digest}.xml')
                if sha256_file(raw)!=digest: raise ValueError('Invalid raw')
                from .providers import UsptoFixture
                record=UsptoFixture().parse(raw.read_bytes())
                ident=record['identifier']; key=json.dumps([ident[k] for k in ('country','number','kind_code')])
                path=safe_path(root,f"db/sqlite/{ident['country']}/{year}.sqlite")
                from contextlib import closing
                with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as part:
                    revisions=part.execute('SELECT revision FROM document_revision WHERE document_key=? AND raw_sha256=?',(key,digest)).fetchall()
                    if len(revisions)!=1: raise ValueError('Ambiguous revision')
                    rows=part.execute('SELECT ordinal,payload FROM document_asset WHERE document_key=? AND revision=? ORDER BY ordinal',(key,revisions[0][0])).fetchall()
                expected=[(a['tag'],k,a['attributes'][k]) for a in record.get('assets',[]) for k in ('file','cdx-file','mol-file') if a['attributes'].get(k)]
                payload=[json.loads(p) for _,p in rows]
                if [i for i,_ in rows]!=list(range(len(expected))) or [(r['tag'],r['attribute'],r['source_name']) for r in payload]!=expected: raise ValueError('Incomplete evidence')
                pending={}
                for r in payload:
                    if r['status']=='MISSING': continue
                    h=r['sha256']
                    if r['status']!='PRESENT' or not re.fullmatch('[0-9a-f]{64}',h) or r['relative_path']!='assets/sha256/'+h: raise ValueError('Invalid reference')
                    backup=safe_path(root,'recovery/assets/'+h)
                    asset=safe_path(root,r['relative_path'])
                    if sha256_file(asset)!=h or asset.stat().st_size!=r.get('size'): raise ValueError('Corrupt asset')
                    if backup.exists():
                        if sha256_file(backup)!=h: raise ValueError('Corrupt snapshot')
                    else:
                        asset=safe_path(root,r['relative_path'])
                        if sha256_file(asset)!=h: raise ValueError('Corrupt asset')
                        pending[h]=asset
                report['estimated_snapshot_bytes']+=sum(p.stat().st_size for h,p in pending.items() if h not in counted)
                counted.update(pending)
                report['estimated_manifest_bytes']+=len(json.dumps(payload,sort_keys=True).encode('utf-8'))
                report['planned']+=1
                if dry_run: continue
                require_space(root,minimum,sum(p.stat().st_size for p in pending.values()))
                for h,p in pending.items(): snapshot(root,h,p.read_bytes(),minimum)
                with db: db.execute('INSERT INTO recovery_asset_manifest VALUES (?,?,?)',(year,digest,json.dumps(payload,sort_keys=True)))
                report['migrated']+=1
            except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, CoreError) as exc:
                report['unresolved']+=1
                report['issues'].append(dict(year=year,digest=digest,error=str(exc)))
        page=db.execute('PRAGMA page_size').fetchone()[0]
        db_bytes=(db.execute('PRAGMA page_count').fetchone()[0])*page
        # Conservative planning allowance, not a guaranteed upper bound.
        growth=2*report['estimated_manifest_bytes']+page*8*report['planned']
        report.update(estimated_db_growth_bytes=growth,
                      estimated_journal_bytes=db_bytes+growth,
                      estimated_temp_bytes=page*8*report['planned'])
        report['estimated_total_bytes']=sum(report[k] for k in ('estimated_snapshot_bytes','estimated_db_growth_bytes','estimated_journal_bytes','estimated_temp_bytes'))
        return report
    finally: db.close()


def migrate(root, minimum=10_000_000_000, dry_run=False):
    from pathlib import Path
    root=Path(root).resolve()
    if dry_run: return _migrate(root,minimum,True)
    @writer
    def guarded(root, minimum):
        plan=_migrate(root,minimum,True)
        if plan['schema']['status']!='STRUCTURE_PRESENT': return plan | {'dry_run':False}
        require_space(root,minimum,plan['estimated_total_bytes'])
        return _migrate(root,minimum,False)
    return guarded(root,minimum)
