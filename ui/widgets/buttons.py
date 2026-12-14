"""Button helpers with the app's three button styles."""

from PyQt5.QtCore import QSize, Qt
from PyQt5.QtWidgets import QPushButton

from ui import icons, theme


def _with_icon(button: QPushButton, name: str, color: str | None = None,
               role: str = "text") -> QPushButton:
    color = color or theme.color(role)
    button.setIcon(icons.icon(name, color, 16))
    button.setIconSize(QSize(16, 16))
    # Stored so that a theme change can colour the icon again.
    button.setProperty("iconName", name)
    button.setProperty("iconRole", role)
    button.setProperty("iconPixels", 16)
    return button


def primary_button(text: str, icon_name: str = "", tooltip: str = "") -> QPushButton:
    button = QPushButton(text)
    button.setObjectName("Primary")
    button.setCursor(Qt.PointingHandCursor)
    if icon_name:
        _with_icon(button, icon_name, theme.color("on_accent"), "on_accent")
    if tooltip:
        button.setToolTip(tooltip)
    return button


def secondary_button(text: str, icon_name: str = "", tooltip: str = "") -> QPushButton:
    button = QPushButton(text)
    button.setCursor(Qt.PointingHandCursor)
    if icon_name:
        _with_icon(button, icon_name)
    if tooltip:
        button.setToolTip(tooltip)
    return button


def danger_button(text: str, icon_name: str = "", tooltip: str = "") -> QPushButton:
    button = secondary_button(text, icon_name, tooltip)
    button.setObjectName("Danger")
    return button


def icon_button(icon_name: str, tooltip: str = "", color: str | None = None) -> QPushButton:
    button = QPushButton()
    button.setObjectName("IconButton")
    button.setCursor(Qt.PointingHandCursor)
    button.setIcon(icons.icon(icon_name, color or theme.color("text2"), 17))
    button.setIconSize(QSize(17, 17))
    button.setProperty("iconName", icon_name)
    button.setProperty("iconRole", "text2")
    button.setProperty("iconPixels", 17)
    button.setFixedSize(34, 34)
    if tooltip:
        button.setToolTip(tooltip)
    return button


def ghost_button(text: str, icon_name: str = "", tooltip: str = "") -> QPushButton:
    button = QPushButton(text)
    button.setObjectName("Ghost")
    button.setCursor(Qt.PointingHandCursor)
    if icon_name:
        _with_icon(button, icon_name, theme.color("text2"), "text2")
    if tooltip:
        button.setToolTip(tooltip)
    return button
