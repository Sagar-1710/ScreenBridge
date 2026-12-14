"""ScreenBridge entry point."""

import logging
import logging.handlers
import sys

from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication

from core.paths import APP_NAME, APP_VERSION, data_dir, icon_path
from ui import prefs, theme
from ui.main_window import MainWindow


def setup_logging() -> None:
    log_file = data_dir() / "screenbridge.log"
    handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=512_000, backupCount=2, encoding="utf-8"
    )
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)


def main() -> int:
    setup_logging()
    logging.getLogger(__name__).info("Starting %s %s", APP_NAME, APP_VERSION)

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(APP_NAME)
    if icon_path().is_file():
        app.setWindowIcon(QIcon(str(icon_path())))

    # The stylesheet, palette and fonts come from ui/theme.py.
    theme.apply(app, prefs.load_theme())

    window = MainWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
