"""Durable restore intent and execution states."""
import json
import os
import hashlib
import tempfile
from pathlib import Path

NAME = 'restore-active.json'
TRANSITIONS = {'PREPARED': 'BACKUP_VERIFIED', 'BACKUP_VERIFIED': 'STAGED', 'STAGED': 'COMMIT_PENDING', 'COMMIT_PENDING': 'REPLACE_PENDING', 'REPLACE_PENDING': 'RESTORED', 'RESTORED': 'VERIFIED'}
CANCELLABLE = ('PREPARED', 'BACKUP_VERIFIED', 'STAGED', 'COMMIT_PENDING')


def sync_dir(path):
    if os.name == 'posix':
        fd = os.open(path, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def atomic_json(path, state):
    fd, temp = tempfile.mkstemp(prefix='restore-state-', dir=path.parent)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(state, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)
    sync_dir(path.parent)


def record(root, state, *, initial=False):
    """Caller holds exclusive maintenance lock. Retain failed temp files."""
    path = root / NAME
    if initial:
        if os.path.lexists(path):
            raise ValueError('Restore recovery required')
    else:
        previous = load(root)
        allowed = previous is not None and (TRANSITIONS.get(previous['state']) == state['state'] or (previous['state'] in ('REPLACE_PENDING','RESTORED','VERIFIED') and state['state'] == 'ROLLBACK_PENDING') or (previous['state'] == 'ROLLBACK_PENDING' and state['state'] == 'ROLLED_BACK') or (previous['state'] in CANCELLABLE and state['state'] == 'CANCEL_PENDING' and state.get('previous_state') == previous['state']))
        if not allowed or previous['directory'] != state['directory']:
            raise ValueError('Invalid restore transition')
    atomic_json(path, state)


def load(root):
    path = Path(root) / NAME
    if not os.path.lexists(path):
        return None
    try:
        if path.is_symlink() or not path.is_file():
            raise ValueError('Invalid state file')
        data = json.loads(path.read_text(encoding='utf-8'))
        if data['state'] not in (*CANCELLABLE, 'CANCEL_PENDING', 'REPLACE_PENDING', 'RESTORED', 'VERIFIED', 'ROLLBACK_PENDING', 'ROLLED_BACK') or (data['state'] == 'CANCEL_PENDING' and data.get('previous_state') not in CANCELLABLE):
            raise ValueError('Invalid state')
        name = data['directory']
        if not isinstance(name, str) or not name.startswith('restore-prepared-') or Path(name).name != name:
            raise ValueError('Invalid directory')
        return data
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ValueError('Restore recovery required: invalid state') from exc


def assert_idle(root):
    if load(root) is not None:
        raise ValueError('Restore recovery required: active restore')


def digest(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('Invalid restore snapshot')
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def inspect_restore(root):
    """Offline diagnostic only; never clears intent or authorizes commit."""
    root = Path(root).resolve(strict=True)
    data = load(root)
    if data is None:
        return None
    directory = root / data['directory']
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError('Invalid restore directory')
    if data['state'] in ('STAGED', 'COMMIT_PENDING') or (data['state'] == 'CANCEL_PENDING' and data['previous_state'] in ('STAGED', 'COMMIT_PENDING')):
        for name in ('original', 'candidate'):
            if digest(directory / (name + '.sqlite')) != data['sha256'][name]:
                raise ValueError('Restore snapshot hash mismatch')
    return data


def live_fingerprint(path):
    """Conservative byte identity, including durable SQLite sidecars."""
    result = {}
    for suffix in ('', '-wal', '-journal'):
        p = Path(str(path) + suffix)
        if suffix and not os.path.lexists(p):
            result[suffix] = None
            continue
        before = p.lstat()
        value = digest(p)
        after = p.lstat()
        def key(s): return [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns]
        if key(before) != key(after):
            raise ValueError('Live journal changed during fingerprint')
        result[suffix] = [key(after), value]
    return result
