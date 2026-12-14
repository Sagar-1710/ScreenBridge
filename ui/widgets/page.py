"""Page: a titled, scrollable content area."""

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QLabel, QScrollArea, QVBoxLayout, QWidget


class Page(QWidget):
    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("Page")
        self.setAttribute(Qt.WA_StyledBackground, True)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(28, 22, 28, 10)
        header_layout.setSpacing(4)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("PageTitle")
        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("PageSubtitle")
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.setVisible(bool(subtitle))
        header_layout.addWidget(self.title_label)
        header_layout.addWidget(self.subtitle_label)
        root.addWidget(header)

        scroll = QScrollArea()
        scroll.setObjectName("PageScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.viewport().setAutoFillBackground(False)

        holder = QWidget()
        holder.setObjectName("PageBody")
        self.content = QVBoxLayout(holder)
        self.content.setContentsMargins(28, 6, 28, 24)
        self.content.setSpacing(16)
        scroll.setWidget(holder)
        root.addWidget(scroll, 1)
        self._scroll = scroll

    # ------------------------------------------------------------------
    def set_title(self, text: str) -> None:
        self.title_label.setText(text)

    def set_subtitle(self, text: str) -> None:
        self.subtitle_label.setText(text)
        self.subtitle_label.setVisible(bool(text))

    def add(self, widget, stretch: int = 0):
        self.content.addWidget(widget, stretch)
        return widget

    def add_layout(self, layout):
        self.content.addLayout(layout)
        return layout

    def add_stretch(self) -> None:
        self.content.addStretch(1)

    def showEvent(self, event) -> None:  # noqa: N802 - Qt naming
        super().showEvent(event)
        # A focused slider would otherwise make the page open part-way down.
        self._scroll.verticalScrollBar().setValue(0)
        QTimer.singleShot(0, lambda: self._scroll.verticalScrollBar().setValue(0))
