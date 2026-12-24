"""Read-only check of loaded partitions against canonical JSON (DEC-003).

Each DuckDB/SQLite partition's application_current must match the latest canonical revision of the
applications it holds. A partition behind canonical is STALE (fixed by re-running the loader), not an
issue; content that differs from canonical, revisions ahead of canonical, rows in the wrong partition
and files that are not loaded partitions are issues. SQLite files that only hold collection tables are
NOT_LOADED.
"""
from pathlib import Path

from .canonical import CanonicalStore
from .core import sha256_bytes
from .duckdb_loader import PART, _Backend, partition_of
from .locking import writer
from .storage import _check_key_scheme


def _latest(root, country, cache):
    if country not in cache:
        latest = {}
        for r in CanonicalStore(root, 0)._records(country):
            if r['application_number'] not in latest or r['revision'] > latest[r['application_number']]['revision']:
                latest[r['application_number']] = r
        cache[country] = latest
    return cache[country]


def _check(root, backend, country, part, path, cache):
    db = backend.connect(path, read_only=True)
    try:
        _check_key_scheme(db)
        try:
            rows = db.execute('SELECT application_number,revision,payload_sha256,payload FROM application_current WHERE is_current').fetchall()
        except backend.missing_table():
            if backend.name == 'sqlite': return 'NOT_LOADED'
            raise ValueError('Not a loaded partition')
    finally:
        backend.close(db)
    latest, stale = _latest(root, country, cache), False
    for app, rev, sha, payload in rows:
        c = latest.get(app)
        if c is None: raise ValueError(f'Application not in canonical: {app}')
        if rev > c['revision']: raise ValueError(f'Partition ahead of canonical: {app}')
        if sha256_bytes(payload.encode()) != sha: raise ValueError(f'Payload hash mismatch: {app}')
        if rev < c['revision']: stale = True; continue
        if sha != c['payload_sha256']: raise ValueError(f'Payload differs from canonical: {app}')
        if partition_of(c) != part: raise ValueError(f'Row in wrong partition: {app}')
    held = {r[0] for r in rows}
    if any(partition_of(c) == part and a not in held for a, c in latest.items()): stale = True
    return 'STALE' if stale else 'CURRENT'


@writer
def mirror_report(root):
    root = Path(root)
    issues, partitions, cache = [], [], {}
    for directory in (root / 'db', root / 'db/sqlite', root / 'db/duckdb'):
        if directory.is_symlink():
            return {'issues': [{'source': str(directory), 'error': 'Unsafe directory'}], 'partitions': []}
    for name in ('duckdb', 'sqlite'):
        backend = _Backend(name)
        for path in sorted(root.glob(f'db/{name}/*/*.{backend.ext}')):
            key = f'{name}/{path.parent.name}/{path.stem}'
            try:
                if any(q.is_symlink() for q in (path, *path.parents) if q != root and q.is_relative_to(root)): raise ValueError('Unsafe partition')
                if not PART.fullmatch(path.stem): raise ValueError('Unexpected partition name')
                status = _check(root, backend, path.parent.name, path.stem, path, cache)
            except Exception as exc:
                status = 'ERROR'; issues.append({'source': key, 'error': str(exc)})
            partitions.append({'partition': key, 'status': status})
    return {'issues': issues, 'partitions': partitions}
