"""Profiles page: saved groups of settings."""

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QLabel

from core.profiles import BUILTIN_PROFILES
from ui.widgets import (
    Card,
    ComboBox,
    Page,
    danger_button,
    primary_button,
    secondary_button,
)

BUILTIN_NOTES = {
    "Default": "The shipped settings.",
    "Full screen (virtual display)": "Virtual display at the PC native size, fullscreen.",
    "Work": "Virtual display at 1920x1200, no sound.",
    "Low latency": "Mirror the screen, 4M, H.264, no sound.",
    "High quality": "Virtual display, 32M, H.265, 90 FPS, sound on.",
}


class ProfilesPage(Page):
    applyRequested = pyqtSignal(str)
    saveRequested = pyqtSignal()
    deleteRequested = pyqtSignal()
    selectionChanged = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(
            "Profiles",
            "Load a group of settings in one click, or save your own.",
            parent,
        )

        picker = Card("Load a profile")
        self.profile_combo = ComboBox()
        self.profile_combo.setMinimumWidth(240)
        self.profile_combo.setToolTip("Saved groups of settings.")
        self.load_button = primary_button("Load", "play")
        picker.add_row(self.profile_combo, None, self.load_button, stretch_last=False)

        self.save_button = secondary_button("Save as...", "plus")
        self.delete_button = danger_button("Delete", "trash")
        self.delete_button.setEnabled(False)
        picker.add_row(None, self.save_button, self.delete_button, stretch_last=False)
        self.add(picker)

        builtin_card = Card("Built-in profiles", "These profiles are always there.")
        names = list(BUILTIN_PROFILES)
        for name in names:
            label = QLabel(f"{name}  -  {BUILTIN_NOTES.get(name, '')}")
            label.setObjectName("Helper")
            label.setWordWrap(True)
            builtin_card.add(label)
        self.add(builtin_card)
        self.add_stretch()

        self.load_button.clicked.connect(
            lambda: self.applyRequested.emit(self.profile_combo.currentText())
        )
        self.save_button.clicked.connect(self.saveRequested)
        self.delete_button.clicked.connect(self.deleteRequested)
        self.profile_combo.currentTextChanged.connect(self.selectionChanged)

    # ------------------------------------------------------------------
    def set_profiles(self, names: list[str], current: str, builtin_names: list[str]) -> None:
        self.profile_combo.clear()
        self.profile_combo.set_items(names)
        if current in names:
            self.profile_combo.setCurrentText(current)
        self.delete_button.setEnabled(bool(current) and current not in builtin_names)

    def current(self) -> str:
        return self.profile_combo.currentText()
