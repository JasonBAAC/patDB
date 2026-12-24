"""Durable per-attempt mirror journal. Replay is additive, not distributed atomicity."""
import hashlib
import json
import sqlite3
from uuid import uuid4
from contextlib import contextmanager
from .core import safe_path, utc_now
from .fencing import commit
from .page_generation import install


def fingerprint(db, query, json_columns=()):
    """Hash ordered logical rows with explicit framing and bounded fetch batches."""
    digest = hashlib.sha256()
    cursor = db.execute(query)
    while batch := cursor.fetchmany(256):
        for row in batch:
            values = list(row)
            for index in json_columns:
                values[index] = json.loads(values[index])
            data = json.dumps(values, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()
            digest.update(len(data).to_bytes(8, 'big'))
            digest.update(data)
    return digest.hexdigest()


class OperationJournal:
    def __init__(self, root):
        from .maintenance import journal_guard
        self._guard = journal_guard(root)
        self._check_lock = self._guard.__enter__()
        try:
            self.db = sqlite3.connect(safe_path(root, 'mirror-operations.sqlite'))
            self.db.execute('PRAGMA synchronous=FULL')
            self.db.execute('CREATE TABLE IF NOT EXISTS operation(id TEXT PRIMARY KEY, country TEXT, year INTEGER, state TEXT, source_hash TEXT, updated TEXT, error TEXT)')
            self.db.execute("CREATE INDEX IF NOT EXISTS idx_operation_page ON operation(updated DESC,id ASC)")
            self.db.execute("CREATE INDEX IF NOT EXISTS idx_operation_null_updated ON operation(updated) WHERE updated IS NULL")
            self.db.execute("CREATE INDEX IF NOT EXISTS idx_operation_null_id ON operation(id) WHERE id IS NULL")
            install(self.db, 'operation')
            commit(self.db)
        except BaseException:
            try:
                if hasattr(self, 'db'):
                    self.db.close()
            finally:
                self._guard.__exit__(None, None, None)
            raise

    def start(self, country, year, source_hash):
        self._check_lock()
        self.db.execute("UPDATE operation SET state='INTERRUPTED',updated=? WHERE country=? AND year=? AND state='RUNNING'", (utc_now().isoformat(), country, year))
        ident = uuid4().hex
        self.db.execute('INSERT INTO operation VALUES (?,?,?,?,?,?,NULL)', (ident,country,year,'RUNNING',source_hash,utc_now().isoformat()))
        commit(self.db)
        return ident

    def finish(self, ident, state, error=None):
        self._check_lock()
        if state not in ('VERIFIED','FAILED'):
            raise ValueError('Invalid terminal state')
        cursor = self.db.execute("UPDATE operation SET state=?,updated=?,error=? WHERE id=? AND state='RUNNING'", (state,utc_now().isoformat(),error,ident))
        if cursor.rowcount != 1:
            self.db.rollback()
            raise ValueError('Invalid operation transition')
        commit(self.db)

    def close(self):
        try:
            self.db.close()
        finally:
            self._guard.__exit__(None, None, None)


@contextmanager
def tracked(root, country, year, source_hash):
    from .maintenance import journal_guard
    with journal_guard(root):
        yield from _tracked(root, country, year, source_hash)

def _tracked(root, country, year, source_hash):
    journal = OperationJournal(root)
    try:
        ident = journal.start(country, year, source_hash)
        try:
            yield journal, ident
        except Exception as exc:
            journal.finish(ident, 'FAILED', type(exc).__name__)
            raise
        else:
            journal.finish(ident, 'VERIFIED')
    finally:
        journal.close()
