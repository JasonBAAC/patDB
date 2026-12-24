"""Independent load of Canonical JSON into DuckDB (DEC-003), without going through SQLite.

Confirmed basis: Canonical JSON is the load source (Q15-F, DEC-003); SQLite3/DuckDB files split by
COUNTRY_YEAR (Q67, DEC-006); partition year = document publication year (Q127-D), taken from
payload['publication_date']; unknown year goes to UNKNOWN (Q131-D); a row that moves partition is
logically deleted in the old one (Q143-D); canonical data is only read (DEC-004).

PROPOSED: table application_current, full scan of canonical per run, per-partition transactions
(a crash between partitions can leave a row current in two partitions until the next run).
"""
import json
import re
from pathlib import Path

from .canonical import CanonicalStore
from .core import require_space, safe_path
from .locking import writer
from .storage import KEY_SCHEME, _check_key_scheme

DDL = ('CREATE TABLE IF NOT EXISTS application_current(application_number VARCHAR PRIMARY KEY, revision INTEGER NOT NULL, '
       'payload_sha256 VARCHAR NOT NULL, payload VARCHAR NOT NULL, is_current BOOLEAN NOT NULL)')
PART = re.compile(r'\d{4}|UNKNOWN')
DATE = re.compile(r'(\d{4})-\d{2}-\d{2}')


def partition_of(record):
    m = DATE.fullmatch(str(record['payload'].get('publication_date') or ''))
    return m.group(1) if m else 'UNKNOWN'


def _read(path):
    import duckdb
    with duckdb.connect(str(path), read_only=True) as db:
        _check_key_scheme(db)
        try:
            return {a: (rev, sha, cur) for a, rev, sha, cur in
                    db.execute('SELECT application_number,revision,payload_sha256,is_current FROM application_current').fetchall()}
        except duckdb.CatalogException:
            return {}


def load_duckdb(root, country, minimum=10_000_000_000):
    if not isinstance(country, str) or not re.fullmatch('[A-Z]{2}', country):
        raise ValueError('Invalid country')
    import duckdb

    @writer
    def locked(root):
        latest = {}
        for r in CanonicalStore(root, minimum)._records(country):
            if r['application_number'] not in latest or r['revision'] > latest[r['application_number']]['revision']:
                latest[r['application_number']] = r
        target = {a: partition_of(r) for a, r in latest.items()}
        directory = safe_path(root, f'db/duckdb/{country}')
        existing = {p.stem: p for p in directory.glob('*.duckdb') if PART.fullmatch(p.stem)} if directory.exists() else {}
        # Validate every existing partition before writing anything.
        for part, path in existing.items():
            for app, (rev, _, _) in _read(path).items():
                if app not in latest:
                    raise ValueError(f'Application not in canonical: {app}')
                if rev > latest[app]['revision']:
                    raise ValueError(f'Partition ahead of canonical: {app}')
        report = dict(inserted=0, updated=0, unchanged=0, retired=0, partitions=sorted(set(target.values())))
        for part in sorted(set(existing) | set(target.values())):
            path = directory / f'{part}.duckdb'
            require_space(directory, minimum)
            directory.mkdir(parents=True, exist_ok=True)
            with duckdb.connect(str(path)) as db:
                db.execute(DDL)
                db.execute('CREATE TABLE IF NOT EXISTS store_meta(key VARCHAR PRIMARY KEY, value VARCHAR NOT NULL)')
                db.execute('BEGIN TRANSACTION')
                try:
                    if db.execute("SELECT 1 FROM store_meta WHERE key='key_scheme'").fetchone() is None:
                        db.execute("INSERT INTO store_meta VALUES ('key_scheme',?)", [KEY_SCHEME])
                    current = {a: (rev, sha, cur) for a, rev, sha, cur in
                               db.execute('SELECT application_number,revision,payload_sha256,is_current FROM application_current').fetchall()}
                    for app, r in latest.items():
                        if target[app] != part:
                            continue
                        row = [r['revision'], r['payload_sha256'], json.dumps(r['payload'], ensure_ascii=False, sort_keys=True)]
                        ex = current.get(app)
                        if ex is None:
                            db.execute('INSERT INTO application_current VALUES (?,?,?,?,true)', [app] + row); report['inserted'] += 1
                        elif ex == (r['revision'], r['payload_sha256'], True):
                            report['unchanged'] += 1
                        else:
                            db.execute('UPDATE application_current SET revision=?, payload_sha256=?, payload=?, is_current=true WHERE application_number=?', row + [app])
                            report['updated'] += 1
                    for app, (_, _, cur) in current.items():
                        if cur and target.get(app) != part:
                            db.execute('UPDATE application_current SET is_current=false WHERE application_number=?', [app]); report['retired'] += 1
                    db.execute('COMMIT')
                except BaseException:
                    db.execute('ROLLBACK'); raise
        return report

    return locked(Path(root).resolve())
