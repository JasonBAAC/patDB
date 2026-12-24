"""Cooperative workspace writer lock; SQLite releases it on process exit."""
import sqlite3, threading
from pathlib import Path
from functools import wraps
from .core import safe_path
_local=threading.local()

def writer(fn):
    @wraps(fn)
    def wrapped(root,*args,**kwargs):
        root=Path(root).resolve(); root.mkdir(parents=True,exist_ok=True)
        held=getattr(_local,'held',set())
        if root in held: return fn(root,*args,**kwargs)
        db=sqlite3.connect(safe_path(root,'writer-lock.sqlite'),timeout=0)
        try:
            db.execute('BEGIN EXCLUSIVE')
            _local.held=held|{root}
            try: return fn(root,*args,**kwargs)
            finally: _local.held=held; db.rollback()
        finally: db.close()
    return wrapped
