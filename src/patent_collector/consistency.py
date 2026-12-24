"""Read-only mirror verification; SQLite remains authoritative."""
import sqlite3
from contextlib import closing
from .locking import writer

QUERY = 'SELECT document_key,revision,raw_sha256,payload,is_current FROM document_revision ORDER BY document_key,revision'

@writer
def mirror_report(root):
    issues=[]; partitions=[]
    for directory in (root/'db', root/'db/sqlite', root/'db/duckdb'):
        if directory.is_symlink():
            return {'issues':[{'source':str(directory),'error':'Unsafe directory'}],'partitions':[]}
    sources={p.relative_to(root/'db/sqlite').with_suffix(''):p for p in root.glob('db/sqlite/*/*.sqlite')}
    mirrors={p.relative_to(root/'db/duckdb').with_suffix(''):p for p in root.glob('db/duckdb/*/*.duckdb')}
    for key in sorted(sources.keys() | mirrors.keys()):
        a,b=sources.get(key),mirrors.get(key)
        status='CURRENT'
        try:
            for p in (a,b):
                if p and any(q.is_symlink() for q in (p,*p.parents) if q!=root and q.is_relative_to(root)): raise ValueError('Unsafe partition')
            if a is None: raise ValueError('Orphan mirror')
            if b is None: status='MISSING'
            else:
                import duckdb
                with closing(sqlite3.connect(a.as_uri()+'?mode=ro',uri=True)) as src, closing(duckdb.connect(str(b),read_only=True)) as dst:
                    from .mirror_assets import rows as asset_rows, missing_assets
                    if missing_assets(asset_rows(src),asset_rows(dst,True)): raise ValueError("Mirror asset coverage mismatch")
                    rows=src.execute(QUERY).fetchall()
                    if rows!=dst.execute(QUERY).fetchall(): raise ValueError('Revision mismatch')
                    if [(r[0],r[1]) for r in rows]!=dst.execute('SELECT document_key,revision FROM applied_events ORDER BY document_key,revision').fetchall(): raise ValueError('Applied event mismatch')
        except Exception as exc:
            status='ERROR'; issues.append({'source':str(key),'error':str(exc)})
        partitions.append({'partition':str(key),'status':status})
    return {'issues':issues,'partitions':partitions}
