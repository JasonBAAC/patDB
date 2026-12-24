"""Commit intent and experimental offline restore execution."""
import os
from pathlib import Path
from .maintenance import journal_guard
from .restore_state import load, inspect_restore, live_fingerprint, record
from .restore_preflight import validate_candidate
from .restore_staging import _schema


def prepare_commit(root):
    root = Path(root).resolve(strict=True)
    with journal_guard(root, exclusive=True, recovery=True) as check:
        state = load(root)
        if state is None or state['state'] not in ('STAGED', 'COMMIT_PENDING'):
            raise ValueError('Restore is not staged')
        live = root / 'mirror-operations.sqlite'
        directory = root / state['directory']
        inspect_restore(root)
        paths = [live, directory / 'original.sqlite', directory / 'candidate.sqlite']
        for path in paths:
            if any(os.path.lexists(str(path)+suffix) for suffix in ('-wal','-shm','-journal')):
                raise ValueError('Unexpected restore sidecar')
            validate_candidate(path)
            if _schema(path) != _schema(live):
                raise ValueError('Restore schema mismatch')
        if live_fingerprint(live) != state.get('live'):
            raise ValueError('Live journal changed or baseline missing')
        inspect_restore(root)
        check()
        if state['state'] == 'STAGED':
            record(root, dict(state, state='COMMIT_PENDING'))
        return directory


class RestoreVerificationError(ValueError):
    """Post-replacement validation failed with known live identity."""


def execute_restore(root, *, offline_confirmed=False, minimum_free=10*1024**3, operation_id=None):
    """Experimental offline execution. Resume only from a verified durable intent."""
    import shutil
    import tempfile
    import sqlite3
    from contextlib import closing
    from uuid import uuid4
    from .core import require_space
    from .restore_state import digest, sync_dir, NAME
    from .page_generation import token
    if not offline_confirmed:
        raise ValueError('Explicit offline confirmation required')
    root = Path(root).resolve(strict=True)
    live = root / 'mirror-operations.sqlite'
    with journal_guard(root, exclusive=True, recovery=True) as check:
        state = load(root)
        from .restore_receipt import match_request
        prior = match_request(root, state, operation_id, 'restore')
        if prior is not None:
            return prior
        if state is None or state['state'] not in ('COMMIT_PENDING','REPLACE_PENDING','RESTORED','VERIFIED'):
            raise ValueError('Restore is not commit pending')
        directory = root / state['directory']
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError('Invalid restore directory')
        original, candidate = (directory / n for n in ('original.sqlite','candidate.sqlite'))
        def clean(path):
            if any(os.path.lexists(str(path)+s) for s in ('-wal','-shm','-journal')):
                raise ValueError('Unexpected restore sidecar')
        for name, path in [('original',original),('candidate',candidate)]:
            clean(path)
            if digest(path) != state['sha256'][name]:
                raise ValueError('Restore snapshot hash mismatch')
            validate_candidate(path)
        clean(live)
        if state['state'] == 'COMMIT_PENDING':
            if live_fingerprint(live) != state['live']:
                raise ValueError('Live journal changed')
            validate_candidate(live)
            if _schema(live) != _schema(candidate) or _schema(original) != _schema(candidate):
                raise ValueError('Restore schema mismatch')
            require_space(root, minimum_free, candidate.stat().st_size * 2)
            fd, name = tempfile.mkstemp(prefix='replacement-', suffix='.sqlite', dir=directory)
            os.close(fd)
            replacement = Path(name)
            shutil.copyfile(candidate, replacement)
            if digest(replacement) != state['sha256']['candidate']:
                raise ValueError('Restore snapshot hash mismatch')
            with closing(sqlite3.connect(replacement)) as db:
                db.execute('PRAGMA journal_mode=DELETE')
                with db:
                    for table in validate_candidate(candidate):
                        if token(db, table) is None:
                            raise ValueError('Invalid generation')
                        db.execute('UPDATE page_generation SET epoch=?,generation=0 WHERE name=?',(uuid4().hex,table))
            validate_candidate(replacement)
            clean(replacement)
            with replacement.open('rb') as f: os.fsync(f.fileno())
            sync_dir(directory)
            state = dict(state, state='REPLACE_PENDING', replacement=replacement.name, replacement_sha256=digest(replacement))
            check()
            record(root,state)
        if state['state'] == 'REPLACE_PENDING':
            name = state['replacement']
            if Path(name).name != name or not name.startswith('replacement-'):
                raise ValueError('Invalid replacement path')
            replacement = directory / name
            if os.path.lexists(replacement):
                clean(replacement)
                if digest(replacement) != state['replacement_sha256'] or live_fingerprint(live) != state['live']:
                    raise ValueError('Replacement or live journal changed')
                check(); clean(live)
                os.replace(replacement,live)
            elif digest(live) != state['replacement_sha256']:
                raise ValueError('Replacement outcome unknown')
            sync_dir(directory); sync_dir(root)
            state = dict(state,state='RESTORED'); record(root,state)
        clean(live)
        if digest(live) != state['replacement_sha256']:
            raise ValueError('Restored journal changed')
        try:
            validate_candidate(live)
            if _schema(live) != _schema(candidate):
                raise ValueError('Restore schema mismatch')
        except (ValueError, sqlite3.DatabaseError) as exc:
            check()
            error = RestoreVerificationError('Post-replacement verification failed')
            error.operation_id = state['directory']
            error.baseline = live_fingerprint(live)
            if error.baseline[''][1] != state['replacement_sha256']:
                raise ValueError('Restored journal changed') from exc
            raise error from exc
        check()
        if state['state'] == 'RESTORED':
            state = dict(state,state='VERIFIED'); record(root,state)
        archive = directory / 'verified-intent.json'
        if os.path.lexists(archive):
            raise ValueError('Restore archive already exists')
        os.rename(root / NAME, archive)
        sync_dir(directory); sync_dir(root)
        return directory
