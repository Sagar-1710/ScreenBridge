"""Rounded input widgets used by the pages."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QComboBox,
    QCompleter,
    QLineEdit,
    QSizePolicy,
    QSpinBox,
)


class ComboBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(36)
        self.setMinimumWidth(104)
        self.setSizeAdjustPolicy(QComboBox.AdjustToContents)

    def set_items(self, items: list) -> None:
        """Items are strings or (text, data) tuples."""
        self.clear()
        for item in items:
            if isinstance(item, str):
                self.addItem(item, item)
            else:
                self.addItem(str(item[0]), item[1])

    def select_data(self, data) -> None:
        index = self.findData(data)
        if index >= 0:
            self.setCurrentIndex(index)


class SearchCombo(ComboBox):
    """A combo box you can type in, with a case-insensitive search."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.NoInsert)
        self.setMaxVisibleItems(16)
        self.lineEdit().setPlaceholderText("Search an app")
        completer = self.completer()
        if completer is not None:
            completer.setCompletionMode(QCompleter.PopupCompletion)
            completer.setFilterMode(Qt.MatchContains)
            completer.setCaseSensitivity(Qt.CaseInsensitive)


class SpinBox(QSpinBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(36)
        self.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.setButtonSymbols(QSpinBox.NoButtons)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.setMinimumWidth(88)


class LineEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(36)
        self.setClearButtonEnabled(False)


class PathEdit(LineEdit):
    """A read-only looking field with a browse button, used on the Settings page."""

    def __init__(self, placeholder: str = "", parent=None):
        super().__init__(parent)
        self.setPlaceholderText(placeholder)
        self.setMinimumHeight(36)
