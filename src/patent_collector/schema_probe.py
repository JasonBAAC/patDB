"""Read-only structural inspection; user_version is informational only."""
import sqlite3
from pathlib import Path
from contextlib import closing

REQUIRED={'recovery_journal': {'year','digest','source','state'},
          'recovery_asset_manifest': {'year','digest','payload'},
          'recovery_asset_intent': {'year','digest','payload'},
          'task': {'year','digest','status'}}

def inspect_schema(path):
    path=Path(path).resolve()
    result=dict(status='MISSING',user_version=None,missing_tables=[],missing_columns={},constraint_issues=[],index_issues=[],production_enabled=False)
    if not path.is_file(): return result
    try:
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
            result['user_version']=db.execute('PRAGMA user_version').fetchone()[0]
            tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            for table,required in REQUIRED.items():
                if table not in tables: result['missing_tables'].append(table); continue
                columns={r[1]:r for r in db.execute('PRAGMA table_info('+table+')')}
                missing=required-columns.keys()
                for name in sorted(required & columns.keys()):
                    row=columns[name]
                    expected='INTEGER' if name=='year' else 'TEXT'
                    if row[2].upper()!=expected:
                        result['constraint_issues'].append(f'{table}.{name}: expected {expected}')
                    if name in ('state','payload') and not row[3]:
                        result['constraint_issues'].append(f'{table}.{name}: expected NOT NULL')
                pk=[r[1] for r in sorted(columns.values(),key=lambda r:r[5]) if r[5]]
                if pk!=['year','digest']:
                    result['constraint_issues'].append(f'{table}: expected primary key (year,digest)')
                indexes=[]
                for idx in db.execute('PRAGMA index_list('+table+')'):
                    if not idx[2] or idx[4]: continue
                    keys=[r for r in db.execute('SELECT * FROM pragma_index_xinfo(?)',(idx[1],)) if r[5]]
                    indexes.append([(r[2],r[3],r[4]) for r in keys])
                if [('year',0,'BINARY'),('digest',0,'BINARY')] not in indexes:
                    result['index_issues'].append(f'{table}: missing compatible unique index (year,digest)')
                if missing: result['missing_columns'][table]=sorted(missing)
            result['status']='LEGACY_OR_INCOMPATIBLE' if result['missing_tables'] or result['missing_columns'] or result['constraint_issues'] or result['index_issues'] else 'STRUCTURE_PRESENT'
    except sqlite3.Error as exc:
        result.update(status='UNREADABLE',error=str(exc))
    return result
