"""Independent lease renewal for the serialized workspace worker."""
import threading
from .operations import Operations
from .core import CoreError, ErrorCode

class Heartbeat:
    def __init__(self, root, task, token, seconds, minimum=0):
        self.args = root, minimum
        self.task, self.token, self.seconds = task, token, seconds
        self.stop = threading.Event()
        self.lost = threading.Event()
        self.thread = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        op = None
        try:
            op = Operations(*self.args)
            while not self.stop.wait(self.seconds / 3):
                op.renew(self.task, self.token, self.seconds)
        except Exception:
            self.lost.set()
        finally:
            if op is not None: op.close()

    def __enter__(self):
        self.thread.start()
        return self

    def check(self):
        if self.lost.is_set(): raise CoreError(ErrorCode.RECOVERY)

    def __exit__(self, *exc):
        self.stop.set()
        self.thread.join()
