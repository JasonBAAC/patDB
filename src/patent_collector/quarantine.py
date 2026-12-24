"""Explicit, reversible quarantine under the cooperative workspace lock."""
import os, re, sqlite3, shutil, uuid, time
from contextlib import closing
from pathlib import Path
from .locking import writer
from .integrity import audit
from .core import sha256_file, require_space


def checked(root, relative):
    p=Path(relative)
    if p.is_absolute() or '..' in p.parts or len(p.parts)!=3 or '/'.join(p.parts[:2]) not in ('assets/sha256','recovery/assets','recovery/raw','quarantine/files'):
        raise ValueError('Invalid quarantine path')
    for i in range(1,len(p.parts)+1):
        if (root.joinpath(*p.parts[:i])).is_symlink(): raise ValueError('Symlink prohibited')
    return root/p


def connect(root):
    p=root/'quarantine.sqlite'
    if p.is_symlink(): raise ValueError('Symlink prohibited')
    db=sqlite3.connect(p)
    db.execute('CREATE TABLE IF NOT EXISTS quarantine (id TEXT PRIMARY KEY, source TEXT, digest TEXT, size INTEGER, state TEXT)')
    if not any(r[1]=='created_at' for r in db.execute('PRAGMA table_info(quarantine)')):
        db.execute('ALTER TABLE quarantine ADD COLUMN created_at INTEGER')
    db.commit(); return db


def move(source,dest,digest):
    # Hard link avoids overwriting and preserves bytes across a process crash.
    if source.exists() and (not source.is_file() or sha256_file(source)!=digest): raise ValueError('Source mismatch')
    if not dest.exists():
        dest.parent.mkdir(parents=True,exist_ok=True)
        os.link(source,dest)
    if not dest.is_file() or sha256_file(dest)!=digest: raise ValueError('Destination mismatch')
    if source.exists():
        if not os.path.samefile(source,dest): raise ValueError('Destination collision')
        source.unlink()


def candidate(root,relative):
    report=audit(root)
    if report['issues']: raise ValueError('Resolve inventory issues first')
    # DuckDB-only or unknown partitions are not authoritative in this release.
    if any(root.glob('db/**/*.duckdb')): raise ValueError('DuckDB workspace unsupported')
    return relative in report['temporary_candidates'] or (relative.startswith('assets/sha256/') and relative.split('/')[-1] in report['unreferenced_candidates'])


@writer
def quarantine(root,relative,minimum=10_000_000_000):
    source=checked(root,relative)
    if relative.startswith('quarantine/') or not source.is_file() or not candidate(root,relative): raise ValueError('Not an eligible candidate')
    require_space(root,minimum)
    ident=uuid.uuid4().hex; digest=sha256_file(source)
    dest=checked(root,'quarantine/files/'+ident)
    with closing(connect(root)) as db:
        db.execute('INSERT INTO quarantine (id,source,digest,size,state,created_at) VALUES (?,?,?,?,?,?)',(ident,relative,digest,source.stat().st_size,'MOVING',int(time.time()))); db.commit()
        move(source,dest,digest)
        db.execute("UPDATE quarantine SET state='QUARANTINED' WHERE id=?",(ident,)); db.commit()
    return ident


@writer
def restore(root,ident):
    with closing(connect(root)) as db:
        row=db.execute('SELECT source,digest,state FROM quarantine WHERE id=?',(ident,)).fetchone()
        if not row or row[2]!='QUARANTINED': raise ValueError('Not quarantined')
        source=checked(root,row[0]); dest=checked(root,'quarantine/files/'+ident)
        if source.exists(): raise ValueError('Restore collision')
        db.execute("UPDATE quarantine SET state='RESTORING' WHERE id=?",(ident,)); db.commit()
        move(dest,source,row[1]); db.execute("UPDATE quarantine SET state='RESTORED' WHERE id=?",(ident,)); db.commit()


