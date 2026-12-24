"""Historical completion lookup; never authorizes a new database mutation."""
import json
import os
from pathlib import Path
from .restore_state import digest

OUTCOMES = {'restore': ('verified-intent.json', 'VERIFIED'),
            'cancel': ('cancelled-intent.json', 'CANCEL_PENDING'),
            'rollback': ('rolled-back-intent.json', 'ROLLED_BACK')}


def completed(root, operation_id, action):
    if not isinstance(operation_id, str) or not operation_id.startswith('restore-prepared-') or Path(operation_id).name != operation_id or '\\' in operation_id:
        raise ValueError('Invalid restore operation ID')
    directory = root / operation_id
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError('Invalid restore directory')
    filename, expected = OUTCOMES[action]
    def read(path):
        if path.is_symlink() or not path.is_file():
            raise ValueError('Invalid completion receipt')
        return json.loads(path.read_text(encoding='utf-8'))
    if any(os.path.lexists(directory / f) for a, (f, _) in OUTCOMES.items() if a != action):
        raise ValueError('Conflicting completion outcome')
    data = read(directory / filename)
    if data.get('directory') != operation_id or data.get('state') != expected:
        raise ValueError('Invalid completion receipt')
    hashes = data.get('sha256', {})
    required = ('original', 'candidate') if action != 'cancel' or data.get('previous_state') in ('STAGED','COMMIT_PENDING') else ('original',) if data.get('previous_state') == 'BACKUP_VERIFIED' else ()
    if action == 'cancel':
        if data.get('previous_state') not in ('PREPARED','BACKUP_VERIFIED','STAGED','COMMIT_PENDING') or read(directory / 'cancelled.json') != dict(data, state='CANCELLED'):
            raise ValueError('Invalid cancellation receipt')
    for name in required:
        if digest(directory / (name + '.sqlite')) != hashes.get(name):
            raise ValueError('Restore snapshot hash mismatch')
    if action == 'rollback':
        name = data['failed_file']
        if Path(name).name != name or not name.startswith('failed-live-') or digest(directory / name) != data['rollback_baseline'][''][1]:
            raise ValueError('Invalid failed DB archive')
    return directory


def match_request(root, state, operation_id, action):
    if operation_id is None:
        return None
    if state is None:
        return completed(root, operation_id, action)
    if state['directory'] != operation_id:
        raise ValueError('Different active restore operation')
    return None
