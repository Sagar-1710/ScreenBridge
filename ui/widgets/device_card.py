"""Selectable card that shows one phone."""

from PyQt5.QtCore import QSize, Qt
from PyQt5.QtWidgets import (
    QAbstractButton,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QStyle,
    QStyleOption,
    QStylePainter,
    QVBoxLayout,
)

from ui import icons, theme


class DeviceCard(QAbstractButton):
    def __init__(self, name: str = "Phone", meta: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("DeviceCard")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)

        self.icon_label = QLabel()
        self.icon_label.setPixmap(icons.pixmap("phone", theme.color("text2"), 20))
        self.icon_label.setFixedSize(QSize(22, 22))
        layout.addWidget(self.icon_label, 0, Qt.AlignVCenter)

        column = QVBoxLayout()
        column.setSpacing(2)
        self.name_label = QLabel(name)
        self.name_label.setStyleSheet("font-weight: 600; font-size: 13px;")
        self.meta_label = QLabel(meta)
        self.meta_label.setObjectName("Helper")
        column.addWidget(self.name_label)
        column.addWidget(self.meta_label)
        layout.addLayout(column, 1)

        self.check_label = QLabel()
        self.check_label.setPixmap(icons.pixmap("check", theme.color("accent"), 16))
        self.check_label.setVisible(False)
        layout.addWidget(self.check_label, 0, Qt.AlignVCenter)

        for label in (self.icon_label, self.name_label, self.meta_label, self.check_label):
            label.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        self.toggled.connect(self._on_toggled)

    def _on_toggled(self, checked: bool) -> None:
        self.check_label.setVisible(checked)
        color = theme.color("accent") if checked else theme.color("text2")
        self.icon_label.setPixmap(icons.pixmap("phone", color, 20))

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt naming
        return QSize(320, 64)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt naming
        """Let the stylesheet draw the card background."""
        painter = QStylePainter(self)
        option = QStyleOption()
        option.initFrom(self)
        painter.drawPrimitive(QStyle.PE_Widget, option)
        painter.end()

    def set_meta(self, text: str) -> None:
        self.meta_label.setText(text)

    def name(self) -> str:
        return self.name_label.text()

    def set_name(self, text: str) -> None:
        self.name_label.setText(text)
