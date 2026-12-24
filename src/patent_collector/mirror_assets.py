"""Additive mirror asset synchronization; conflicting rows are never overwritten."""
import json

QUERY = 'SELECT document_key,revision,ordinal,payload FROM document_asset ORDER BY document_key,revision,ordinal'
DDL = 'CREATE TABLE IF NOT EXISTS document_asset(document_key VARCHAR NOT NULL, revision INTEGER NOT NULL, ordinal INTEGER NOT NULL, payload VARCHAR NOT NULL, PRIMARY KEY(document_key,revision,ordinal))'

def rows(db, duck=False):
    tables = db.execute('SELECT table_name FROM information_schema.tables' if duck else "SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    return db.execute(QUERY).fetchall() if ('document_asset',) in tables else []

def missing_assets(source, target):
    expected = {tuple(r[:3]): json.loads(r[3]) for r in source}
    for r in target:
        if tuple(r[:3]) not in expected or expected[tuple(r[:3])] != json.loads(r[3]):
            raise ValueError('Mirror asset conflict')
    present = {tuple(r[:3]) for r in target}
    return [r for r in source if tuple(r[:3]) not in present]
