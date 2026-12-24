"""Cooperative journal maintenance using a separate rollback-mode SQLite lock.
External SQLite clients must still be stopped by the operator.
"""
import sqlite3
import os
import stat
from contextlib import contextmanager
from functools import wraps
from pathlib import Path
from .core import safe_path

@contextmanager
def journal_guard(root, exclusive=False, *, recovery=False):
    if recovery and not exclusive:
        raise ValueError("Recovery requires exclusive lock")
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError('Workspace missing')
    path = root / 'journal-maintenance.sqlite'
    safe_path(root, path.name)
    anchor = root / 'journal-maintenance.anchor'
    safe_path(root, anchor.name)
    def identity(target):
        try:
            info = target.lstat()
        except OSError as exc:
            raise ValueError('Maintenance lock identity changed') from exc
        if not stat.S_ISREG(info.st_mode) or not info.st_ino:
            raise ValueError('Maintenance lock identity changed')
        return info.st_dev, info.st_ino
    marker = root / 'journal-maintenance.initialized'
    safe_path(root, marker.name)
    # Persist intent before creating a new pair. Interrupted bootstrap fails closed.
    if os.path.lexists(marker):
        identity(marker)
        if not os.path.lexists(anchor):
            raise ValueError('Maintenance lock anchor missing after initialization')
    else:
        if os.path.lexists(anchor):
            if identity(path) != identity(anchor):
                raise ValueError('Maintenance lock identity changed')
        elif os.path.lexists(path):
            raise ValueError('Maintenance lock anchor missing; offline migration required')
        try:
            fd = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            raise ValueError('Maintenance lock initialization in progress; retry')
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        if os.name == 'posix':
            fd = os.open(root, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    marker_identity = identity(marker)
    # A hard link pins the original inode across processes. Never recreate
    # a missing primary name while the anchor survives.
    if not os.path.lexists(anchor):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        identity(path)
        try:
            os.link(path, anchor)
        except FileExistsError:
            pass
        except OSError as exc:
            raise ValueError('Maintenance lock anchor unavailable') from exc
    expected = identity(anchor)
    def check():
        if identity(path) != expected or identity(anchor) != expected or identity(marker) != marker_identity:
            raise ValueError('Maintenance lock identity changed')
    check()
    db = sqlite3.connect(path.as_uri() + ('?mode=rw' if exclusive else '?mode=ro'), uri=True, timeout=0)
    try:
        try:
            mode = db.execute('PRAGMA journal_mode').fetchone()[0]
            if mode != 'delete':
                raise ValueError('Maintenance lock requires DELETE journal mode')
            db.execute('BEGIN EXCLUSIVE' if exclusive else 'BEGIN')
            db.execute('SELECT name FROM sqlite_master').fetchall()
        except sqlite3.OperationalError as exc:
            raise ValueError('Journal maintenance lock unavailable') from exc
        check()
        from .restore_state import assert_idle
        if not recovery:
            assert_idle(root)
        yield check
        check()
    finally:
        db.close()

def guarded(fn):
    @wraps(fn)
    def wrapped(root, *args, **kwargs):
        from .restore_state import assert_idle
        assert_idle(root)
        if not safe_path(Path(root), 'mirror-operations.sqlite').is_file():
            return fn(root, *args, **kwargs)
        with journal_guard(root):
            return fn(root, *args, **kwargs)
    return wrapped
