"""Offline job runner. Explicit fixture inventory; never calls live APIs."""
from pathlib import Path
from datetime import date
from .locking import writer
from .fencing import fenced, checkpoint
import hashlib, json
from .operations import Operations
from .heartbeat import Heartbeat
from .pipeline import collect
from .parser import parse_uspto
from .core import CoreError, ErrorCode


@writer
def run_job(root, job, files, minimum=10_000_000_000, lease=300):
    op=Operations(root,minimum)
    try:
        row=op.db.execute('SELECT country,start,end FROM jobs WHERE id=?',(job,)).fetchone()
        if not row or row[0]!='US': raise ValueError('Only US XML fixture jobs supported')
        inventory=[]
        for f in files:
            f=Path(f); r=parse_uspto(f.read_bytes(),allow_external_dtd=True)
            day=r['publication_date']
            if r['identifier']['country']!='US' or not day or not row[1]<=day<=row[2]: raise ValueError('Fixture outside job scope')
            inventory.append((f,day,r['raw_sha256']))
        if not inventory: raise ValueError('Empty inventory')
        signature=hashlib.sha256(json.dumps(sorted((day,digest) for _,day,digest in inventory)).encode()).hexdigest()
        op.db.execute('CREATE TABLE IF NOT EXISTS job_inventory(job TEXT PRIMARY KEY, signature TEXT NOT NULL)')
        op.db.execute('INSERT OR IGNORE INTO job_inventory VALUES (?,?)',(job,signature))
        if op.db.execute('SELECT signature FROM job_inventory WHERE job=?',(job,)).fetchone()[0]!=signature: raise ValueError('Inventory changed; create a new job')
        while (task:=op.acquire(job,lease)) is not None:
            tid,start,end,token=task
            try:
                with Heartbeat(root,tid,token,lease,minimum) as heartbeat:
                    def guard():
                        heartbeat.check()
                        op.renew(tid,token,lease)
                    for f,day,digest in inventory:
                        if not start<=day<=end: continue
                        guard()
                        if hashlib.sha256(f.read_bytes()).hexdigest()!=digest: raise ValueError('Fixture changed')
                        with fenced(guard, lambda: op.commit_barrier(tid,token)):
                            result=collect(root,[f],date.fromisoformat(day).year,minimum)
                            checkpoint()
                        if result['failed']: raise CoreError(ErrorCode.RECOVERY)
                    guard()
                op.finish(tid,token,True)
            except Exception:
                # A stale owner must not mark a replacement task failed.
                try: op.finish(tid,token,False)
                except CoreError: raise CoreError(ErrorCode.RECOVERY)
        return {'job':job,'states':op.report(job),'production_enabled':False,'inventory_only':True}
    finally: op.close()
