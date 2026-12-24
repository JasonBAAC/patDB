import sqlite3
from patent_collector.schema_probe import inspect_schema

def test_readonly_schema(tmp_path):
    p=tmp_path/'legacy.sqlite'
    assert inspect_schema(p)['status']=='MISSING'
    assert not p.exists()
    with sqlite3.connect(p) as db:
        db.execute('CREATE TABLE recovery_journal(year INTEGER,digest TEXT,source TEXT,state TEXT)')
    before=p.read_bytes()
    r=inspect_schema(p)
    assert r['status']=='LEGACY_OR_INCOMPATIBLE'
    assert 'recovery_asset_manifest' in r['missing_tables']
    assert p.read_bytes()==before

def test_constraints(tmp_path):
    p=tmp_path/'db.sqlite'
    with sqlite3.connect(p) as db:
        for table, cols in [('recovery_journal','source TEXT,state TEXT NOT NULL'),('recovery_asset_manifest','payload TEXT NOT NULL'),('recovery_asset_intent','payload TEXT NOT NULL'),('task','status TEXT')]:
            db.execute(f'CREATE TABLE {table}(year TEXT,digest TEXT,{cols},PRIMARY KEY(year,digest))')
    r=inspect_schema(p)
    assert r['status']=='LEGACY_OR_INCOMPATIBLE'
    assert r['constraint_issues']

def test_probe_cli(tmp_path,capsys):
    from patent_collector.cli import main
    assert main(['schema-probe','--database',str(tmp_path/'missing')])==10
    assert 'MISSING' in capsys.readouterr().out

def test_index_order(tmp_path):
    p=tmp_path/'db.sqlite'
    with sqlite3.connect(p) as db:
        for table, cols in [('recovery_journal','source TEXT,state TEXT NOT NULL'),('recovery_asset_manifest','payload TEXT NOT NULL'),('recovery_asset_intent','payload TEXT NOT NULL'),('task','status TEXT')]:
            db.execute(f'CREATE TABLE {table}(year INTEGER,digest TEXT,{cols},PRIMARY KEY(digest,year))')
    assert len(inspect_schema(p)['index_issues'])==4

def test_index_present(tmp_path):
    p=tmp_path/'db.sqlite'
    with sqlite3.connect(p) as db:
        for table, cols in [('recovery_journal','source TEXT,state TEXT NOT NULL'),('recovery_asset_manifest','payload TEXT NOT NULL'),('recovery_asset_intent','payload TEXT NOT NULL'),('task','status TEXT')]:
            db.execute(f'CREATE TABLE {table}(year INTEGER,digest TEXT,{cols},PRIMARY KEY(year,digest))')
    assert inspect_schema(p)['status']=='STRUCTURE_PRESENT'
