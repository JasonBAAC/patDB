"""Cooperative fencing with an optional ownership transaction at commit."""
from contextvars import ContextVar
from contextlib import contextmanager, nullcontext
_guard = ContextVar('worker_commit_guard', default=None)
_barrier = ContextVar('worker_commit_barrier', default=None)

@contextmanager
def fenced(callback, barrier=None):
    token = _guard.set(callback)
    other = _barrier.set(barrier)
    try:
        yield
    finally:
        _barrier.reset(other)
        _guard.reset(token)

def checkpoint():
    callback = _guard.get()
    if callback is not None:
        callback()

def commit(db):
    checkpoint()
    barrier = _barrier.get()
    with barrier() if barrier else nullcontext():
        db.commit()
