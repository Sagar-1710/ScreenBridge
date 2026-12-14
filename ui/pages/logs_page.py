"""Logs page: the scrcpy and adb output."""

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import QPlainTextEdit

from ui.widgets import Card, Page, secondary_button


class LogsPage(Page):
    resetRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(
            "Logs",
            "The scrcpy and adb messages of this session.",
            parent,
        )
        card = Card()
        self.view = QPlainTextEdit()
        self.view.setObjectName("LogView")
        self.view.setReadOnly(True)
        self.view.setFont(QFont("Cascadia Mono", 9))
        self.view.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.view.setMinimumHeight(300)
        card.add(self.view, 1)

        copy_button = secondary_button("Copy all", "copy")
        clear_button = secondary_button("Clear", "trash")
        card.add_row(None, copy_button, clear_button, stretch_last=False)
        self.add(card, 1)

        copy_button.clicked.connect(self._copy)
        clear_button.clicked.connect(self.view.clear)

    def append(self, line: str) -> None:
        self.view.appendPlainText(line)
        bar = self.view.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _copy(self) -> None:
        self.view.selectAll()
        self.view.copy()
        cursor = self.view.textCursor()
        cursor.clearSelection()
        self.view.setTextCursor(cursor)
