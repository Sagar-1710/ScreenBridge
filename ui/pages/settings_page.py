"""Settings page: folders, appearance and information about the build."""

import sys

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QFileDialog, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.paths import APP_NAME, APP_VERSION
from ui import build_info
from ui.widgets import (
    Card,
    Divider,
    LineEdit,
    Page,
    SegmentedControl,
    danger_button,
    ghost_button,
    secondary_button,
)


class SettingsPage(Page):
    resetRequested = pyqtSignal()
    themeChanged = pyqtSignal(bool)  # True = dark
    logRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(
            "Settings",
            "Folders, appearance and the version of this build.",
            parent,
        )

        # -- Files ----------------------------------------------------
        files_card = Card("Files", "Where screenshots and recordings are saved.")
        self.screenshot_edit = LineEdit()
        self.screenshot_edit.setPlaceholderText("Pictures")
        self.screenshot_edit.setToolTip("Default folder for screenshots.")
        shot_button = secondary_button("Browse", "folder")
        files_card.add_row(self._label("Screenshots"), self.screenshot_edit, shot_button,
                           stretch_last=False)

        self.record_edit = LineEdit()
        self.record_edit.setPlaceholderText("Pictures")
        self.record_edit.setToolTip("Default folder for screen recordings.")
        rec_button = secondary_button("Browse", "folder")
        files_card.add_row(self._label("Recordings"), self.record_edit, rec_button,
                           stretch_last=False)
        self.add(files_card)

        # -- Appearance ------------------------------------------------
        look_card = Card("Appearance")
        self.theme = SegmentedControl([("Dark", "dark"), ("Light", "light")])
        self.theme.setMinimumWidth(190)
        look_card.add_row(self._label("Theme"), self.theme, None, stretch_last=False)
        self.add(look_card)

        # -- About -----------------------------------------------------
        about_card = Card("About")
        for left, value in self._about_rows():
            about_card.add_row(self._label(left), self._value(value), stretch_last=False)
        about_card.add(Divider())
        note = QLabel(
            "scrcpy 5.1 and Android Debug Bridge 37.0.4 are included. "
            "scrcpy is made by Genymobile and is licensed under Apache 2.0."
        )
        note.setObjectName("Helper")
        note.setWordWrap(True)
        about_card.add(note)

        log_button = ghost_button("Open the log page", "terminal")
        reset_button = danger_button("Reset all settings", "rotate")
        about_card.add_row(None, log_button, reset_button, stretch_last=False)
        self.add(about_card)
        self.add_stretch()

        shot_button.clicked.connect(lambda: self._pick_folder(self.screenshot_edit))
        rec_button.clicked.connect(lambda: self._pick_folder(self.record_edit))
        self.theme.changed.connect(
            lambda _index: self.themeChanged.emit(self.theme.currentData() == "dark")
        )
        reset_button.clicked.connect(self.resetRequested)
        log_button.clicked.connect(self.logRequested)

    # ------------------------------------------------------------------
    @staticmethod
    def _label(text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("FieldLabel")
        label.setFixedWidth(110)
        return label

    @staticmethod
    def _value(text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet("font-size: 13px;")
        label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        return label

    def _about_rows(self) -> list[tuple[str, str]]:
        packaged = "packaged EXE" if getattr(sys, "frozen", False) else "source run"
        return [
            ("Version", f"{APP_NAME} {APP_VERSION}"),
            ("Build", build_info.BUILD_STAMP),
            ("Started from", packaged),
            ("Interface", build_info.UI_LAYOUT),
            ("Python", sys.version.split()[0]),
        ]

    def _pick_folder(self, edit: LineEdit) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Choose folder", edit.text())
        if folder:
            edit.setText(folder)

    def set_theme(self, dark: bool) -> None:
        self.theme.setCurrentIndex(0 if dark else 1)

    # ------------------------------------------------------------------
    def values(self) -> dict:
        return {
            "screenshot_dir": self.screenshot_edit.text().strip(),
            "record_dir": self.record_edit.text().strip(),
        }

    def set_values(self, values: dict) -> None:
        self.screenshot_edit.setText(values.get("screenshot_dir", ""))
        self.record_edit.setText(values.get("record_dir", ""))
