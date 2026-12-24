"""Offline restore preparation only: never replaces the live journal."""
import sqlite3
from contextlib import closing
from pathlib import Path
import hashlib
import os
import json
from .core import require_space, safe_path
from .maintenance import journal_guard
from .restore_preflight import validate_candidate
from .restore_state import record, sync_dir, live_fingerprint


def _schema(path):
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as db:
        return db.execute('SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name').fetchall()


def _snapshot(source, target):
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    os.close(fd)
    with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)) as src:
        with closing(sqlite3.connect(target.as_uri() + '?mode=rw', uri=True)) as dst:
            src.backup(dst)
    validate_candidate(target)
    with target.open('rb') as f:
        os.fsync(f.fileno())
        return hashlib.file_digest(f, 'sha256').hexdigest()


def prepare_restore(root, candidate, *, minimum_free=10*1024**3):
    """Preserve snapshots in a new directory; caller must stop external clients."""
    root = Path(root).resolve(strict=True)
    candidate = Path(candidate).resolve(strict=True)
    live = safe_path(root, 'mirror-operations.sqlite')
    with journal_guard(root, exclusive=True) as check:
        validate_candidate(live)
        validate_candidate(candidate)
        if candidate.samefile(live):
            raise ValueError('Candidate is live journal')
        require_space(root, minimum_free, sum(p.stat().st_size + (Path(str(p)+'-wal').stat().st_size if Path(str(p)+'-wal').exists() else 0) for p in (live, candidate)))
        import tempfile
        directory = Path(tempfile.mkdtemp(prefix='restore-prepared-', dir=root))
        backup = directory / 'original.sqlite'
        staged = directory / 'candidate.sqlite'
        state = {'state': 'PREPARED', 'directory': directory.name, 'live': live_fingerprint(live)}
        record(root, state, initial=True)
        hashes = {'original': _snapshot(live, backup)}
        sync_dir(directory)
        record(root, dict(state, state='BACKUP_VERIFIED', sha256=hashes))
        hashes['candidate'] = _snapshot(candidate, staged)
        if _schema(backup) != _schema(staged):
            raise ValueError('Restore schema mismatch; snapshots retained')
        check()
        with (directory / 'prepared.json').open('x', encoding='utf-8') as f:
            json.dump({'state': 'STAGED', 'sha256': hashes}, f)
            f.flush()
            os.fsync(f.fileno())
        if os.name == 'posix':
            for folder in (directory, root):
                fd = os.open(folder, os.O_RDONLY)
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
        record(root, dict(state, state='STAGED', sha256=hashes))
        return directory, hashes
