"""Read-only reference census. Absence of evidence is not deletion authority."""
import json, re, sqlite3
from contextlib import closing
from .locking import writer

@writer
def reference_report(root):
    refs={}; issues=[]; sources=[]
    def add(d, source):
        if not isinstance(d,str) or not re.fullmatch(r'[0-9a-f]{64}',d):
            raise ValueError('Invalid digest')
        refs.setdefault(d,set()).add(source)
    def asset(row, source):
        if not isinstance(row,dict) or row.get('status')!='PRESENT':
            raise ValueError('Unresolved asset reference')
        d=row.get('sha256')
        if row.get('relative_path')!='assets/sha256/'+str(d):
            raise ValueError('Invalid asset path')
        add(d,source)
    def verified_empty(d,k):
        try:
            from .reconciliation import expected
            with closing(sqlite3.connect((root/'collection.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
                rows=db.execute('SELECT payload FROM recovery_asset_manifest WHERE digest=?',(d,)).fetchall()
            return bool(rows) and all(json.loads(p)==[] for p, in rows) and expected(root,d,k)==[]
        except Exception: return False
    def scan(db, path, collection=False):
        tables={r[0] for r in db.execute('SELECT table_name FROM information_schema.tables').fetchall()} if path.endswith('.duckdb') else {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if collection:
            for t in ('recovery_asset_manifest','recovery_asset_intent'):
                if t in tables:
                    for y,d,p in db.execute('SELECT year,digest,payload FROM '+t).fetchall():
                        add(d,f'{path}:{t}:{y}:raw')
                        for row in json.loads(p): asset(row,f'{path}:{t}:{y}:{d}')
            return
        if 'document_revision' not in tables: raise ValueError('Unknown partition schema')
        revisions=db.execute('SELECT document_key,revision,raw_sha256 FROM document_revision').fetchall()
        covered=set(); revision_keys={(k,r) for k,r,_ in revisions}
        if 'document_asset' in tables:
            for k,r,o,p in db.execute('SELECT document_key,revision,ordinal,payload FROM document_asset').fetchall():
                if (k,r) not in revision_keys: issues.append({'source':path,'error':'Orphan asset row','key':k,'revision':r})
                asset(json.loads(p),f'{path}:{k}:{r}:{o}'); covered.add((k,r))
        for k,r,d in revisions:
            add(d,f'{path}:{k}:{r}:raw')
            if (k,r) not in covered and not verified_empty(d,k): issues.append({'source':path,'error':'Revision without asset coverage','key':k,'revision':r})
    if (root/'db').is_symlink():
        issues.append({'source':'db','error':'Symlink prohibited'})
        return {'references':{},'sources':[],'issues':issues,'authoritative':False,'deletion_enabled':False,'production_enabled':False}
    paths=list((root/'db').rglob('*')) if (root/'db').exists() else []
    if (root/'collection.sqlite').exists() or (root/'collection.sqlite').is_symlink(): paths.append(root/'collection.sqlite')
    for p in sorted(paths):
        rel=p.relative_to(root).as_posix()
        try:
            if p.is_symlink(): raise ValueError('Symlink prohibited')
            if p.is_dir(): continue
            if rel!='collection.sqlite' and not re.fullmatch(r'db/(sqlite|duckdb)/[A-Z]{2}/[0-9]{4}\.\1',rel):
                raise ValueError('Unknown partition entry')
            if p.suffix=='.duckdb':
                import duckdb
                with closing(duckdb.connect(str(p),read_only=True)) as db: scan(db,rel)
            else:
                with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)) as db: scan(db,rel,rel=='collection.sqlite')
            sources.append(rel)
        except Exception as e: issues.append({'source':rel,'error':str(e)})
    return {'references':{d:sorted(s) for d,s in sorted(refs.items())},'sources':sources,'issues':issues,'authoritative':False,'deletion_enabled':False,'production_enabled':False}
