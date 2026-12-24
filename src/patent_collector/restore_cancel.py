"""Offline cancellation only; no live database replacement or deletion."""
import json
import os
from pathlib import Path
from .maintenance import journal_guard
from .restore_state import load, inspect_restore, live_fingerprint, digest, sync_dir, NAME, record, atomic_json, CANCELLABLE
from .restore_preflight import validate_candidate


def cancel_restore(root, *, operation_id=None):
    """Caller must stop external clients. Legacy intents without baseline fail closed."""
    root = Path(root).resolve(strict=True)
    with journal_guard(root, exclusive=True, recovery=True) as check:
        state = load(root)
        from .restore_receipt import match_request
        prior = match_request(root, state, operation_id, 'cancel')
        if prior is not None:
            return prior
        if state is None:
            raise ValueError('No active restore')
        if state['state'] not in (*CANCELLABLE, 'CANCEL_PENDING'):
            raise ValueError('Restore state cannot be cancelled')
        previous = state.get('previous_state', state['state'])
        directory = root / state['directory']
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError('Invalid restore directory')
        live = root / 'mirror-operations.sqlite'
        if 'live' not in state or live_fingerprint(live) != state['live']:
            raise ValueError('Live journal changed or baseline missing')
        validate_candidate(live)
        if previous in ('STAGED', 'COMMIT_PENDING'):
            inspect_restore(root)
        elif previous == 'BACKUP_VERIFIED':
            if digest(directory / 'original.sqlite') != state['sha256']['original']:
                raise ValueError('Restore snapshot hash mismatch')
        for name in ('original.sqlite', 'candidate.sqlite'):
            for suffix in ('-wal', '-journal', '-shm'):
                if os.path.lexists(directory / (name + suffix)):
                    raise ValueError('Unexpected snapshot sidecar')
        check()
        if live_fingerprint(live) != state['live']:
            raise ValueError('Live journal changed')
        receipt = directory / 'cancelled.json'
        if state['state'] != 'CANCEL_PENDING':
            state = dict(state, state='CANCEL_PENDING', previous_state=previous)
            record(root, state)
        payload = dict(state, state='CANCELLED')
        if os.path.lexists(receipt):
            if receipt.is_symlink() or json.loads(receipt.read_text()) != payload:
                raise ValueError('Invalid cancellation receipt')
        else:
            atomic_json(receipt, payload)
        sync_dir(directory)
        check()
        if live_fingerprint(live) != state['live']:
            raise ValueError('Live journal changed')
        # Preserve the original intent by moving it, not deleting it.
        archived = directory / 'cancelled-intent.json'
        if os.path.lexists(archived):
            raise ValueError('Cancellation archive already exists')
        os.rename(root / NAME, archived)
        sync_dir(directory); sync_dir(root)
        return directory
