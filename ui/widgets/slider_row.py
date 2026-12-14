"""A slider with a live value label and helper text."""

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QHBoxLayout, QLabel, QSlider, QVBoxLayout, QWidget

from ui.widgets.card import hbox


class SliderRow(QWidget):
    """Steps through a list of options, for example 4, 8, 16 and 32 Mbps."""

    valueChanged = pyqtSignal(object)

    def __init__(self, title: str, options: list, helper: str = "", parent=None):
        super().__init__(parent)
        self._options = [((option, option) if isinstance(option, str) else option)
                         for option in options]
        self._updating = False

        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(8)

        top = QHBoxLayout()
        top.setSpacing(12)
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("font-size: 13px;")
        self.value_label = QLabel("")
        self.value_label.setObjectName("ValueLabel")
        self.value_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        top.addWidget(self.title_label, 1)
        top.addWidget(self.value_label)
        column.addLayout(top)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, max(0, len(self._options) - 1))
        self.slider.setPageStep(1)
        self.slider.setSingleStep(1)
        self.slider.setCursor(Qt.PointingHandCursor)
        self.slider.setFocusPolicy(Qt.StrongFocus)
        column.addWidget(self.slider)

        self.helper_label = QLabel(helper)
        self.helper_label.setObjectName("Helper")
        self.helper_label.setWordWrap(True)
        self.helper_label.setVisible(bool(helper))
        column.addWidget(self.helper_label)

        self.slider.valueChanged.connect(self._on_slider)
        if self._options:
            self.slider.setValue(0)
            self._update_label()

    # ------------------------------------------------------------------
    def _on_slider(self, index: int) -> None:
        self._update_label()
        if not self._updating:
            self.valueChanged.emit(self.value())

    def _update_label(self) -> None:
        if not self._options:
            return
        self.value_label.setText(self._options[self.slider.value()][0])

    def value(self):
        if not self._options:
            return None
        return self._options[self.slider.value()][1]

    def setValue(self, value) -> None:  # noqa: N802 - Qt naming
        for index, (_, data) in enumerate(self._options):
            if data == value:
                self._updating = True
                self.slider.setValue(index)
                self._update_label()
                self._updating = False
                return

    def set_helper(self, text: str) -> None:
        self.helper_label.setText(text)
        self.helper_label.setVisible(bool(text))

    def setToolTip(self, text: str) -> None:  # noqa: N802 - Qt naming
        super().setToolTip(text)
        self.slider.setToolTip(text)
