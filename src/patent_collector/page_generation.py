"""Transactional journal change tokens; legacy readers retain logical hashing."""
from uuid import uuid4


def install(db, table):
    if table not in ('operation', 'revision_checkpoint'):
        raise ValueError('Unknown journal table')
    db.execute('CREATE TABLE IF NOT EXISTS page_generation (name TEXT PRIMARY KEY, epoch TEXT NOT NULL, generation INTEGER NOT NULL)')
    db.execute('INSERT OR IGNORE INTO page_generation VALUES (?,?,0)', (table, uuid4().hex))
    for action in ('INSERT', 'UPDATE', 'DELETE'):
        db.execute(f"CREATE TRIGGER IF NOT EXISTS page_gen_{table}_{action.lower()} AFTER {action} ON {table} BEGIN UPDATE page_generation SET generation=generation+1 WHERE name='{table}'; END")


def token(db, table):
    import re
    triggers = dict(db.execute("SELECT name,sql FROM sqlite_master WHERE type='trigger' AND tbl_name=?", (table,)))
    exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='page_generation'").fetchone()
    if not exists:
        if any(n.startswith('page_gen_') for n in triggers):
            raise ValueError('Generation integrity failure')
        return None
    row = db.execute('SELECT epoch,generation FROM page_generation WHERE name=?', (table,)).fetchone()
    if row is None and not any(n.startswith('page_gen_') for n in triggers):
        return None
    if row is None or not isinstance(row[0],str) or not re.fullmatch('[0-9a-f]{32}',row[0]) or type(row[1]) is not int or row[1]<0:
        raise ValueError('Generation integrity failure')
    for action in ('INSERT','UPDATE','DELETE'):
        name=f'page_gen_{table}_{action.lower()}'
        expected=f"CREATE TRIGGER {name} AFTER {action} ON {table} BEGIN UPDATE page_generation SET generation=generation+1 WHERE name='{table}'; END"
        if triggers.get(name)!=expected:
            raise ValueError('Generation integrity failure: trigger')
    return f'g3:{row[0]}:{row[1]}:{db.execute("PRAGMA schema_version").fetchone()[0]}'


def rotate_epochs(root):
    from pathlib import Path
    from .maintenance import journal_guard
    from .core import safe_path
    if not safe_path(Path(root), "mirror-operations.sqlite").is_file():
        raise ValueError("Journal missing")
    with journal_guard(root, exclusive=True):
        return _rotate_epochs(root)

def _rotate_epochs(root):
    """Explicit offline post-restore step; never restores or overwrites a file."""
    import sqlite3
    from pathlib import Path
    from contextlib import closing
    from .core import safe_path
    path = safe_path(Path(root), 'mirror-operations.sqlite')
    if not path.is_file():
        raise ValueError('Journal missing')
    with closing(sqlite3.connect(path.as_uri()+'?mode=rw', uri=True)) as db:
        with db:
            db.execute('BEGIN IMMEDIATE')
            tables = [t for t in ('operation','revision_checkpoint') if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (t,)).fetchone()]
            if not tables:
                raise ValueError('Journal tables missing')
            for table in tables:
                if token(db, table) is None:
                    raise ValueError('Legacy journal requires migration before epoch rotation')
            for table in tables:
                db.execute('UPDATE page_generation SET epoch=?,generation=0 WHERE name=?', (uuid4().hex,table))
        return len(tables)
