"""Explicit offline rollback of an active, possibly failed restore."""
import os
import shutil
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from uuid import uuid4
from .maintenance import journal_guard
from .restore_state import load, record, digest, sync_dir, NAME, live_fingerprint
from .restore_preflight import validate_candidate
from .restore_staging import _schema
from .core import require_space


def clean(path):
    if any(os.path.lexists(str(path)+s) for s in ('-wal','-shm','-journal')):
        raise ValueError('Unexpected rollback sidecar')


def rollback_restore(root, *, offline_confirmed=False, minimum_free=10*1024**3, operation_id=None, _expected_live=None):
    if not offline_confirmed:
        raise ValueError('Explicit offline confirmation required')
    root = Path(root).resolve(strict=True)
    live = root / 'mirror-operations.sqlite'
    with journal_guard(root, exclusive=True, recovery=True) as check:
        state = load(root)
        from .restore_receipt import match_request
        prior = match_request(root, state, operation_id, 'rollback')
        if prior is not None:
            return prior
        if state is None or state['state'] not in ('REPLACE_PENDING','RESTORED','VERIFIED','ROLLBACK_PENDING','ROLLED_BACK'):
            raise ValueError('Restore is not rollback eligible')
        if _expected_live is not None:
            if state['state'] not in ('RESTORED', 'VERIFIED') or live_fingerprint(live) != _expected_live or _expected_live[''][1] != state.get('replacement_sha256'):
                raise ValueError('Automatic rollback baseline changed')
        directory = root / state['directory']
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError('Invalid restore directory')
        original = directory / 'original.sqlite'
        clean(original); clean(live)
        if digest(original) != state['sha256']['original']:
            raise ValueError('Original snapshot hash mismatch')
        tables = validate_candidate(original)
        if state['state'] not in ('ROLLBACK_PENDING','ROLLED_BACK'):
            baseline = live_fingerprint(live)
            require_space(root, minimum_free, live.stat().st_size + original.stat().st_size*2)
            def copy(source, prefix):
                fd, name = tempfile.mkstemp(prefix=prefix, suffix='.sqlite', dir=directory)
                os.close(fd)
                path = Path(name)
                shutil.copyfile(source,path)
                with path.open('rb') as f: os.fsync(f.fileno())
                return path
            failed = copy(live,'failed-live-')
            if digest(failed) != baseline[''][1]:
                raise ValueError('Live journal changed')
            replacement = copy(original,'rollback-')
            if digest(replacement) != state['sha256']['original']:
                raise ValueError('Original snapshot hash mismatch')
            with closing(sqlite3.connect(replacement)) as db:
                db.execute('PRAGMA journal_mode=DELETE')
                with db:
                    for table in tables:
                        db.execute('UPDATE page_generation SET epoch=?,generation=0 WHERE name=?',(uuid4().hex,table))
            validate_candidate(replacement); clean(replacement)
            with replacement.open('rb') as f: os.fsync(f.fileno())
            sync_dir(directory)
            state = dict(state,state='ROLLBACK_PENDING',rollback_file=replacement.name,rollback_sha256=digest(replacement),failed_file=failed.name,rollback_baseline=baseline)
            check(); record(root,state)
        def local(key,prefix):
            name = state[key]
            if Path(name).name != name or not name.startswith(prefix):
                raise ValueError('Invalid rollback path')
            return directory / name
        failed = local('failed_file','failed-live-')
        if digest(failed) != state['rollback_baseline'][''][1]:
            raise ValueError('Failed DB archive changed')
        replacement = local('rollback_file','rollback-')
        if state['state'] == 'ROLLBACK_PENDING':
            if os.path.lexists(replacement):
                clean(replacement)
                if digest(replacement) != state['rollback_sha256'] or live_fingerprint(live) != state['rollback_baseline']:
                    raise ValueError('Rollback or live journal changed')
                check(); clean(live)
                os.replace(replacement,live)
            elif digest(live) != state['rollback_sha256']:
                raise ValueError('Rollback outcome unknown')
            sync_dir(directory); sync_dir(root)
            state = dict(state,state='ROLLED_BACK'); record(root,state)
        clean(live)
        if digest(live) != state['rollback_sha256'] or _schema(live) != _schema(original):
            raise ValueError('Rollback verification failed')
        validate_candidate(live); check()
        archive = directory / 'rolled-back-intent.json'
        if os.path.lexists(archive):
            raise ValueError('Rollback archive already exists')
        os.rename(root / NAME,archive)
        sync_dir(directory); sync_dir(root)
        return directory
