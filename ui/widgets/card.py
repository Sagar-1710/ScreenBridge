"""Card: rounded container with a small title and optional helper text."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QLayout, QVBoxLayout, QWidget


class Card(QFrame):
    def __init__(self, title: str = "", helper: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        self.setAttribute(Qt.WA_StyledBackground, True)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 18, 20, 20)
        outer.setSpacing(14)

        self._outer = outer
        head = QHBoxLayout()
        head.setSpacing(12)
        titles = QVBoxLayout()
        titles.setSpacing(3)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("CardTitle")
        self.title_label.setVisible(bool(title))
        titles.addWidget(self.title_label)
        self.helper_label = QLabel(helper)
        self.helper_label.setObjectName("CardHelper")
        self.helper_label.setWordWrap(True)
        self.helper_label.setVisible(bool(helper))
        titles.addWidget(self.helper_label)
        head.addLayout(titles, 1)
        self.header_actions = QHBoxLayout()
        self.header_actions.setSpacing(6)
        head.addLayout(self.header_actions)
        self._head = head
        outer.addLayout(head)
        self._head_visible = bool(title or helper)

        self.body = QVBoxLayout()
        self.body.setContentsMargins(0, 0, 0, 0)
        self.body.setSpacing(12)
        outer.addLayout(self.body)
        # Keep the content at the top when the card is taller than its content.
        outer.addStretch(0)

    # ------------------------------------------------------------------
    def set_title(self, text: str) -> None:
        self.title_label.setText(text)
        self.title_label.setVisible(bool(text))
        self._head_visible = True

    def set_helper(self, text: str) -> None:
        self.helper_label.setText(text)
        self.helper_label.setVisible(bool(text))

    def add_action(self, widget: QWidget) -> None:
        self.header_actions.addWidget(widget, 0, Qt.AlignRight | Qt.AlignVCenter)

    def add(self, widget: QWidget, stretch: int = 0):
        self.body.addWidget(widget, stretch)
        return widget

    def add_layout(self, layout: QLayout):
        self.body.addLayout(layout)
        return layout

    def add_row(self, *widgets, spacing: int = 10, stretch_last: bool = True) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(spacing)
        for widget in widgets:
            if isinstance(widget, QLayout):
                row.addLayout(widget)
            elif widget is None:
                row.addStretch(1)
            else:
                row.addWidget(widget)
        if stretch_last:
            row.addStretch(0)
        self.body.addLayout(row)
        return row


class Divider(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Divider")
        self.setFixedHeight(1)


def hbox(*widgets, spacing: int = 10, stretch: bool = False) -> QHBoxLayout:
    """Small helper: a horizontal layout with optional room to grow."""
    row = QHBoxLayout()
    row.setSpacing(spacing)
    row.setContentsMargins(0, 0, 0, 0)
    for widget in widgets:
        if widget is None:
            row.addStretch(1)
        elif isinstance(widget, QLayout):
            row.addLayout(widget)
        else:
            row.addWidget(widget)
    if stretch:
        row.addStretch(1)
    return row
