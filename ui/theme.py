"""Theme: colour tokens, stylesheet and font loading."""

import sys
import tempfile
from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFont, QFontDatabase, QPalette
from PyQt5.QtWidgets import QApplication

from core.paths import resources_dir
from ui import icons

DARK = {
    "bg": "#16181D",
    "sidebar": "#12141A",
    "card": "#1E2128",
    "field": "#191C22",
    "hover": "#262A33",
    "pressed": "#2E333E",
    "border": "#2C313B",
    "border_soft": "#23272F",
    "accent": "#4C8DFF",
    "accent_hover": "#6BA1FF",
    "accent_pressed": "#3B7AE0",
    "accent_soft": "#243248",
    "text": "#E6E8EE",
    "text2": "#9AA1AF",
    "text3": "#6C7381",
    "success": "#3FB950",
    "error": "#F85149",
    "warning": "#D29922",
    "scroll": "#333946",
    "scroll_hover": "#414857",
    "on_accent": "#FFFFFF",
}

LIGHT = {
    "bg": "#F4F5F7",
    "sidebar": "#FFFFFF",
    "card": "#FFFFFF",
    "field": "#F4F5F7",
    "hover": "#EDEFF3",
    "pressed": "#E3E6EC",
    "border": "#DDE1E8",
    "border_soft": "#EAECF1",
    "accent": "#2F6FEA",
    "accent_hover": "#4C86F5",
    "accent_pressed": "#255BC4",
    "accent_soft": "#E3ECFD",
    "text": "#1B1E24",
    "text2": "#5C6472",
    "text3": "#8B929E",
    "success": "#1F883D",
    "error": "#CF222E",
    "warning": "#9A6700",
    "scroll": "#CED3DB",
    "scroll_hover": "#B7BDC8",
    "on_accent": "#FFFFFF",
}

FONT_STACK = '"Segoe UI Variable Text", "Segoe UI", "Inter", sans-serif'
FONT_DISPLAY = '"Segoe UI Variable Display", "Segoe UI", "Inter", sans-serif'

_current = dict(DARK)
_dark = True
_app = None


# ----------------------------------------------------------------------
# Assets the stylesheet points at
# ----------------------------------------------------------------------
def _assets_dir() -> Path:
    folder = Path(tempfile.gettempdir()) / "screenbridge_theme"
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("chevron-down", "chevron-up", "check"):
        target = folder / f"{name}.svg"
        if not target.is_file() or target.stat().st_size == 0:
            target.write_text(icons.svg_text(name, "#9AA1AF"), encoding="utf-8")
    return folder


def _style_path() -> Path:
    """theme.qss next to this file, or inside the built app folder."""
    bundled = getattr(sys, "_MEIPASS", None)
    if bundled:
        candidate = Path(bundled) / "ui" / "theme.qss"
        if candidate.is_file():
            return candidate
    return Path(__file__).resolve().parent / "theme.qss"


def build_stylesheet(dark: bool = True) -> str:
    tokens = dict(DARK if dark else LIGHT)
    tokens["font"] = FONT_STACK
    tokens["font_display"] = FONT_DISPLAY
    assets = _assets_dir().as_posix()
    tokens["chevron_down"] = f"{assets}/chevron-down.svg"
    tokens["chevron_up"] = f"{assets}/chevron-up.svg"
    tokens["check"] = f"{assets}/check.svg"
    template = _style_path().read_text(encoding="utf-8")
    return template % tokens


# ----------------------------------------------------------------------
# Fonts
# ----------------------------------------------------------------------
def load_fonts() -> None:
    """Register the fonts that ship with the app, if there are any."""
    folder = resources_dir() / "fonts"
    if not folder.is_dir():
        return
    for path in sorted(folder.glob("*.ttf")) + sorted(folder.glob("*.otf")):
        QFontDatabase.addApplicationFont(str(path))


def apply(app: QApplication, dark: bool = True) -> None:
    """Set the palette, stylesheet and base font for the whole app."""
    global _app, _current, _dark
    _app, _dark = app, bool(dark)
    _current = dict(DARK if dark else LIGHT)
    load_fonts()
    app.setStyle("Fusion")

    base = QFont("Segoe UI Variable Text")
    if QFontDatabase().families() and "Segoe UI Variable Text" not in QFontDatabase().families():
        base = QFont("Segoe UI")
    base.setPointSize(10)
    app.setFont(base)

    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(_current["bg"]))
    palette.setColor(QPalette.WindowText, QColor(_current["text"]))
    palette.setColor(QPalette.Base, QColor(_current["card"]))
    palette.setColor(QPalette.AlternateBase, QColor(_current["field"]))
    palette.setColor(QPalette.Text, QColor(_current["text"]))
    palette.setColor(QPalette.Button, QColor(_current["card"]))
    palette.setColor(QPalette.ButtonText, QColor(_current["text"]))
    palette.setColor(QPalette.Highlight, QColor(_current["accent"]))
    palette.setColor(QPalette.HighlightedText, QColor(_current["on_accent"]))
    palette.setColor(QPalette.ToolTipBase, QColor(_current["card"]))
    palette.setColor(QPalette.ToolTipText, QColor(_current["text"]))
    palette.setColor(QPalette.PlaceholderText, QColor(_current["text3"]))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(_current["text3"]))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(_current["text3"]))
    palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor(_current["text3"]))
    app.setPalette(palette)
    app.setStyleSheet(build_stylesheet(dark))


def tokens() -> dict:
    return _current


def color(name: str) -> str:
    return _current.get(name, "#000000")


def is_dark() -> bool:
    return _dark


def system_prefers_dark() -> bool:
    """Read the Windows app theme. Default to dark when it cannot be read."""
    try:
        import winreg

        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        )
        value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return int(value) == 0
    except Exception:
        return True


def retint(widget) -> None:
    """Draw the icons again in the colours of the current theme.

    Icons are pixmaps, so a new stylesheet does not change them. No widget
    is rebuilt: the theme change only recolours what is already there.
    """
    from PyQt5.QtWidgets import QAbstractButton

    for button in widget.findChildren(QAbstractButton):
        name = button.property("iconName")
        if not name:
            continue
        size = int(button.property("iconPixels") or 16)
        if button.property("iconNav"):
            button.setIcon(icons.nav_icon(str(name), size))
        else:
            role = str(button.property("iconRole") or "text")
            button.setIcon(icons.icon(str(name), color(role), size))


def repolish(widget) -> None:
    """Re-apply the stylesheet after a dynamic property changed."""
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()
