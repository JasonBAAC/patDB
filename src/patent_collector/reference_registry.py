"""Persistent advisory census; never grants deletion authority."""
import json
import sqlite3
from contextlib import closing
from hashlib import sha256
from .locking import writer
from .references import reference_report
from .core import sha256_file, require_space
from .registry_recovery import logical_fingerprint, pending


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


@writer
def registry(root, refresh=False, minimum=10_000_000_000):
    path = root / 'reference-registry.sqlite'
    if path.is_symlink():
        raise ValueError('Registry symlink prohibited')
    report = reference_report(root)
    # Verify the bytes behind each reference, including recovery snapshots.
    for digest, sources in report['references'].items():
        raw = any(s.endswith(':raw') for s in sources)
        asset = any(not s.endswith(':raw') for s in sources)
        paths = []
        if raw:
            paths.append(root / 'recovery' / 'raw' / (digest + '.xml'))
        if asset:
            paths.extend([root / 'assets' / 'sha256' / digest,
                          root / 'recovery' / 'assets' / digest])
        for p in paths:
            try:
                if any(q.is_symlink() for q in (p, p.parent, p.parent.parent)) or not p.is_file() or sha256_file(p) != digest:
                    raise ValueError('Missing, unsafe or corrupt referenced bytes')
            except (OSError, ValueError) as exc:
                report['issues'].append({'source': p.relative_to(root).as_posix(), 'error': str(exc)})
    report['logical_sqlite_fingerprint'] = logical_fingerprint(root) if not report['issues'] else None
    payload = encode(report)
    fingerprint = sha256(payload.encode()).hexdigest()
    previous = None
    if refresh:
        require_space(root, minimum, len(payload.encode()))
        with closing(sqlite3.connect(path)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS census(id INTEGER PRIMARY KEY CHECK(id=1), fingerprint TEXT NOT NULL, payload TEXT NOT NULL)')
            previous = db.execute('SELECT fingerprint,payload FROM census WHERE id=1').fetchone()
            db.execute('INSERT OR REPLACE INTO census VALUES (1,?,?)', (fingerprint, payload))
    elif path.exists():
        with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as db:
            previous = db.execute('SELECT fingerprint,payload FROM census WHERE id=1').fetchone()
    valid = previous is not None and sha256(previous[1].encode()).hexdigest() == previous[0]
    return dict(report, recovery_pending=pending(root), fingerprint=fingerprint, registry_status='REFRESHED' if refresh else 'MISSING' if previous is None else 'CORRUPT' if not valid else 'CURRENT' if previous[0]==fingerprint else 'STALE', previous_valid=valid)
