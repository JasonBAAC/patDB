"""Advisory, revision-scoped reconciliation against verified XML and manifests."""
import json, re, sqlite3
from contextlib import closing
from .locking import writer
from .core import sha256_file, sha256_bytes, require_space
from .parser import parse_uspto
from .reference_registry import registry
from .consistency import mirror_report
from .registry_recovery import pending, logical_fingerprint


def checked(root, relative, digest):
    p=root/relative
    if any(q.is_symlink() for q in (p,*p.parents) if q!=root and q.is_relative_to(root)) or not p.is_file():
        raise ValueError('Missing or unsafe evidence: '+relative)
    if sha256_file(p)!=digest: raise ValueError('Evidence hash mismatch: '+relative)
    return p


def identity(row):
    return tuple(row[k] for k in ('tag','attribute','source_name'))


def expected(root,digest,key):
    if not re.fullmatch('[0-9a-f]{64}',digest): raise ValueError('Invalid raw digest')
    raw=checked(root,'recovery/raw/'+digest+'.xml',digest).read_bytes()
    if sha256_bytes(raw)!=digest: raise ValueError('Raw changed')
    record=parse_uspto(raw,allow_external_dtd=True)
    if json.loads(key)!=[record['identifier'][k] for k in ('country','number','kind_code')]: raise ValueError('Document identity mismatch')
    return [(a['tag'],k,a['attributes'][k]) for a in record['assets'] for k in ('file','cdx-file','mol-file') if a['attributes'].get(k)]


def verify_rows(root, rows, wanted):
    if [identity(r) for r in rows]!=wanted: raise ValueError('Asset identity or ordinal mismatch')
    for r in rows:
        d=r.get('sha256')
        if r.get('status')!='PRESENT' or not isinstance(d,str) or not re.fullmatch('[0-9a-f]{64}',d) or r.get('relative_path')!='assets/sha256/'+d: raise ValueError('Unresolved asset')
        for rel in ('assets/sha256/'+d,'recovery/assets/'+d):
            if checked(root,rel,d).stat().st_size!=r.get('size'): raise ValueError('Asset size mismatch')


