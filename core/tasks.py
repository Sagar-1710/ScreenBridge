"""Small helpers for running blocking adb work off the UI thread."""

import logging
import traceback

from PyQt5.QtCore import QObject, QRunnable, QThreadPool, pyqtSignal

LOG = logging.getLogger(__name__)


class _TaskSignals(QObject):
    done = pyqtSignal(object)
    error = pyqtSignal(str)


class Task(QRunnable):
    def __init__(self, func):
        super().__init__()
        self.func = func
        self.signals = _TaskSignals()

    def run(self):
        try:
            result = self.func()
        except Exception as exc:  # AdbError and anything unexpected
            if not isinstance(exc, Exception):
                raise
            LOG.warning("Task failed: %s", exc)
            LOG.debug("%s", traceback.format_exc())
            self.signals.error.emit(str(exc))
            return
        self.signals.done.emit(result)


def run_async(func, on_done, on_error) -> None:
    task = Task(func)
    task.signals.done.connect(on_done)
    task.signals.error.connect(on_error)
    QThreadPool.globalInstance().start(task)
