"""Candidate offline revision store keyed by normalized application number (Q3-C, DEC-002, DEC-008).

One current row per application; grant preferred over publication (Q4-D, original PART 5.4).
document_key column holds the application key (e.g. US18123456). Every document seen is listed in
application_document; application-scoped datasets (KIPRIS CPC) are kept in application_dataset (PROPOSED).
Partitions created with the former document key are refused, never converted (owner decision 2026-12-24)."""
from .fencing import commit, checkpoint
from .locking import writer
import json, sqlite3, re
from pathlib import Path
from .core import DocumentId, safe_path, require_space, sha256_bytes, atomic_create, utc_now, normalize_application_number
from uuid import uuid4

KEY_SCHEME='APPLICATION_NUMBER'
DOCUMENT_TYPES=('GRANT','PUBLICATION')

def application_key(record):
    """Normalized application number for a parsed document or an application-scoped dataset."""
    ident=record.get('identifier') or {}
    if record.get('dataset'):
        return normalize_application_number(ident.get('country'),ident.get('number'))
    ref=record.get('application_reference') or {}
    return normalize_application_number(ref.get('country') or ident.get('country'),ref.get('doc-number'))

def _check_key_scheme(db):
    """Refuse partitions written with the former document key before any write happens."""
    try: rows=db.execute('SELECT COUNT(*) FROM document_revision').fetchone()[0]
    except Exception: rows=0
    try: scheme=db.execute("SELECT value FROM store_meta WHERE key='key_scheme'").fetchone()
    except Exception: scheme=None
    if (scheme is None and rows) or (scheme is not None and scheme[0]!=KEY_SCHEME):
        raise ValueError('Legacy document-keyed partition')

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
        try: _check_key_scheme(self.db)
        except Exception: self.db.close(); raise
        self.db.execute('CREATE TABLE IF NOT EXISTS store_meta(key VARCHAR PRIMARY KEY, value VARCHAR NOT NULL)')
        if self.db.execute("SELECT 1 FROM store_meta WHERE key='key_scheme'").fetchone() is None:
            self.db.execute("INSERT INTO store_meta VALUES ('key_scheme',?)",[KEY_SCHEME])
        self.db.execute('CREATE TABLE IF NOT EXISTS document_revision(document_key VARCHAR NOT NULL, revision INTEGER NOT NULL, raw_sha256 VARCHAR NOT NULL, payload VARCHAR NOT NULL, is_current BOOLEAN NOT NULL, PRIMARY KEY(document_key,revision))')
        if backend=='sqlite': self.db.execute('CREATE UNIQUE INDEX IF NOT EXISTS one_current ON document_revision(document_key) WHERE is_current=1')
        if backend=='sqlite':
            self.db.execute('CREATE TABLE IF NOT EXISTS outbox(document_key VARCHAR NOT NULL, revision INTEGER NOT NULL, PRIMARY KEY(document_key,revision))')
            self.db.execute('INSERT OR IGNORE INTO outbox SELECT document_key,revision FROM document_revision')
            self.db.execute('CREATE TABLE IF NOT EXISTS application_document(application_key TEXT NOT NULL, document_type TEXT NOT NULL, country TEXT NOT NULL, document_number TEXT NOT NULL, kind_code TEXT, raw_sha256 TEXT NOT NULL, selected INTEGER NOT NULL, PRIMARY KEY(application_key,country,document_number,kind_code))')
            self.db.execute('CREATE TABLE IF NOT EXISTS application_dataset(application_key TEXT NOT NULL, dataset TEXT NOT NULL, revision INTEGER NOT NULL, raw_sha256 TEXT NOT NULL, payload TEXT NOT NULL, is_current INTEGER NOT NULL, PRIMARY KEY(application_key,dataset,revision))')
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
        key=application_key(record)
        if key[:2]!=self.country: raise ValueError('Record mismatch')
        if not record.get('dataset') and self.backend=='sqlite':
            cell=self._current_cpc(key)
            if cell is not None: record=dict(record,cpc=cell)  # CPC cell merged into the application row
        payload=json.dumps(record,ensure_ascii=False,sort_keys=True)
        require_space(self.path.parent,self.minimum,len(payload.encode())+len(raw))
        if asset_rows is not None and self.backend != 'sqlite': raise ValueError('SQLite authoritative')
        if record.get('dataset'):
            if asset_rows is not None or self.backend!='sqlite': raise ValueError('Dataset rows are SQLite only, without assets')
            return self._put_dataset(key,record,payload)
        doc_type=record.get('document_type')
        if doc_type not in DOCUMENT_TYPES: raise ValueError('Unknown document type')
        def seen(selected):
            if self.backend!='sqlite': return
            if selected: self.db.execute('UPDATE application_document SET selected=0 WHERE application_key=?',(key,))
            self.db.execute('INSERT INTO application_document VALUES (?,?,?,?,?,?,?) ON CONFLICT(application_key,country,document_number,kind_code) DO UPDATE SET document_type=excluded.document_type, raw_sha256=excluded.raw_sha256, selected=excluded.selected',
                            (key,doc_type,ident.country,ident.number,ident.kind_code,record['raw_sha256'],1 if selected else 0))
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
            if row and doc_type=='PUBLICATION' and json.loads(row[2]).get('document_type')=='GRANT':
                seen(False); commit(self.db); return row[0]
            if row and row[1:]==(record['raw_sha256'],payload): seen(True); related(row[0]); commit(self.db); return row[0]
            rev=row[0]+1 if row else 1
            self.db.execute('UPDATE document_revision SET is_current=false WHERE document_key=? AND is_current=true',[key])
            self.db.execute('INSERT INTO document_revision VALUES (?,?,?,?,?)',[key,rev,record['raw_sha256'],payload,True])
            if self.backend=='sqlite': self.db.execute('INSERT INTO outbox VALUES (?,?)',[key,rev])
            seen(True)
            related(rev)
            commit(self.db); return rev
        except Exception:
            self.db.rollback(); raise

    def _current_cpc(self, key):
        row=self.db.execute("SELECT payload FROM application_dataset WHERE application_key=? AND dataset='application_cpc' AND is_current=1",(key,)).fetchone()
        return json.loads(row[0]).get('cpc') if row else None

    def _merge_cpc_into_row(self, key, cell):
        """New row revision carrying the CPC cell; assets and relations of the previous revision are carried over."""
        row=self.db.execute('SELECT revision,raw_sha256,payload FROM document_revision WHERE document_key=? AND is_current=1',(key,)).fetchone()
        if not row: return
        merged=json.loads(row[2])
        if merged.get('cpc')==cell: return
        merged['cpc']=cell; rev=row[0]+1
        self.db.execute('UPDATE document_revision SET is_current=0 WHERE document_key=? AND is_current=1',(key,))
        self.db.execute('INSERT INTO document_revision VALUES (?,?,?,?,1)',(key,rev,row[1],json.dumps(merged,ensure_ascii=False,sort_keys=True)))
        self.db.execute('INSERT INTO outbox VALUES (?,?)',(key,rev))
        for table,cols in (('document_asset','ordinal,payload'),('application_relation','application_country,application_number')):
            if self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone():
                self.db.execute(f'INSERT INTO {table} SELECT document_key,?,{cols} FROM {table} WHERE document_key=? AND revision=?',(rev,key,row[0]))

    def _put_dataset(self, key, record, payload):
        dataset=record['dataset']
        self.db.execute('BEGIN IMMEDIATE')
        try:
            row=self.db.execute('SELECT revision,raw_sha256,payload FROM application_dataset WHERE application_key=? AND dataset=? AND is_current=1',(key,dataset)).fetchone()
            if row and row[1:]==(record['raw_sha256'],payload): rev=row[0]
            else:
                rev=row[0]+1 if row else 1
                self.db.execute('UPDATE application_dataset SET is_current=0 WHERE application_key=? AND dataset=? AND is_current=1',(key,dataset))
                self.db.execute('INSERT INTO application_dataset VALUES (?,?,?,?,?,1)',(key,dataset,rev,record['raw_sha256'],payload))
            if dataset=='application_cpc': self._merge_cpc_into_row(key,record.get('cpc'))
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
