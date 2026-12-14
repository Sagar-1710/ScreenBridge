"""Segmented control: a row of joined buttons, one of them active."""

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QButtonGroup, QFrame, QHBoxLayout, QPushButton, QSizePolicy


class SegmentedControl(QFrame):
    changed = pyqtSignal(int)

    def __init__(self, options: list, parent=None):
        super().__init__(parent)
        self.setObjectName("Segmented")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(3, 3, 3, 3)
        layout.setSpacing(3)
        self._layout = layout
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: list[QPushButton] = []

        for index, option in enumerate(options):
            text, data = (option, option) if isinstance(option, str) else option
            button = QPushButton(str(text))
            button.setObjectName("Segment")
            button.setCheckable(True)
            button.setCursor(Qt.PointingHandCursor)
            button.setProperty("segmentData", data)
            button.setFocusPolicy(Qt.TabFocus)
            self._group.addButton(button, index)
            layout.addWidget(button)
            self._buttons.append(button)
            if index == 0:
                button.setChecked(True)

        self._group.buttonClicked.connect(self._on_clicked)

    # ------------------------------------------------------------------
    def _on_clicked(self, button) -> None:
        self.changed.emit(self._group.id(button))

    def count(self) -> int:
        return len(self._buttons)

    def currentIndex(self) -> int:  # noqa: N802 - Qt naming
        for index, button in enumerate(self._buttons):
            if button.isChecked():
                return index
        return 0

    def setCurrentIndex(self, index: int, emit: bool = False) -> None:  # noqa: N802
        if 0 <= index < len(self._buttons):
            self._buttons[index].setChecked(True)
            if emit:
                self.changed.emit(index)

    def currentText(self) -> str:  # noqa: N802 - Qt naming
        button = self._buttons[self.currentIndex()]
        return button.text()

    def setCurrentText(self, text: str, emit: bool = False) -> None:  # noqa: N802
        for index, button in enumerate(self._buttons):
            if button.text() == text:
                self.setCurrentIndex(index, emit)

    def currentData(self):  # noqa: N802 - Qt naming
        return self._buttons[self.currentIndex()].property("segmentData")

    def buttonAt(self, index: int) -> QPushButton:  # noqa: N802 - Qt naming
        return self._buttons[index]

    def setEnabled(self, enabled: bool) -> None:  # noqa: N802 - Qt naming
        super().setEnabled(enabled)
        for button in self._buttons:
            button.setEnabled(enabled)