@writer
def reconcile(root, apply=False, minimum=10_000_000_000):
    issues=[]; plans=[]; applied=0; manifests={}; intents=set(); journal={}; tasks={}; seen=set()
    def issue(source,exc): issues.append({'source':source,'error':str(exc)})
    collection=root/'collection.sqlite'
    if collection.exists() or collection.is_symlink():
        try:
            if collection.is_symlink(): raise ValueError('Unsafe collection')
            with closing(sqlite3.connect(collection.as_uri()+'?mode=ro',uri=True)) as db:
                tables={r[0] for r in db.execute('SELECT name FROM sqlite_master')}
                if 'task' in tables: tasks.update(((y,d),state) for y,d,state in db.execute('SELECT year,digest,status FROM task'))
                if 'recovery_journal' in tables: journal.update(((y,d),state) for y,d,state in db.execute('SELECT year,digest,state FROM recovery_journal'))
                for table in ('recovery_asset_manifest','recovery_asset_intent'):
                    if table not in tables: continue
                    for y,d,p in db.execute('SELECT year,digest,payload FROM '+table):
                        if table.endswith('intent'): intents.add((y,d))
                        else: manifests[y,d]=json.loads(p)
        except Exception as e: issue('collection',e)
    for y,d in sorted(intents): issue(f'{y}:{d}','Pending intent; backfill blocked')
    for directory in (root/'db',root/'db/sqlite'):
        if directory.is_symlink(): issue(str(directory.relative_to(root)), 'Unsafe directory')
    for path in sorted(root.glob('db/sqlite/*/*.sqlite')):
        rel=path.relative_to(root).as_posix()
        try:
            if any(p.is_symlink() for p in (path,*path.parents) if p!=root and p.is_relative_to(root)): raise ValueError('Unsafe partition')
            with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
                has=db.execute("SELECT 1 FROM sqlite_master WHERE name='document_asset'").fetchone()
                if has and db.execute('SELECT 1 FROM document_asset a LEFT JOIN document_revision r ON a.document_key=r.document_key AND a.revision=r.revision WHERE r.document_key IS NULL').fetchone(): issue(rel,'Orphan asset row')
                for key,rev,d in db.execute('SELECT document_key,revision,raw_sha256 FROM document_revision ORDER BY document_key,revision'):
                    source=f'{rel}:{key}:{rev}'
                    try:
                        wanted=expected(root,d,key)
                        actual=db.execute('SELECT ordinal,payload FROM document_asset WHERE document_key=? AND revision=? ORDER BY ordinal',(key,rev)).fetchall() if has else []
                        token=(int(path.stem),d); seen.add(token)
                        manifest=manifests.get(token)
                        if manifest is None: raise ValueError('Missing verified manifest')
                        if tasks.get(token)!='SUCCEEDED': raise ValueError('Task not succeeded')
                        if journal.get(token)!='COMPLETED': raise ValueError('Journal not completed')
                        verify_rows(root,manifest,wanted)
                        for ordinal,payload in actual:
                            if ordinal<0 or ordinal>=len(wanted): raise ValueError('Ordinal coverage mismatch')
                            if json.loads(payload)!=manifest[ordinal]: raise ValueError('Manifest revision mismatch')
                        missing=[(i,r) for i,r in enumerate(manifest) if i not in {o for o,_ in actual}]
                        if missing: plans.append((path,key,rev,d,actual,manifest,missing))
                    except Exception as e: issue(source,e)
        except Exception as e: issue(rel,e)
    for token in sorted(set(manifests)-seen): issue(str(token),'Orphan manifest')
    for token,state in journal.items():
        if state!='COMPLETED': issue(str(token),'Pending journal')
        elif token not in seen: issue(str(token),'Completed journal without revision')
    mirror=mirror_report(root)
    issues.extend(mirror['issues'])
    try: before=registry(root)
    except Exception as e:
        issue('registry',e); before={'registry_status':'ERROR','fingerprint':None,'issues':[]}
    recovery_pending=pending(root)
    logical_before=logical_fingerprint(root) if not issues else None
    if apply and not issues:
        pending(root,True,minimum)
        for path,key,rev,d,actual,rows,missing in plans:
            try:
                require_space(root,minimum,len(json.dumps(rows).encode()))
                with closing(sqlite3.connect(path)) as db, db:
                    db.execute('PRAGMA foreign_keys=ON')
                    db.execute('BEGIN IMMEDIATE')
                    db.execute('CREATE TABLE IF NOT EXISTS document_asset(document_key TEXT, revision INTEGER, ordinal INTEGER, payload TEXT NOT NULL, PRIMARY KEY(document_key,revision,ordinal), FOREIGN KEY(document_key,revision) REFERENCES document_revision(document_key,revision))')
                    if db.execute('SELECT raw_sha256 FROM document_revision WHERE document_key=? AND revision=?',(key,rev)).fetchone()!=(d,): raise ValueError('Revision changed')
                    query='SELECT ordinal,payload FROM document_asset WHERE document_key=? AND revision=? ORDER BY ordinal'
                    if db.execute(query,(key,rev)).fetchall()!=actual: raise ValueError('Asset rows changed')
                    verify_rows(root,rows,expected(root,d,key))
                    with closing(sqlite3.connect(collection.as_uri()+'?mode=ro',uri=True)) as evidence:
                        token=(int(path.stem),d)
                        current=evidence.execute('SELECT payload FROM recovery_asset_manifest WHERE year=? AND digest=?',token).fetchone()
                        if not current or json.loads(current[0])!=rows: raise ValueError('Manifest changed')
                        if evidence.execute('SELECT 1 FROM recovery_asset_intent WHERE year=? AND digest=?',token).fetchone(): raise ValueError('Pending intent')
                        if evidence.execute('SELECT status FROM task WHERE year=? AND digest=?',token).fetchone()!=('SUCCEEDED',): raise ValueError('Task changed')
                        if evidence.execute('SELECT state FROM recovery_journal WHERE year=? AND digest=?',token).fetchone()!=('COMPLETED',): raise ValueError('Journal changed')
                    db.executemany('INSERT INTO document_asset VALUES (?,?,?,?)',[(key,rev,i,json.dumps(r,sort_keys=True)) for i,r in missing])
                    if [(i,json.loads(p)) for i,p in db.execute(query,(key,rev))]!=list(enumerate(rows)): raise ValueError('Post-write mismatch')
                applied+=1
            except Exception as e:
                issue(str(path.relative_to(root)),e); break
    after=before
    try:
        after=registry(root,refresh=apply and not issues,minimum=minimum)
        if apply and not issues and not after['issues']:
            pending(root,False,minimum)
    except Exception as e: issue('registry',e)
    return {'recovery_pending_before':recovery_pending,'recovery_pending_after':pending(root),'logical_before':logical_before,'logical_after':logical_fingerprint(root) if not issues else None,'registry_before':before['registry_status'],'registry_after':after['registry_status'],'fingerprint_before':before['fingerprint'],'fingerprint_after':after['fingerprint'],'registry_issues':after['issues'],'mirror':mirror,'issues':issues,'planned':[{'partition':p.relative_to(root).as_posix(),'key':k,'revision':r,'count':len(m)} for p,k,r,d,a,rows,m in plans],'applied':applied,'authoritative':False,'deletion_enabled':False,'production_enabled':False}