@writer
def recover_quarantine(root):
    failures=[]; recovered=[]
    with closing(connect(root)) as db:
        for ident,relative,digest,state in db.execute("SELECT id,source,digest,state FROM quarantine WHERE state IN ('MOVING','RESTORING')").fetchall():
            try:
                source=checked(root,relative); dest=checked(root,'quarantine/files/'+ident)
                # Roll back interrupted quarantine rather than risk newly referenced data.
                move(dest,source,digest)
                db.execute("UPDATE quarantine SET state='RESTORED' WHERE id=?",(ident,)); db.commit(); recovered.append(ident)
            except (OSError,ValueError): failures.append(ident)
    return {'recovered':recovered,'failed':failures}


@writer
def capacity(root,minimum=10_000_000_000):
    usage=shutil.disk_usage(root); groups={}; seen=set(); unique=0
    for folder in ('assets/sha256','recovery/assets','recovery/raw','quarantine/files'):
        total=0
        for p in (root/folder).glob('*'):
            if p.is_symlink() or not p.is_file(): continue
            st=p.stat(); total+=st.st_size; key=(st.st_dev,st.st_ino)
            if key not in seen: unique+=st.st_size; seen.add(key)
        groups[folder]=total
    return {'free_bytes':usage.free,'minimum_free_bytes':minimum,'disk_ok':usage.free>=minimum,'logical_bytes':groups,'unique_inode_bytes':unique,'production_enabled':False}

@writer
def inventory(root):
    rows=[]; issues=[]
    with closing(connect(root)) as db:
        for ident,source,digest,size,state,created in db.execute('SELECT id,source,digest,size,state,created_at FROM quarantine ORDER BY id'):
            row=dict(id=ident,source=source,digest=digest,size=size,state=state,created_at=created)
            rows.append(row)
            try:
                if not re.fullmatch('[0-9a-f]{32}',ident): raise ValueError('Invalid ID')
                original=checked(root,source); p=checked(root,'quarantine/files/'+ident)
                if state=='QUARANTINED':
                    if not p.is_file() or p.stat().st_size!=size or sha256_file(p)!=digest: raise ValueError('Integrity mismatch')
                    if original.exists(): raise ValueError('Source collision')
                elif state=='RESTORED':
                    if p.exists(): raise ValueError('Unexpected quarantine file')
                elif state in ('MOVING','RESTORING'): raise ValueError('Recovery required')
                else: raise ValueError('Unknown state')
            except (OSError,ValueError) as e: issues.append({'id':ident,'error':str(e)})
    return {'rows':rows,'issues':issues,'production_enabled':False}

@writer
def reclamation_plan(root,days=30):
    if days<1: raise ValueError('Retention must be positive')
    report=inventory(root); candidates=[]
    from .references import reference_report
    census=reference_report(root)
    report['issues'].extend(census['issues'])
    # Advisory only: no deletion until reference completeness is proven.
    if not report['issues'] and not audit(root)['issues'] and not any(root.glob('db/**/*.duckdb')):
        for row in report['rows']:
            if row['digest'] not in census['references'] and row['state']=='QUARANTINED' and row['created_at'] is not None and row['created_at']<=time.time()-days*86400:
                p=checked(root,'quarantine/files/'+row['id'])
                candidates.append(dict(row,estimated_reclaimable_bytes=row['size'] if p.stat().st_nlink==1 else 0))
    return {'candidates':candidates,'estimated_bytes':sum(r['estimated_reclaimable_bytes'] for r in candidates),'issues':report['issues'],'retention_days':days,'deletion_enabled':False,'production_enabled':False}

@writer
def duplicate_analysis(root):
    groups={}
    for folder in ('assets/sha256','recovery/assets','recovery/raw','quarantine/files'):
        if (root/folder).is_symlink() or (root/folder).parent.is_symlink(): raise ValueError('Symlink prohibited')
        for p in (root/folder).glob('*'):
            if p.is_symlink() or not p.is_file(): continue
            st=p.stat(); digest=sha256_file(p)
            groups.setdefault(digest,[]).append((str(p.relative_to(root)),st.st_size,st.st_dev,st.st_ino))
    return {'groups':[{'sha256':d,'paths':[r[0] for r in rows],'duplicate_logical_bytes':rows[0][1]*(len({(r[2],r[3]) for r in rows})-1)} for d,rows in sorted(groups.items()) if len(rows)>1],'production_enabled':False}
