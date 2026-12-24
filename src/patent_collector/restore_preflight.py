"""Read-only candidate validation; not a restore or authorization to restore."""
import sqlite3
from contextlib import closing
from pathlib import Path
from .page_generation import token


def validate_candidate(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError('Restore candidate must be a file')
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        if db.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
            raise ValueError('Restore candidate integrity failure')
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if 'operation' not in tables:
            raise ValueError('Restore candidate operation table missing')
        selected = sorted(tables & {'operation', 'revision_checkpoint'})
        for table in selected:
            if token(db, table) is None:
                raise ValueError('Restore candidate requires migration')
        return selected
