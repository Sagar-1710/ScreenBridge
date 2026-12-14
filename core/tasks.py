"""Small helpers for running blocking adb work off the UI thread."""

import logging
import traceback

from PyQt5.QtCore import QObject, QRunnable, QThreadPool, pyqtSignal

LOG = logging.getLogger(__name__)

# Keep every running task alive until it has reported. Without this the
# signals object can be freed while the worker still uses it.
_ACTIVE: set = set()


class _TaskSignals(QObject):
    done = pyqtSignal(object)
    error = pyqtSignal(str)


class Task(QRunnable):
    def __init__(self, func):
        super().__init__()
        self.func = func
        self.signals = _TaskSignals()
        self.setAutoDelete(True)

    def run(self):
        try:
            result = self.func()
        except Exception as exc:  # AdbError and anything unexpected
            LOG.warning("Task failed: %s", exc)
            LOG.debug("%s", traceback.format_exc())
            try:
                self.signals.error.emit(str(exc))
            finally:
                _ACTIVE.discard(self)
            return
        try:
            self.signals.done.emit(result)
        finally:
            _ACTIVE.discard(self)


def run_async(func, on_done, on_error) -> None:
    """Run func in the thread pool. The callbacks run on the UI thread."""
    task = Task(func)
    task.signals.done.connect(on_done)
    task.signals.error.connect(on_error)
    _ACTIVE.add(task)
    QThreadPool.globalInstance().start(task)
