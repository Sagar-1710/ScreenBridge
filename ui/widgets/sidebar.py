"""Left sidebar navigation."""

from PyQt5.QtCore import QSize, Qt, pyqtSignal
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from core.paths import APP_VERSION, icon_path
from ui import icons, theme

# key, label, icon name
NAV_ITEMS = [
    ("connect", "Connect", "plug"),
    ("display", "Display", "monitor"),
    ("audio_video", "Audio and Video", "sliders"),
    ("control", "Control", "pointer"),
    ("profiles", "Profiles", "layers"),
    ("logs", "Logs", "terminal"),
    ("settings", "Settings", "gear"),
]


class Sidebar(QFrame):
    navigated = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedWidth(208)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 16, 0, 12)
        layout.setSpacing(0)

        # Brand
        brand = QHBoxLayout()
        brand.setContentsMargins(18, 4, 14, 18)
        brand.setSpacing(10)
        logo = QLabel()
        logo.setFixedSize(QSize(26, 26))
        logo.setPixmap(QIcon(str(icon_path())).pixmap(26, 26))
        logo.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        brand.addWidget(logo, 0, Qt.AlignVCenter)

        titles = QVBoxLayout()
        titles.setSpacing(0)
        name = QLabel("ScreenBridge")
        name.setObjectName("BrandName")
        sub = QLabel("Android on your PC")
        sub.setObjectName("BrandSub")
        titles.addWidget(name)
        titles.addWidget(sub)
        brand.addLayout(titles, 1)
        layout.addLayout(brand)

        # Navigation
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self.items: list[QPushButton] = []
        for index, (_key, label, icon_name) in enumerate(NAV_ITEMS):
            button = QPushButton(label)
            button.setObjectName("NavItem")
            button.setCheckable(True)
            button.setCursor(Qt.PointingHandCursor)
            button.setFocusPolicy(Qt.TabFocus)
            button.setIcon(icons.nav_icon(icon_name, 18))
            button.setIconSize(QSize(18, 18))
            # Stored so that a theme change can colour the icon again.
            button.setProperty("iconName", icon_name)
            button.setProperty("iconNav", True)
            button.setProperty("iconPixels", 18)
            button.setMinimumHeight(36)
            self._group.addButton(button, index)
            layout.addWidget(button)
            self.items.append(button)
        self.items[0].setChecked(True)

        layout.addStretch(1)

        footer = QFrame()
        footer.setObjectName("SidebarFooter")
        footer_layout = QVBoxLayout(footer)
        footer_layout.setContentsMargins(18, 12, 16, 0)
        footer_layout.setSpacing(2)
        version = QLabel(f"Version {APP_VERSION}")
        version.setObjectName("Muted")
        footer_layout.addWidget(version)
        layout.addWidget(footer)

        self._group.buttonClicked.connect(self._on_clicked)

    # ------------------------------------------------------------------
    def _on_clicked(self, button) -> None:
        self.navigated.emit(self._group.id(button))

    def current_index(self) -> int:
        for index, button in enumerate(self.items):
            if button.isChecked():
                return index
        return 0

    def set_current(self, index: int) -> None:
        if 0 <= index < len(self.items):
            self.items[index].setChecked(True)

    def item(self, index: int) -> QPushButton:
        return self.items[index]
