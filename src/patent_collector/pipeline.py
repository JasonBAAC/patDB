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

