"""Candidate offline revision store. Explicit partition year; SQLite authoritative."""
from .fencing import commit, checkpoint
from .locking import writer
import json, sqlite3, re
from pathlib import Path
from .core import DocumentId, safe_path, require_space, sha256_bytes, atomic_create, utc_now
from uuid import uuid4

class Store:
    def __init__(self, root, country, year, backend='sqlite', minimum=10_000_000_000):
        if not re.fullmatch('[A-Z]{2}',country) or type(year) is not int or not 1000<=year<=9999 or backend not in ('sqlite','duckdb'): raise ValueError('Invalid partition')
        self.root=Path(root).resolve()
        self.country=country; self.year=year; self.minimum=minimum
        self.path=safe_path(Path(root),f'db/{backend}/{country}/{year}.{backend}')
        require_space(self.path.parent,minimum); self.path.parent.mkdir(parents=True,exist_ok=True)
        self.backend=backend
        if backend=='sqlite': self.db=sqlite3.connect(self.path); self.db.execute('PRAGMA foreign_keys=ON')
        else:
            import duckdb
            self.db=duckdb.connect(str(self.path))
        self.db.execute('CREATE TABLE IF NOT EXISTS document_revision(document_key VARCHAR NOT NULL, revision INTEGER NOT NULL, raw_sha256 VARCHAR NOT NULL, payload VARCHAR NOT NULL, is_current BOOLEAN NOT NULL, PRIMARY KEY(document_key,revision))')
        if backend=='sqlite': self.db.execute('CREATE UNIQUE INDEX IF NOT EXISTS one_current ON document_revision(document_key) WHERE is_current=1')
        if backend=='sqlite':
            self.db.execute('CREATE TABLE IF NOT EXISTS outbox(document_key VARCHAR NOT NULL, revision INTEGER NOT NULL, PRIMARY KEY(document_key,revision))')
            self.db.execute('INSERT OR IGNORE INTO outbox SELECT document_key,revision FROM document_revision')
        commit(self.db)
    def close(self): self.db.close()
    def put(self, record, raw, asset_rows=None):
        @writer
        def locked(root):
            checkpoint()
            return self._put(record,raw,asset_rows)
        return locked(self.root)
    def _put(self, record, raw, asset_rows=None):
        ident=DocumentId(**record['identifier'])
        if ident.country!=self.country or sha256_bytes(raw)!=record['raw_sha256']: raise ValueError('Record mismatch')
        key=json.dumps([ident.country,ident.number,ident.kind_code]); payload=json.dumps(record,ensure_ascii=False,sort_keys=True)
        require_space(self.path.parent,self.minimum,len(payload.encode())+len(raw))
        if asset_rows is not None and self.backend != 'sqlite': raise ValueError('SQLite authoritative')
        def related(rev):
            if asset_rows is not None:
                from .recovery import write_assets
                write_assets(self,record,rev,asset_rows)
            if self.backend == 'sqlite':
                self.db.execute('CREATE TABLE IF NOT EXISTS application_relation(document_key TEXT, revision INTEGER, application_country TEXT, application_number TEXT NOT NULL, PRIMARY KEY(document_key,revision), FOREIGN KEY(document_key,revision) REFERENCES document_revision(document_key,revision))')
                ref=record.get('application_reference') or {}
                if ref.get('doc-number'):
                    self.db.execute('INSERT OR REPLACE INTO application_relation VALUES (?,?,?,?)',(key,rev,ref.get('country'),ref['doc-number']))
        self.db.execute('BEGIN IMMEDIATE' if self.backend=='sqlite' else 'BEGIN TRANSACTION')
        try:
            row=self.db.execute('SELECT revision,raw_sha256,payload FROM document_revision WHERE document_key=? AND is_current=true',[key]).fetchone()
            if row and row[1:]==(record['raw_sha256'],payload): related(row[0]); commit(self.db); return row[0]
            rev=row[0]+1 if row else 1
            self.db.execute('UPDATE document_revision SET is_current=false WHERE document_key=? AND is_current=true',[key])
            self.db.execute('INSERT INTO document_revision VALUES (?,?,?,?,?)',[key,rev,record['raw_sha256'],payload,True])
            if self.backend=='sqlite': self.db.execute('INSERT INTO outbox VALUES (?,?)',[key,rev])
            related(rev)
            commit(self.db); return rev
        except Exception:
            self.db.rollback(); raise

def save_manifest(root, raw, provider, operation, status, minimum=10_000_000_000):
    digest=sha256_bytes(raw)
    target=safe_path(Path(root),f'raw/{provider}/{operation}/{digest}.bin')
    try: atomic_create(target,raw,minimum)
    except FileExistsError:
        if sha256_bytes(target.read_bytes())!=digest: raise ValueError('Corrupt raw file')
    event=uuid4().hex
    manifest={'event_id':event,'provider':provider,'operation':operation,'status':status,'raw_sha256':digest,'received_at':utc_now().isoformat(),'raw_path':target.relative_to(Path(root).resolve()).as_posix()}
    atomic_create(safe_path(Path(root),f'manifests/{event}.json'),json.dumps(manifest).encode(),minimum)
    return manifest
