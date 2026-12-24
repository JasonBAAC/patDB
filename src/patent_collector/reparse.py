"""Re-parse stored KR documents from their raw bytes, without any API call.

For every collection partition (db/sqlite/KR/<year>.sqlite holding application_document), each
document's raw file is found by its sha256 under raw/<provider>/<operation>/<sha256>.bin, verified,
parsed with the current parser and put back into the store. An unchanged payload is a no-op; a
changed one becomes a new revision (grant preference unchanged, Q4-D) and is published to canonical
(DEC-003). Raw files are only read (DEC-004). Loader-only partitions are never opened for writing.
PROPOSED: job id `reparse`; KR only (USPTO documents are not re-parsed yet).
"""
import re
import sqlite3
from pathlib import Path

from .canonical import publish_current
from .core import CoreError, safe_path, sha256_bytes
from .locking import writer
from .parser import parse_kipris
from .storage import Store

ORDER = "CASE document_type WHEN 'PUBLICATION' THEN 0 ELSE 1 END"


def _collection_partitions(root):
    directory = safe_path(root, 'db/sqlite/KR')
    for path in sorted(directory.glob('*.sqlite')) if directory.exists() else []:
        if not re.fullmatch(r'\d{4}', path.stem): continue
        with sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True) as db:
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='application_document'").fetchone():
                yield int(path.stem)


def _raw(root, digest):
    if not re.fullmatch(r'[0-9a-f]{64}', digest): return None
    for path in sorted(safe_path(root, 'raw').glob(f'*/*/{digest}.bin')):
        data = path.read_bytes()
        if sha256_bytes(data) == digest: return data
    return None


@writer
def reparse_kr(root, minimum=10_000_000_000):
    root = Path(root)
    report = dict(applications=0, documents=0, changed=0, unchanged=0, missing_raw=0, failed=0, errors={})
    for year in list(_collection_partitions(root)):
        store = Store(root, 'KR', year, minimum=minimum)
        try:
            rows = store.db.execute(f'SELECT application_key,raw_sha256 FROM application_document ORDER BY application_key,{ORDER},document_number').fetchall()
            groups = {}
            for key, digest in rows: groups.setdefault(key, []).append(digest)
            for key, digests in groups.items():
                report['applications'] += 1
                before = store.db.execute('SELECT revision FROM document_revision WHERE document_key=? AND is_current=1', (key,)).fetchone()
                try:
                    raws = [_raw(root, d) for d in digests]
                    if any(r is None for r in raws):
                        report['missing_raw'] += 1; report['errors'][key] = 'MISSING_RAW'; continue
                    for raw in raws:
                        store.put(parse_kipris(raw), raw); report['documents'] += 1
                    after = store.db.execute('SELECT revision FROM document_revision WHERE document_key=? AND is_current=1', (key,)).fetchone()
                    publish_current(root, store, key, 'reparse', minimum)
                    report['changed' if after != before else 'unchanged'] += 1
                except (CoreError, ValueError, OSError) as exc:
                    report['failed'] += 1
                    report['errors'][key] = exc.code.name if isinstance(exc, CoreError) else type(exc).__name__
        finally:
            store.close()
    return report
