"""Per-attempt checkpoints; never trust a checkpoint instead of replaying data."""
import json
import re
from .core import safe_path, sha256_file, utc_now
from .fencing import commit
from .page_generation import install


def verify_file(root, relative, digest):
    if not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest):
        raise ValueError('Invalid evidence digest')
    path = safe_path(root, relative)
    if not path.is_file() or sha256_file(path) != digest:
        raise ValueError('Missing or corrupt evidence')


def verify_revision(root, digest, payload, assets):
    if json.loads(payload).get('raw_sha256') != digest:
        raise ValueError('Revision digest mismatch')
    verify_file(root, f'recovery/raw/{digest}.xml', digest)
    for asset in assets:
        row = json.loads(asset[3])
        if row.get('status') == 'PRESENT':
            h = row.get('sha256')
            if row.get('relative_path') != f'assets/sha256/{h}':
                raise ValueError('Invalid asset path')
            verify_file(root, row['relative_path'], h)


class RevisionJournal:
    def __init__(self, db, operation):
        self.db, self.operation = db, operation
        db.execute('CREATE TABLE IF NOT EXISTS revision_checkpoint(operation_id TEXT, document_key TEXT, revision INTEGER, state TEXT NOT NULL, updated TEXT NOT NULL, PRIMARY KEY(operation_id,document_key,revision))')
        db.execute("CREATE INDEX IF NOT EXISTS idx_revision_checkpoint_page ON revision_checkpoint(updated DESC,operation_id ASC,document_key ASC,revision ASC)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_revision_checkpoint_null_operation_id ON revision_checkpoint(operation_id) WHERE operation_id IS NULL")
        db.execute("CREATE INDEX IF NOT EXISTS idx_revision_checkpoint_null_document_key ON revision_checkpoint(document_key) WHERE document_key IS NULL")
        db.execute("CREATE INDEX IF NOT EXISTS idx_revision_checkpoint_null_revision ON revision_checkpoint(revision) WHERE revision IS NULL")
        install(db, 'revision_checkpoint')
        commit(db)

    def prepare(self, key, rev):
        self.db.execute('INSERT INTO revision_checkpoint VALUES (?,?,?,?,?)', (self.operation,key,rev,'PREPARED',utc_now().isoformat()))
        commit(self.db)

    def committed(self, key, rev):
        cur = self.db.execute("UPDATE revision_checkpoint SET state='COMMITTED',updated=? WHERE operation_id=? AND document_key=? AND revision=? AND state='PREPARED'", (utc_now().isoformat(),self.operation,key,rev))
        if cur.rowcount != 1:
            self.db.rollback()
            raise ValueError('Invalid revision transition')
        commit(self.db)


from .maintenance import guarded

@guarded
def report_journal(root, limit=100, offset=0):
    import sqlite3
    from pathlib import Path
    from contextlib import closing
    if not 1 <= limit <= 10000:
        raise ValueError('Limit must be 1..10000')
    if offset < 0: raise ValueError('Offset must be nonnegative')
    path=safe_path(Path(root),'mirror-operations.sqlite')
    if not path.is_file():
        return {'operations': [], 'checkpoints': [], 'exists': False}
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row
        db.execute('BEGIN')
        operations=[dict(r) for r in db.execute('SELECT * FROM operation ORDER BY updated DESC,id LIMIT ? OFFSET ?', (limit,offset))]
        checkpoints=[]
        if db.execute("SELECT 1 FROM sqlite_master WHERE name='revision_checkpoint'").fetchone():
            checkpoints=[dict(r) for r in db.execute('SELECT * FROM revision_checkpoint ORDER BY updated DESC,operation_id,document_key,revision LIMIT ? OFFSET ?', (limit,offset))]
        return {'operations':operations,'checkpoints':checkpoints,'exists':True,'limit_per_table':limit,'offset_per_table':offset}
