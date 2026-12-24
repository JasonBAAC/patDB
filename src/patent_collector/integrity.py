"""Non-destructive asset inventory and verified recovery snapshots."""
from .locking import writer
import json, sqlite3, re, os, tempfile
from pathlib import Path
from .core import safe_path, sha256_file, sha256_bytes, atomic_create, require_space

def snapshot(root, digest, data, minimum):
    if sha256_bytes(data)!=digest: raise ValueError('Snapshot digest mismatch')
    p=safe_path(Path(root),'recovery/assets/'+digest)
    try: atomic_create(p,data,minimum)
    except FileExistsError:
        if sha256_file(p)!=digest: raise ValueError('Corrupt snapshot')
    return p

@writer
def audit(root, repair=False, minimum=10_000_000_000):
    root=Path(root); refs=set(); issues=[]; repaired=[]
    for path in sorted(root.glob('db/sqlite/*/*.sqlite')):
        with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
            if not db.execute("SELECT 1 FROM sqlite_master WHERE name='document_asset'").fetchone(): continue
            for key,rev,ordinal,payload in db.execute('SELECT * FROM document_asset'):
                row=json.loads(payload); digest=row.get('sha256')
                if row.get('status')!='PRESENT':
                    issues.append({'type':'unavailable_reference','key':key,'revision':rev,'ordinal':ordinal}); continue
                if not isinstance(digest,str) or not re.fullmatch('[0-9a-f]{64}',digest) or row.get('relative_path')!='assets/sha256/'+digest:
                    issues.append({'type':'invalid_reference','key':key,'revision':rev}); continue
                refs.add(digest)
    for digest in sorted(refs):
        p=safe_path(root,'assets/sha256/'+digest)
        if p.is_file() and sha256_file(p)==digest: continue
        issue={'type':'corrupt' if p.exists() else 'missing','digest':digest}
        backup=safe_path(root,'recovery/assets/'+digest)
        if repair and backup.is_file() and sha256_file(backup)==digest:
            data=backup.read_bytes()
            if sha256_bytes(data)!=digest: raise ValueError('Snapshot changed')
            require_space(root,minimum,len(data)); p.parent.mkdir(parents=True,exist_ok=True)
            fd,name=tempfile.mkstemp(dir=p.parent)
            try:
                with os.fdopen(fd,'wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
                os.replace(name,p)
            finally: Path(name).unlink(missing_ok=True)
            repaired.append(issue)
        else: issues.append(issue)
    # Pending manifests and intents are live references too.
    collection=root/'collection.sqlite'
    if collection.is_file():
        from contextlib import closing
        with closing(sqlite3.connect(collection.resolve().as_uri()+'?mode=ro',uri=True)) as db:
            for table in ('recovery_asset_manifest','recovery_asset_intent'):
                if db.execute('SELECT 1 FROM sqlite_master WHERE name=?',(table,)).fetchone():
                    for (payload,) in db.execute('SELECT payload FROM '+table):
                        refs.update(r['sha256'] for r in json.loads(payload) if r.get('status')=='PRESENT')
    temporary=[]; total=0
    for folder in ('assets/sha256','recovery/assets','recovery/raw'):
        for p in (root/folder).glob('*'):
            if not p.is_file() or p.is_symlink(): continue
            total+=p.stat().st_size
            pattern=r'[0-9a-f]{64}\.xml' if folder=='recovery/raw' else r'[0-9a-f]{64}'
            if not re.fullmatch(pattern,p.name): temporary.append(str(p.relative_to(root)))
    orphans=sorted(p.name for p in root.glob('assets/sha256/*') if p.is_file() and p.name not in refs)
    return {'issues':issues,'repaired':repaired,'unreferenced_candidates':orphans,'temporary_candidates':sorted(temporary),'asset_and_recovery_bytes':total,'production_enabled':False}
