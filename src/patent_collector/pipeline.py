"""Single-worker offline collection; explicit year, no live endpoints."""
from .fencing import commit, checkpoint
from .locking import writer
import json
from datetime import date, timedelta
from pathlib import Path
from .api import Client, OfflineTransport, Request, Response
from .core import safe_path, require_space, sha256_bytes, CoreError, ErrorCode
from .providers import UsptoFixture
from .storage import Store, application_key
from .recovery import reconcile_assets, prepare_assets
import sqlite3
from . import journal
from .canonical import CANONICAL_SCHEMA_VERSION, publish_current


def split_dates(start: date, end: date, days=31):
    if days<1 or start>end: raise ValueError('Invalid range')
    while start<=end:
        stop=start+timedelta(days=min(days-1,(end-start).days))
        yield start,stop
        if stop==end: break
        start=stop+timedelta(days=1)


@writer
def collect(root, files, year, minimum=10_000_000_000, *, asset_directory=None, replay=False):
    """Local XML fixtures only. Completed content hashes are checkpoints per year."""
    root=Path(root); require_space(root,minimum)
    root.mkdir(parents=True,exist_ok=True)
    db=journal.connect(root)
    try:
        db.execute('CREATE TABLE IF NOT EXISTS task(year INTEGER, digest TEXT, status TEXT, error TEXT, PRIMARY KEY(year,digest))'); commit(db)
        report={'succeeded':0,'skipped':0,'failed':0,'production_enabled':False}
        for file in files:
            file=Path(file); require_space(root,minimum,file.stat().st_size)
            raw=file.read_bytes(); digest=sha256_bytes(raw)
            directory=asset_directory or file.parent
            journal.prepare(root,db,year,digest,raw,directory / file.name,minimum)
            row=db.execute('SELECT status FROM task WHERE year=? AND digest=?',(year,digest)).fetchone()
            try:
                if row and row[0]=='SUCCEEDED':
                    record=UsptoFixture().parse(raw)
                    store=Store(root,record['identifier']['country'],year,minimum=minimum)
                    try:
                        key=application_key(record)
                        rev=store.db.execute('SELECT revision FROM document_revision WHERE document_key=? AND raw_sha256=? ORDER BY revision DESC',(key,digest)).fetchone()
                        if rev:
                            from .recovery import write_assets
                            rows=journal.asset_rows(root,db,year,digest,store,record,directory,minimum,replay)
                            try:
                                write_assets(store,record,rev[0],rows)
                                commit(store.db)
                            except BaseException:
                                store.db.rollback(); raise
                            publish_current(root,store,key,f'collect:{year}',minimum)
                            journal.stage(db,year,digest,"COMPLETED")
                            report['skipped']+=1; continue
                    finally: store.close()
            except (CoreError, ValueError, sqlite3.Error, OSError) as exc:
                db.execute('UPDATE task SET status=?,error=? WHERE year=? AND digest=?',('FAILED',type(exc).__name__,year,digest)); commit(db)
                report['failed']+=1; continue
            db.execute('INSERT OR REPLACE INTO task VALUES (?,?,?,NULL)',(year,digest,'RUNNING')); commit(db)
            try:
                client=Client(OfflineTransport([Response(200,raw)]),root,minimum=minimum)
                body=client.send(Request('USPTO','fixture_xml','GET',''))
                record=UsptoFixture().parse(body)
                store=Store(root,record['identifier']['country'],year,minimum=minimum)
                try:
                    rows=journal.asset_rows(root,db,year,digest,store,record,directory,minimum,replay)
                    journal.stage(db,year,digest,"BLOB_READY")
                    key=application_key(record)
                    existing=store.db.execute("SELECT revision FROM document_revision WHERE document_key=? AND raw_sha256=? ORDER BY revision DESC",(key,digest)).fetchone()
                    if existing:
                        from .recovery import write_assets
                        try:
                            write_assets(store,record,existing[0],rows)
                            commit(store.db)
                        except BaseException:
                            store.db.rollback(); raise
                    else: store.put(record,body,asset_rows=rows)
                    journal.stage(db,year,digest,"DB_COMMITTED")
                    publish_current(root,store,key,f'collect:{year}',minimum)
                finally: store.close()
                status,error='SUCCEEDED',None; report['succeeded']+=1
            except (CoreError,ValueError,sqlite3.Error,OSError) as exc:
                status,error='FAILED',exc.code.name if isinstance(exc,CoreError) else type(exc).__name__; report['failed']+=1
            db.execute('UPDATE task SET status=?,error=? WHERE year=? AND digest=?',(status,error,year,digest)); commit(db)
            if status=='SUCCEEDED': journal.stage(db,year,digest,'COMPLETED')
        return report
    finally: db.close()


