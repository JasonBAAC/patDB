"""Canonical JSON store: append-only compressed JSONL segments (Q31-D, DEC-003, DEC-004).

Confirmed basis: Canonical JSON is the source for independent loading into SQLite3/DuckDB/MongoDB
(Q15-F, DEC-003); physical format is compressed JSONL (Q31-D); canonical data is never deleted (DEC-004);
one record per application (Q3-C, DEC-002); traceability fields (Q120-D); unchanged payloads are skipped (Q139-D).

PROPOSED (no source in the original): gzip compression, one immutable segment per country per append,
directory layout canonical/<COUNTRY>/<sequence>.jsonl.gz, revision lookup by scanning segments.
Appends spanning several countries are not atomic across countries.
"""
import gzip
import json
import re
from pathlib import Path

from .core import atomic_create, require_space, safe_path, sha256_bytes, utc_now
from .locking import writer

TRACE_FIELDS = ('raw_sha256', 'parser_version', 'schema_version', 'job_id')
NUMBER = re.compile(r'[0-9A-Za-z][0-9A-Za-z./-]*')


def _payload_bytes(payload):
    return json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()


def _validate(r):
    if not isinstance(r, dict) or not re.fullmatch('[A-Z]{2}', str(r.get('country', ''))):
        raise ValueError('Invalid country')
    n = r.get('application_number')
    if not isinstance(n, str) or not NUMBER.fullmatch(n) or '..' in n:
        raise ValueError('Invalid application number')
    if not isinstance(r.get('payload'), dict):
        raise ValueError('Payload must be a JSON object')
    raw = r.get('raw_sha256')
    if not isinstance(raw, list) or not raw or not all(isinstance(h, str) and re.fullmatch('[0-9a-f]{64}', h) for h in raw):
        raise ValueError('Invalid raw_sha256')
    for f in TRACE_FIELDS[1:]:
        if not isinstance(r.get(f), str) or not r[f]:
            raise ValueError(f'Missing {f}')


class CanonicalStore:
    def __init__(self, root, minimum=10_000_000_000):
        self.root = Path(root).resolve()
        self.minimum = minimum

    def _dir(self, country):
        return safe_path(self.root, f'canonical/{country}')

    def _segments(self, country):
        d = self._dir(country)
        return sorted(d.glob('*.jsonl.gz')) if d.exists() else []

    def _records(self, country):
        for seg in self._segments(country):
            for line in gzip.decompress(seg.read_bytes()).decode('utf-8').splitlines():
                yield json.loads(line)

    def history(self, country, application_number):
        return [r for r in self._records(country) if r['application_number'] == application_number]

    def latest(self, country, application_number):
        h = self.history(country, application_number)
        return h[-1] if h else None

    def append(self, records):
        records = list(records)
        for r in records:
            _validate(r)
        keys = [(r['country'], r['application_number']) for r in records]
        if len(set(keys)) != len(keys):
            raise ValueError('Duplicate application in batch')

        @writer
        def locked(root):
            written, segments = [], {}
            for r in records:
                prev = self.latest(r['country'], r['application_number'])
                body = _payload_bytes(r['payload'])
                digest = sha256_bytes(body)
                if prev and prev['payload_sha256'] == digest:
                    continue
                line = dict(country=r['country'], application_number=r['application_number'],
                            revision=(prev['revision'] + 1) if prev else 1, payload_sha256=digest,
                            created_at=utc_now().isoformat(), **{f: r[f] for f in TRACE_FIELDS},
                            payload=r['payload'])
                segments.setdefault(r['country'], []).append(line)
                written.append(line)
            blobs = {c: gzip.compress(''.join(json.dumps(l, ensure_ascii=False, sort_keys=True) + '\n' for l in lines).encode(), mtime=0)
                     for c, lines in segments.items()}
            require_space(self.root, self.minimum, sum(len(b) for b in blobs.values()))
            for c, blob in blobs.items():
                atomic_create(self._dir(c) / f'{len(self._segments(c)) + 1:08d}.jsonl.gz', blob, self.minimum)
            return written

        return locked(self.root)


CANONICAL_SCHEMA_VERSION = '1'  # PROPOSED: version of the canonical record layout


def publish_current(root, store, key, job_id, minimum=10_000_000_000):
    """Append the application's current SQLite row to canonical (DEC-003). Idempotent: an unchanged
    payload is skipped by append(). No row yet (e.g. CPC before its document) publishes nothing.
    raw_sha256 = document raw + the current CPC response raw when its cell is in the row (Q120)."""
    from . import __version__
    row = store.db.execute('SELECT raw_sha256,payload FROM document_revision WHERE document_key=? AND is_current=1', (key,)).fetchone()
    if row is None:
        return []
    payload, raws = json.loads(row[1]), [row[0]]
    if payload.get('cpc') is not None:
        cpc = store.db.execute("SELECT raw_sha256 FROM application_dataset WHERE application_key=? AND dataset='application_cpc' AND is_current=1", (key,)).fetchone()
        if cpc and cpc[0] not in raws: raws.append(cpc[0])
    return CanonicalStore(root, minimum).append([dict(country=key[:2], application_number=key, payload=payload, raw_sha256=raws,
                                                      parser_version=__version__, schema_version=CANONICAL_SCHEMA_VERSION, job_id=job_id)])
