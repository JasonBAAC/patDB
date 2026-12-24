"""Offline recovery journal. Run recovery only with collectors stopped."""
from .fencing import commit, checkpoint
from .locking import writer
import sqlite3
from pathlib import Path
from .core import safe_path, atomic_create, sha256_bytes, require_space


def connect(root):
    db=sqlite3.connect(safe_path(Path(root),'collection.sqlite'))
    db.execute('CREATE TABLE IF NOT EXISTS recovery_journal(year INTEGER,digest TEXT,source TEXT,state TEXT NOT NULL, PRIMARY KEY(year,digest))')
    db.execute("CREATE TABLE IF NOT EXISTS recovery_asset_manifest(year INTEGER,digest TEXT,payload TEXT NOT NULL, PRIMARY KEY(year,digest))")
    db.execute("CREATE TABLE IF NOT EXISTS recovery_asset_intent(year INTEGER,digest TEXT,payload TEXT NOT NULL, PRIMARY KEY(year,digest))")
    commit(db)
    return db


def stage(db,year,digest,state):
    db.execute('UPDATE recovery_journal SET state=? WHERE year=? AND digest=?',(state,year,digest))
    commit(db)


def prepare(root,db,year,digest,raw,source,minimum):
    target=safe_path(Path(root),f'recovery/raw/{digest}.xml')
    try: atomic_create(target,raw,minimum)
    except FileExistsError:
        if sha256_bytes(target.read_bytes())!=digest: raise ValueError('Corrupt journal raw')
    db.execute('INSERT OR IGNORE INTO recovery_journal VALUES (?,?,?,?)',(year,digest,str(Path(source).resolve().parent),'PREPARED'))
    commit(db)


@writer
def recover(root,minimum=10_000_000_000):
    from .pipeline import collect
    root=Path(root); require_space(root,minimum)
    db=connect(root)
    try: pending=db.execute("SELECT year,digest,source FROM recovery_journal WHERE state!='COMPLETED' ORDER BY rowid").fetchall()
    finally: db.close()
    result={'pending':len(pending),'recovered':0,'failed':0,'production_enabled':False}
    for year,digest,source in pending:
        try:
            path=safe_path(root,f'recovery/raw/{digest}.xml')
            if sha256_bytes(path.read_bytes())!=digest: raise ValueError('Corrupt journal raw')
            report=collect(root,[path],year,minimum,asset_directory=Path(source), replay=True)
            result['failed']+=report['failed']; result['recovered']+=report['succeeded']+report['skipped']
        except (OSError,ValueError,sqlite3.Error): result['failed']+=1
    return result


@writer
def backfill_relations(root,country,year,minimum=10_000_000_000):
    import json
    from .storage import Store
    store=Store(root,country,year,minimum=minimum)
    try:
        with store.db:
            store.db.execute('CREATE TABLE IF NOT EXISTS application_relation(document_key TEXT, revision INTEGER, application_country TEXT, application_number TEXT NOT NULL, PRIMARY KEY(document_key,revision), FOREIGN KEY(document_key,revision) REFERENCES document_revision(document_key,revision))')
            count=0
            for key,rev,payload in store.db.execute('SELECT document_key,revision,payload FROM document_revision'):
                ref=json.loads(payload).get('application_reference') or {}
                if ref.get('doc-number'):
                    count+=store.db.execute('INSERT OR IGNORE INTO application_relation VALUES (?,?,?,?)',(key,rev,ref.get('country'),ref['doc-number'])).rowcount
        return count
    finally: store.close()


def asset_rows(root,db,year,digest,store,record,directory,minimum,replay):
    import json
    from .recovery import prepare_assets
    from .core import sha256_file
    prior=db.execute('SELECT payload FROM recovery_asset_manifest WHERE year=? AND digest=?',(year,digest)).fetchone()
    if replay and prior:
        rows=json.loads(prior[0])
        for row in rows:
            if row['status']!='PRESENT': continue
            h=row['sha256']; backup=safe_path(root,'recovery/assets/'+h)
            data=backup.read_bytes()
            if sha256_bytes(data)!=h: raise ValueError('Corrupt snapshot')
            target=safe_path(root,'assets/sha256/'+h)
            try: atomic_create(target,data,minimum)
            except FileExistsError:
                if sha256_file(target)!=h: raise ValueError('Corrupt asset; repair required')
        return rows
    intent=db.execute('SELECT payload FROM recovery_asset_intent WHERE year=? AND digest=?',(year,digest)).fetchone()
    if intent:
        rows=json.loads(intent[0])
    elif replay:
        raise ValueError('Legacy manifest unavailable; migrate or explicitly recollect')
    else:
        from .providers import asset_manifest
        rows=asset_manifest(record,directory)
        for row in rows:
            row['relative_path']='assets/sha256/'+row['sha256'] if row['status']=='PRESENT' else None
        if prior:
            old=json.loads(prior[0])
            if len(old)!=len(rows): raise ValueError('Manifest shape changed')
            for i,row in enumerate(rows):
                if old[i]['status']=='PRESENT':
                    if row['source_name']!=old[i]['source_name'] or (row['status']=='PRESENT' and row['sha256']!=old[i]['sha256']): raise ValueError('Manifest conflict')
                    rows[i]=old[i]
        db.execute('INSERT INTO recovery_asset_intent VALUES (?,?,?)',(year,digest,json.dumps(rows,sort_keys=True)))
        commit(db)
    from .integrity import snapshot
    for row in rows:
        if row['status']!='PRESENT': continue
        h=row['sha256']; backup=safe_path(root,'recovery/assets/'+h)
        if backup.exists():
            if sha256_file(backup)!=h: raise ValueError('Corrupt snapshot')
        else:
            data=safe_path(Path(directory),row['source_name']).read_bytes()
            snapshot(root,h,data,minimum)
    db.execute('INSERT OR REPLACE INTO recovery_asset_manifest VALUES (?,?,?)',(year,digest,json.dumps(rows,sort_keys=True)))
    commit(db)
    db.execute("DELETE FROM recovery_asset_intent WHERE year=? AND digest=?",(year,digest))
    commit(db)
    # Publish only after the durable manifest identifies every snapshot.
    return asset_rows(root,db,year,digest,store,record,directory,minimum,True)