@writer
def sync_partition(root,country,year,minimum=10_000_000_000):
    """Replay immutable SQLite revisions in order; DuckDB event and row atomic."""
    from .mirror_assets import DDL
    from .core import safe_path
    if not safe_path(root,f"db/sqlite/{country}/{year}.sqlite").is_file(): raise ValueError("Missing source partition")
    source=Store(root,country,year,minimum=minimum)
    try:
        from .operation_journal import fingerprint, tracked
        from .mirror_assets import QUERY
        def source_hash():
            parts = [fingerprint(source.db, 'SELECT document_key,revision,raw_sha256,payload,CAST(is_current AS INTEGER) FROM document_revision ORDER BY document_key,revision', (3,)), fingerprint(source.db, 'SELECT document_key,revision FROM outbox ORDER BY document_key,revision')]
            if source.db.execute("SELECT name FROM sqlite_master WHERE name='document_asset'").fetchone():
                parts.append(fingerprint(source.db, QUERY, (3,)))
            return sha256_bytes(json.dumps(parts).encode())
        before = source_hash()
        with tracked(root,country,year,before) as (op, ident):
            from .revision_recovery import RevisionJournal
            from .stream_reconcile import stream, assert_equal, missing_ordered, verify_manifest
            revisions = RevisionJournal(op.db, ident)
            dest=Store(root,country,year,'duckdb',minimum)
            try:
                dest.db.execute('CREATE TABLE IF NOT EXISTS applied_events(document_key VARCHAR, revision INTEGER, PRIMARY KEY(document_key,revision))'); commit(dest.db)
                revision_query = 'SELECT r.document_key,r.revision,r.raw_sha256,r.payload FROM document_revision r JOIN outbox o ON r.document_key=o.document_key AND r.revision=o.revision ORDER BY r.document_key,r.revision'
                has_assets = bool(source.db.execute("SELECT name FROM sqlite_master WHERE name='document_asset'").fetchone())
                def source_rows():
                    return stream(source.db, QUERY) if has_assets else iter(())
                def revision_assets(key, rev):
                    return source.db.execute(QUERY.replace(' ORDER BY', ' WHERE document_key=? AND revision=? ORDER BY'), (key,rev)).fetchall() if has_assets else []
                evidence = sqlite3.connect(safe_path(root,'collection.sqlite').resolve().as_uri()+'?mode=ro', uri=True)
                def verify_all():
                    for key,rev,digest,payload in stream(source.db,revision_query):
                        verify_manifest(root,evidence,year,digest,payload,revision_assets(key,rev))
                try:
                    verify_all()
                finally:
                    evidence.close()
                dest.db.execute(DDL); commit(dest.db)
                for _ in missing_ordered(source_rows(),stream(dest.db,QUERY)):
                    pass
                count=0
                for key,rev,digest,payload in stream(source.db,revision_query):
                    require_space(dest.path.parent,minimum,len(payload.encode()))
                    revisions.prepare(key,rev)
                    dest.db.execute('BEGIN TRANSACTION')
                    try:
                        existing=dest.db.execute('SELECT raw_sha256,payload FROM document_revision WHERE document_key=? AND revision=?',[key,rev]).fetchone()
                        if existing and existing!=(digest,payload): raise CoreError(ErrorCode.SYNC)
                        if not existing:
                            dest.db.execute('UPDATE document_revision SET is_current=false WHERE document_key=?',[key])
                            dest.db.execute('INSERT INTO document_revision VALUES (?,?,?,?,true)',[key,rev,digest,payload]); count+=1
                        for asset in revision_assets(key,rev):
                            if not dest.db.execute("SELECT 1 FROM document_asset WHERE document_key=? AND revision=? AND ordinal=?",asset[:3]).fetchone():
                                require_space(dest.path.parent,minimum,len(asset[3].encode()))
                                dest.db.execute('INSERT INTO document_asset VALUES (?,?,?,?)',asset)
                        dest.db.execute('INSERT INTO applied_events VALUES (?,?) ON CONFLICT DO NOTHING',[key,rev]); commit(dest.db)
                    except Exception: dest.db.rollback(); raise
                    revisions.committed(key,rev)
                query='SELECT * FROM document_revision ORDER BY document_key,revision'
                assert_equal(stream(source.db,query),stream(dest.db,query))
                if next(missing_ordered(source_rows(),stream(dest.db,QUERY)),None) is not None: raise CoreError(ErrorCode.SYNC)
                assert_equal(stream(source.db,'SELECT document_key,revision FROM outbox ORDER BY document_key,revision'),stream(dest.db,'SELECT document_key,revision FROM applied_events ORDER BY document_key,revision'))
                evidence = sqlite3.connect(safe_path(root,'collection.sqlite').resolve().as_uri()+'?mode=ro', uri=True)
                try:
                    verify_all()
                finally:
                    evidence.close()
                if source_hash()!=before: raise CoreError(ErrorCode.SYNC)
                return count
            finally: dest.close()
    finally: source.close()
