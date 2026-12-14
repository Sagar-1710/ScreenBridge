"""ScreenBridge entry point."""

import logging
import logging.handlers
import os
import sys
import time
import traceback

from PyQt5.QtCore import QLockFile
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication, QMessageBox

from core.paths import APP_NAME, APP_VERSION, data_dir, icon_path
from ui import prefs, theme
from ui.main_window import MainWindow

LOG = logging.getLogger(__name__)


def _fix_std_streams() -> None:
    """A windowed EXE has no stdout or stderr. Give Python a place to write."""
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")


def setup_logging() -> None:
    log_file = data_dir() / "screenbridge.log"
    handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=512_000, backupCount=2, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)


def crash_file():
    return data_dir() / "crash.log"


def install_exception_hook(app: QApplication | None) -> None:
    """Write an error to crash.log and show a dialog. The app keeps running."""
    state = {"showing": False}

    def hook(exc_type, exc, tb):
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        LOG.error("Uncaught error:\n%s", text)
        try:
            with crash_file().open("a", encoding="utf-8") as handle:
                handle.write(time.strftime("%Y-%m-%d %H:%M:%S\n") + text + "\n")
        except OSError:
            pass
        if app is None or state["showing"]:
            return
        state["showing"] = True
        try:
            QMessageBox.critical(
                None,
                APP_NAME,
                "ScreenBridge hit an error, but it is still running.\n\n"
                f"The details are in:\n{crash_file()}",
            )
        finally:
            state["showing"] = False

    sys.excepthook = hook


def main() -> int:
    _fix_std_streams()
    setup_logging()
    LOG.info("Starting %s %s", APP_NAME, APP_VERSION)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(APP_NAME)
    if icon_path().is_file():
        app.setWindowIcon(QIcon(str(icon_path())))
    install_exception_hook(app)

    # One instance only: a second start would show a second window.
    lock = QLockFile(str(data_dir() / "screenbridge.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(300):
        LOG.info("Another instance is already running.")
        QMessageBox.information(
            None, APP_NAME, "ScreenBridge is already running."
        )
        return 0

    # The stylesheet, palette and fonts come from ui/theme.py.
    theme.apply(app, prefs.load_theme())

    window = MainWindow()
    window.show()
    code = app.exec_()
    lock.unlock()
    return code


if __name__ == "__main__":
    sys.exit(main())
