"""Offline partition audit and replay from explicitly supplied source files."""
import json
from pathlib import Path
from .core import safe_path, sha256_file
from .storage import Store
from .recovery import reconcile_assets


def audit_partition(root, country, year, minimum=10_000_000_000):
    store = Store(root, country, year, minimum=minimum)
    try:
        db = store.db
        exists = db.execute("SELECT 1 FROM sqlite_master WHERE name='document_asset'").fetchone()
        issues = []
        relations = []
        for key, rev, payload in db.execute('SELECT document_key,revision,payload FROM document_revision ORDER BY document_key,revision'):
            record = json.loads(payload)
            ref = record.get('application_reference', {})
            if ref.get('doc-number'):
                relations.append(dict(document_key=key, revision=rev, application_country=ref.get('country'), application_number=ref['doc-number']))
            expected = [(a['tag'], k, a['attributes'][k]) for a in record.get('assets', []) for k in ('file','cdx-file','mol-file') if a['attributes'].get(k)]
            rows = dict(db.execute('SELECT ordinal,payload FROM document_asset WHERE document_key=? AND revision=?',(key,rev))) if exists else {}
            for ordinal, identity in enumerate(expected):
                reason = None
                if ordinal not in rows: reason = 'UNINDEXED'
                else:
                    row = json.loads(rows[ordinal])
                    if tuple(row.get(k) for k in ('tag','attribute','source_name')) != identity: reason = 'REFERENCE_MISMATCH'
                    elif row.get('status') != 'PRESENT': reason = 'MISSING'
                    else:
                        try:
                            path = safe_path(Path(root),row['relative_path'])
                            if not path.is_file(): reason = 'BLOB_MISSING'
                            elif sha256_file(path)!=row['sha256']: reason = 'BLOB_CORRUPT'
                        except (ValueError, OSError, TypeError): reason = 'INVALID_PATH'
                if reason: issues.append(dict(document_key=key,revision=rev,ordinal=ordinal,reason=reason))
            for ordinal in sorted(set(rows)-set(range(len(expected)))):
                issues.append(dict(document_key=key,revision=rev,ordinal=ordinal,reason='EXTRA_REFERENCE'))
        return {'issues':issues,'application_relations':relations,'production_enabled':False}
    finally: store.close()


def replay_revision(root,country,year,document_key,revision,source,minimum=10_000_000_000):
    store=Store(root,country,year,minimum=minimum)
    try:
        row=store.db.execute('SELECT raw_sha256,payload FROM document_revision WHERE document_key=? AND revision=?',(document_key,revision)).fetchone()
        if not row or sha256_file(Path(source))!=row[0]: raise ValueError('Source revision mismatch')
        return reconcile_assets(store,json.loads(row[1]),revision,Path(source).parent)
    finally: store.close()
