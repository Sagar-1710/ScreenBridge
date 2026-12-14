"""One SVG icon set, drawn at any size and colour."""

from PyQt5.QtCore import QByteArray, QRectF, Qt
from PyQt5.QtGui import QIcon, QPainter, QPixmap
from PyQt5.QtSvg import QSvgRenderer

# 24 x 24 stroke paths, in the spirit of the Lucide icon set.
PATHS = {
    "plug": ["M9 3v5M15 3v5M6 8h12v4a6 6 0 0 1-12 0zM12 18v3"],
    "wifi": [
        "M2 8.8a16 16 0 0 1 20 0",
        "M5.5 12.4a11 11 0 0 1 13 0",
        "M9 16a6 6 0 0 1 6 0",
        "M12 19.6h.01",
    ],
    "monitor": ["M3 5h18v11H3z", "M8 20h8", "M12 16v4"],
    "sliders": [
        "M4 7h9M17 7h3M4 12h3M11 12h9M4 17h11M19 17h1",
        "M15 4.6v4.8M9 9.6v4.8M17 14.6v4.8",
    ],
    "pointer": ["M6 3l12.5 8.6-5.6 1.5L10.2 20z"],
    "layers": ["M12 3l8.5 4.7L12 12.4 3.5 7.7z", "M3.5 12.3l8.5 4.7 8.5-4.7", "M3.5 16.6l8.5 4.7 8.5-4.7"],
    "terminal": ["M4 4h16v16H4z", "M8 9l3 3-3 3", "M13 15h4"],
    "gear": [
        "M12 3.2v2.4M12 18.4v2.4M3.2 12h2.4M18.4 12h2.4M5.8 5.8l1.7 1.7M16.5 16.5l1.7 1.7M18.2 5.8l-1.7 1.7M7.5 16.5l-1.7 1.7",
        "M12 8.4a3.6 3.6 0 1 0 0 7.2 3.6 3.6 0 0 0 0-7.2z",
    ],
    "refresh": ["M20 11a8 8 0 1 0-2.4 5.7", "M20 5v6h-6"],
    "play": ["M8 5l11 7-11 7z"],
    "stop": ["M7 7h10v10H7z"],
    "camera": ["M4 8h3l2-2h6l2 2h3v11H4z", "M12 9.2a3.4 3.4 0 1 0 0 6.8 3.4 3.4 0 0 0 0-6.8z"],
    "record": ["M12 3.2a8.8 8.8 0 1 0 0 17.6 8.8 8.8 0 0 0 0-17.6z", "M12 8.6a3.4 3.4 0 1 0 0 6.8 3.4 3.4 0 0 0 0-6.8z"],
    "copy": ["M9 9h10v11H9z", "M6 15H5V4h10v1"],
    "trash": ["M4 7h16", "M9.5 7V4h5v3", "M6 7l.9 13h10.2L18 7"],
    "check": ["M5 12.5l4.5 4.5L19 7"],
    "chevron-down": ["M6 9l6 6 6-6"],
    "chevron-up": ["M6 15l6-6 6 6"],
    "folder": ["M3 7h6l2 2h10v10H3z"],
    "info": ["M12 3.2a8.8 8.8 0 1 0 0 17.6 8.8 8.8 0 0 0 0-17.6z", "M12 11v6", "M12 7.6h.01"],
    "phone": ["M7.5 2.5h9v19h-9z", "M10.5 18.5h3"],
    "close": ["M6 6l12 12", "M18 6L6 18"],
    "plus": ["M12 5v14", "M5 12h14"],
    "sun": ["M12 7.6a4.4 4.4 0 1 0 0 8.8 4.4 4.4 0 0 0 0-8.8z",
            "M12 2.6v2M12 19.4v2M2.6 12h2M19.4 12h2M5.5 5.5l1.4 1.4M17.1 17.1l1.4 1.4M18.5 5.5l-1.4 1.4M6.9 17.1l-1.4 1.4"],
    "moon": ["M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"],
    "power": ["M12 3v8", "M7 6.4a7 7 0 1 0 10 0"],
    "grid": ["M4 4h7v7H4z", "M13 4h7v7h-7z", "M4 13h7v7H4z", "M13 13h7v7h-7z"],
    "lock": ["M6 11h12v9H6z", "M9 11V8a3 3 0 0 1 6 0v3"],
    "rotate": ["M4 10a8 8 0 0 1 13.5-4.5", "M20 4v5h-5", "M20 14a8 8 0 0 1-13.5 4.5", "M4 20v-5h5"],
}

FILLED = {"play", "stop"}


def svg_text(name: str, color: str = "#E6E8EE", width: float = 1.7, filled: bool = False) -> str:
    paths = PATHS.get(name) or PATHS["info"]
    fill = color if filled else "none"
    body = "".join(
        f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        for d in paths
    )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        f'width="24" height="24">{body}</svg>'
    )


def pixmap(name: str, color: str, size: int = 18, ratio: float = 2.0) -> QPixmap:
    renderer = QSvgRenderer(QByteArray(svg_text(name, color, filled=name in FILLED).encode()))
    target = QPixmap(int(size * ratio), int(size * ratio))
    target.fill(Qt.transparent)
    painter = QPainter(target)
    painter.setRenderHint(QPainter.Antialiasing, True)
    renderer.render(painter, QRectF(0, 0, target.width(), target.height()))
    painter.end()
    target.setDevicePixelRatio(ratio)
    return target


def icon(name: str, color: str = "#E6E8EE", size: int = 18,
         active_color: str | None = None) -> QIcon:
    """A QIcon that also has a colour for the checked state of a button."""
    result = QIcon()
    result.addPixmap(pixmap(name, color, size), QIcon.Normal, QIcon.Off)
    result.addPixmap(pixmap(name, active_color or color, size), QIcon.Normal, QIcon.On)
    result.addPixmap(pixmap(name, active_color or color, size), QIcon.Active, QIcon.On)
    result.addPixmap(pixmap(name, color, size), QIcon.Active, QIcon.Off)
    return result


def nav_icon(name: str, size: int = 18) -> QIcon:
    from ui import theme

    return icon(name, theme.color("text2"), size, theme.color("accent"))
