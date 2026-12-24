"""Offline asset reconciliation, revision-scoped and replayable."""
import json
from pathlib import Path
from .providers import asset_manifest
from .core import safe_path, atomic_create, sha256_bytes


def prepare_assets(store, record, directory, *, publish=True):
    if store.backend != 'sqlite':
        raise ValueError('SQLite authoritative')
    ident=record['identifier']
    key=json.dumps([ident['country'],ident['number'],ident.get('kind_code')])
    rows=asset_manifest(record,directory)
    root=store.path.parents[3]
    for row in rows:
        row['relative_path']=None
        if row['status']=='PRESENT':
            data=safe_path(Path(directory),row['source_name']).read_bytes()
            if sha256_bytes(data)!=row['sha256']: raise ValueError('Asset changed')
            from .integrity import snapshot
            snapshot(root,row['sha256'],data,store.minimum)
            rel='assets/sha256/'+row['sha256']
            row['relative_path']=rel
            if not publish: continue
            target=safe_path(root,rel)
            try: atomic_create(target,data,store.minimum)
            except FileExistsError:
                if sha256_bytes(target.read_bytes())!=row['sha256']: raise ValueError('Corrupt asset')
            row['relative_path']=rel
    return rows


def write_assets(store, record, revision, rows):
    ident=record['identifier']
    key=json.dumps([ident['country'],ident['number'],ident.get('kind_code')])
    store.db.execute('CREATE TABLE IF NOT EXISTS document_asset(document_key TEXT, revision INTEGER, ordinal INTEGER, payload TEXT NOT NULL, PRIMARY KEY(document_key,revision,ordinal), FOREIGN KEY(document_key,revision) REFERENCES document_revision(document_key,revision))')
    # Never downgrade a previously verified asset to MISSING on replay.
    prior={i:json.loads(p) for i,p in store.db.execute('SELECT ordinal,payload FROM document_asset WHERE document_key=? AND revision=?',(key,revision))}
    for i,row in enumerate(rows):
        old=prior.get(i,{})
        if old.get('status')=='PRESENT':
            if row.get('source_name')!=old.get('source_name') or (row.get('status')=='PRESENT' and row.get('sha256')!=old.get('sha256')): raise ValueError('Asset revision conflict')
            rows[i]=old
    store.db.execute('DELETE FROM document_asset WHERE document_key=? AND revision=?',(key,revision))
    store.db.executemany('INSERT INTO document_asset VALUES (?,?,?,?)',[(key,revision,i,json.dumps(r,sort_keys=True)) for i,r in enumerate(rows)])
    return rows


def reconcile_assets(store, record, revision, directory):
    rows=prepare_assets(store,record,directory)
    with store.db:
        write_assets(store,record,revision,rows)
    return rows
