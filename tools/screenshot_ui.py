"""Render one page of the main window to a PNG file for review."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PyQt5.QtCore import QTimer  # noqa: E402
from PyQt5.QtWidgets import QApplication  # noqa: E402

from ui import prefs, theme  # noqa: E402
from ui.main_window import MainWindow  # noqa: E402


def main() -> int:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/screenbridge_ui.png")
    page_index = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    app = QApplication(sys.argv)
    theme.apply(app, prefs.load_theme())
    window = MainWindow()
    window._go_to(page_index)
    window.show()

    def capture():
        window.grab().save(str(target), "PNG")
        print("wrote", target, target.stat().st_size)
        app.quit()

    QTimer.singleShot(1800, capture)
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
