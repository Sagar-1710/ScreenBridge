"""Status pill: a coloured dot and a short status word."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy

from ui import theme

DOT_COLORS = {
    "idle": "text3",
    "connected": "success",
    "live": "accent",
    "error": "error",
    "warning": "warning",
}


class StatusPill(QFrame):
    def __init__(self, text: str = "Disconnected", state: str = "idle", parent=None):
        super().__init__(parent)
        self.setObjectName("StatusPill")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 12, 5)
        layout.setSpacing(7)

        self.dot = QLabel()
        self.dot.setObjectName("PillDot")
        self.dot.setFixedSize(8, 8)
        layout.addWidget(self.dot, 0, Qt.AlignVCenter)

        self.text_label = QLabel(text)
        self.text_label.setObjectName("PillText")
        layout.addWidget(self.text_label, 0, Qt.AlignVCenter)

        self.set_state(state, text)

    # ------------------------------------------------------------------
    def set_state(self, state: str, text: str | None = None) -> None:
        self.setProperty("state", state)
        color = theme.color(DOT_COLORS.get(state, "text3"))
        self.dot.setStyleSheet(
            f"background-color: {color}; border-radius: 4px; min-width: 8px; min-height: 8px;"
        )
        if text is not None:
            self.text_label.setText(text)
            self.text_label.setStyleSheet(f"color: {theme.color('text')};")
        theme.repolish(self)

    def set_text(self, text: str) -> None:
        self.text_label.setText(text)

    def text(self) -> str:
        return self.text_label.text()
