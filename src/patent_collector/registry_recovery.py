"""Durable pending marker and logical SQLite snapshot (cooperative writers only)."""
import sqlite3
from contextlib import closing
from hashlib import sha256
from .core import require_space, safe_path


def logical_fingerprint(root):
    h=sha256()
    paths=sorted(root.glob('db/sqlite/*/*.sqlite'))
    if (root/'collection.sqlite').exists(): paths.append(root/'collection.sqlite')
    for p in paths:
        if any(q.is_symlink() for q in (p,*p.parents) if q!=root and q.is_relative_to(root)):
            raise ValueError('Unsafe database')
        h.update(str(p.relative_to(root)).encode()+b'\0')
        with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)) as db:
            db.execute('BEGIN')
            for line in db.iterdump(): h.update(line.encode()+b'\n')
    return h.hexdigest()


def pending(root, value=None, minimum=0):
    p=safe_path(root,'registry-recovery.sqlite')
    if value is None and not p.exists(): return False
    if value is not None: require_space(root,minimum)
    with closing(sqlite3.connect(p if value is not None else p.as_uri()+'?mode=ro',uri=value is None)) as db, db:
        if value is not None:
            db.execute('PRAGMA synchronous=FULL')
            db.execute('CREATE TABLE IF NOT EXISTS pending(id INTEGER PRIMARY KEY CHECK(id=1))')
            if value: db.execute('INSERT OR IGNORE INTO pending VALUES (1)')
            else: db.execute('DELETE FROM pending')
        return bool(db.execute('SELECT 1 FROM pending').fetchone())
