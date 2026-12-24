"""Opt-in automatic rollback, restricted to known post-replacement failures."""
from dataclasses import dataclass
from pathlib import Path
from .restore_commit import execute_restore, RestoreVerificationError
from .restore_rollback import rollback_restore

@dataclass(frozen=True)
class RecoveryResult:
    outcome: str
    directory: Path


def restore_with_recovery(root, *, offline_confirmed=False, minimum_free=10*1024**3, operation_id):
    if not operation_id:
        raise ValueError('Explicit operation ID required')
    try:
        directory = execute_restore(root, offline_confirmed=offline_confirmed,
                                    minimum_free=minimum_free, operation_id=operation_id)
    except RestoreVerificationError as exc:
        directory = rollback_restore(root, offline_confirmed=offline_confirmed,
                                     minimum_free=minimum_free, operation_id=exc.operation_id,
                                     _expected_live=exc.baseline)
        return RecoveryResult('ROLLED_BACK', directory)
    return RecoveryResult('VERIFIED', directory)
