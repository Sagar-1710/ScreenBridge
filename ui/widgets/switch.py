"""Toggle switch that replaces the check boxes."""

from PyQt5.QtCore import QEasingCurve, QPropertyAnimation, QRectF, QSize, Qt, pyqtProperty, pyqtSignal
from PyQt5.QtGui import QColor, QPainter
from PyQt5.QtWidgets import QAbstractButton, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ui import theme


class ToggleSwitch(QAbstractButton):
    """A small sliding switch. Width 42 px, height 24 px."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Switch")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(42, 24)
        self.setFocusPolicy(Qt.StrongFocus)
        self._offset = 0.0
        self._anim = QPropertyAnimation(self, b"offset", self)
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self.toggled.connect(self._animate)

    # -- animated knob position ---------------------------------------
    @pyqtProperty(float)
    def offset(self) -> float:
        return self._offset

    @offset.setter
    def offset(self, value: float) -> None:
        self._offset = max(0.0, min(1.0, float(value)))
        self.update()

    def _animate(self, checked: bool) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._offset)
        self._anim.setEndValue(1.0 if checked else 0.0)
        self._anim.start()

    def setChecked(self, checked: bool) -> None:  # noqa: N802 - Qt naming
        super().setChecked(checked)
        self._offset = 1.0 if checked else 0.0
        self.update()

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt naming
        return QSize(42, 24)

    def paintEvent(self, event) -> None:  # noqa: N802 - Qt naming
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)

        track = QRectF(0, 0, self.width(), self.height())
        if not self.isEnabled():
            track_color = QColor(theme.color("border"))
            knob_color = QColor(theme.color("text3"))
        elif self.isChecked():
            track_color = QColor(theme.color("accent_hover") if self.underMouse()
                                 else theme.color("accent"))
            knob_color = QColor("#FFFFFF")
        else:
            track_color = QColor(theme.color("hover") if self.underMouse()
                                 else theme.color("border"))
            knob_color = QColor(theme.color("text2"))

        painter.setPen(Qt.NoPen)
        painter.setBrush(track_color)
        painter.drawRoundedRect(track, self.height() / 2, self.height() / 2)

        diameter = self.height() - 6
        travel = self.width() - diameter - 6
        x = 3 + travel * self._offset
        painter.setBrush(knob_color)
        painter.drawEllipse(QRectF(x, 3, diameter, diameter))

        if self.hasFocus():
            painter.setBrush(Qt.NoBrush)
            pen = painter.pen()
            pen.setColor(QColor(theme.color("accent")))
            pen.setWidth(1)
            painter.setPen(pen)
            painter.drawRoundedRect(track.adjusted(1, 1, -1, -1),
                                    self.height() / 2, self.height() / 2)
        painter.end()


class ToggleRow(QWidget):
    """A row of text with a switch on the right. Click the row to toggle."""

    toggled = pyqtSignal(bool)

    def __init__(self, title: str, helper: str = "", checked: bool = False,
                 tooltip: str = "", parent=None):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        text_column = QVBoxLayout()
        text_column.setSpacing(2)
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("font-size: 13px;")
        self.helper_label = QLabel(helper)
        self.helper_label.setObjectName("Helper")
        self.helper_label.setWordWrap(True)
        self.helper_label.setVisible(bool(helper))
        text_column.addWidget(self.title_label)
        text_column.addWidget(self.helper_label)
        layout.addLayout(text_column, 1)

        self.switch = ToggleSwitch()
        self.switch.setChecked(checked)
        layout.addWidget(self.switch, 0, Qt.AlignVCenter)

        if tooltip:
            self.setToolTip(tooltip)
            self.switch.setToolTip(tooltip)
        for label in (self.title_label, self.helper_label):
            label.setAttribute(Qt.WA_TransparentForMouseEvents, True)

        self.switch.toggled.connect(self.toggled)

    # -- state --------------------------------------------------------
    def isChecked(self) -> bool:  # noqa: N802 - Qt naming
        return self.switch.isChecked()

    def setChecked(self, checked: bool) -> None:  # noqa: N802 - Qt naming
        self.switch.setChecked(checked)

    def setEnabled(self, enabled: bool) -> None:  # noqa: N802 - Qt naming
        super().setEnabled(enabled)
        self.switch.setEnabled(enabled)
        self.title_label.setEnabled(enabled)
        self.helper_label.setEnabled(enabled)

    def mousePressEvent(self, event) -> None:  # noqa: N802 - Qt naming
        if self.isEnabled() and event.button() == Qt.LeftButton:
            self.switch.toggle()
            event.accept()
            return
        super().mousePressEvent(event)
