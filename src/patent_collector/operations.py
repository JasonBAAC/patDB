"""Offline operational primitives. No live transport is enabled."""
from contextlib import contextmanager
import sqlite3, re, time, uuid, zipfile, stat
from pathlib import Path
from datetime import date
from .pipeline import split_dates
from .core import safe_path, require_space, CoreError, ErrorCode, atomic_create, sha256_bytes

class Operations:
    def __init__(self, root, minimum=10_000_000_000):
        root=Path(root); require_space(root,minimum); root.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(safe_path(root,'operations.sqlite'), isolation_level=None)
        self.db.executescript('''CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, country TEXT, start TEXT, end TEXT);
        CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, job TEXT REFERENCES jobs(id), start TEXT, end TEXT, state TEXT DEFAULT 'PENDING', token TEXT, expires REAL, attempts INTEGER DEFAULT 0, error TEXT);
        CREATE TABLE IF NOT EXISTS quota(scope TEXT, ts REAL);
        CREATE INDEX IF NOT EXISTS quota_time ON quota(scope,ts);''')
    def close(self): self.db.close()
    def plan(self,country,start,end,days=7):
        if not re.fullmatch('[A-Z]{2}',country): raise ValueError('Invalid country')
        ranges=list(split_dates(start,end,days)); job=uuid.uuid4().hex
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute('INSERT INTO jobs VALUES (?,?,?,?)',(job,country,start.isoformat(),end.isoformat()))
            self.db.executemany('INSERT INTO tasks(job,start,end) VALUES (?,?,?)',[(job,a.isoformat(),b.isoformat()) for a,b in ranges]); self.db.commit()
        except Exception: self.db.rollback(); raise
        return job
    def acquire(self,job,seconds=300):
        if seconds<=0: raise ValueError('Invalid lease')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            now=time.time()
            row=self.db.execute("SELECT id,start,end,attempts FROM tasks WHERE job=? AND (state='PENDING' OR (state='RUNNING' AND expires<=?)) ORDER BY id LIMIT 1",(job,now)).fetchone()
            if row:
                token=f"{row[3]+1}:{uuid.uuid4().hex}"
                self.db.execute("UPDATE tasks SET state='RUNNING',token=?,expires=?,attempts=attempts+1 WHERE id=?",(token,now+seconds,row[0]))
            self.db.commit(); return (*row[:3],token) if row else None
        except Exception: self.db.rollback(); raise
    def renew(self,task,token,seconds=300):
        if seconds<=0: raise ValueError('Invalid lease')
        now=time.time()
        if self.db.execute("UPDATE tasks SET expires=? WHERE id=? AND token=? AND state='RUNNING' AND expires>?",(now+seconds,task,token,now)).rowcount!=1: raise CoreError(ErrorCode.RECOVERY)
    @contextmanager
    def commit_barrier(self,task,token):
        """Prevent ownership transfer during a protected destination commit."""
        self.db.execute('BEGIN IMMEDIATE')
        try:
            if not self.db.execute("SELECT 1 FROM tasks WHERE id=? AND token=? AND state='RUNNING' AND expires>?",(task,token,time.time())).fetchone():
                raise CoreError(ErrorCode.RECOVERY)
            yield
        finally:
            self.db.rollback()
    def finish(self,task,token,success,error=None):
        if self.db.execute("UPDATE tasks SET state=?,error=?,token=NULL,expires=NULL WHERE id=? AND token=? AND state='RUNNING' AND expires>?",('SUCCEEDED' if success else 'FAILED',None if success else 'TASK_FAILED',task,token,time.time())).rowcount!=1: raise CoreError(ErrorCode.RECOVERY)
    def retry(self,job):
        return self.db.execute("UPDATE tasks SET state='PENDING',error=NULL WHERE job=? AND state='FAILED'",(job,)).rowcount
    def report(self,job):
        if not self.db.execute('SELECT 1 FROM jobs WHERE id=?',(job,)).fetchone(): raise ValueError('Unknown job')
        return dict(self.db.execute('SELECT state,count(*) FROM tasks WHERE job=? GROUP BY state',(job,)))

class PersistentQuota:
    """Conservative rolling seven-day local budget, shared by document calls."""
    def __init__(self,operations,limit=1200000):
        if limit<1: raise ValueError('Invalid quota')
        self.db=operations.db; self.limit=limit
    def consume(self):
        now=time.time(); scope='USPTO_DOCUMENTS'
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute('DELETE FROM quota WHERE scope=? AND ts<=?',(scope,now-604800))
            if self.db.execute('SELECT count(*) FROM quota WHERE scope=?',(scope,)).fetchone()[0]>=self.limit: raise CoreError(ErrorCode.QUOTA)
            self.db.execute('INSERT INTO quota VALUES (?,?)',(scope,now)); self.db.commit()
        except Exception: self.db.rollback(); raise

def import_assets(root,archive,minimum=10_000_000_000,max_bytes=100_000_000,max_entries=10000,max_ratio=1000):
    """Validate all members, then store bounded regular files by content hash."""
    result=[]
    with zipfile.ZipFile(archive) as z:
        entries=z.infolist()
        if len(entries)>max_entries or sum(i.file_size for i in entries)>max_bytes: raise ValueError('Archive limit')
        names=set()
        for i in entries:
            if i.file_size > max_ratio * max(1,i.compress_size): raise ValueError("Compression ratio limit")
            safe_path(Path(root),i.filename)
            mode=stat.S_IFMT(i.external_attr>>16)
            if i.filename.casefold() in names or mode not in (0,stat.S_IFREG,stat.S_IFDIR) or i.flag_bits&1: raise ValueError('Unsafe archive')
            names.add(i.filename.casefold())
        require_space(Path(root),minimum,sum(i.file_size for i in entries))
        for i in entries:
            if i.is_dir(): continue
            with z.open(i) as f: data=f.read(i.file_size+1)
            if len(data)!=i.file_size: raise ValueError('Size mismatch')
            digest=sha256_bytes(data); rel='assets/sha256/'+digest
            path=safe_path(Path(root),rel)
            try: atomic_create(path,data,minimum)
            except FileExistsError:
                if sha256_bytes(path.read_bytes())!=digest: raise ValueError('Corrupt asset')
            result.append(dict(source_name=i.filename,relative_path=rel,sha256=digest))
    return result
