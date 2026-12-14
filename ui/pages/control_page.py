"""Control page: input, power and touch options."""

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QLabel

from ui.widgets import Card, Page, ToggleRow


class ControlPage(Page):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(
            "Control",
            "Choose how the keyboard, the mouse and the phone screen behave.",
            parent,
        )

        input_card = Card("Input", "Clear the switch for a view-only phone window.")
        self.control = ToggleRow(
            "Keyboard and mouse control",
            "Send keyboard and mouse input to the phone.",
            True,
        )
        input_card.add(self.control)
        self.add(input_card)

        device_card = Card("Phone screen")
        self.screen_off = ToggleRow(
            "Turn the phone screen off",
            "The phone display goes dark, but the video continues.",
        )
        self.stay_awake = ToggleRow(
            "Keep the phone awake",
            "Stop the phone from sleeping during the session.",
            True,
        )
        self.show_touches = ToggleRow(
            "Show touches",
            "Draw a circle where the phone registers a touch.",
        )
        for row in (self.screen_off, self.stay_awake, self.show_touches):
            device_card.add(row)
        self.add(device_card)

        note_card = Card("Shortcuts in the phone window")
        for text in (
            "Ctrl+H  -  Home",
            "Ctrl+B  -  Back",
            "Ctrl+M  -  App list",
            "Ctrl+Shift+O  -  turn the phone screen off",
        ):
            label = QLabel(text)
            label.setObjectName("FieldLabel")
            note_card.add(label)
        self.add(note_card)
        self.add_stretch()

        for row in (self.control, self.screen_off, self.stay_awake, self.show_touches):
            row.toggled.connect(self.changed)

    # ------------------------------------------------------------------
    def values(self) -> dict:
        return {
            "control_enabled": self.control.isChecked(),
            "turn_screen_off": self.screen_off.isChecked(),
            "stay_awake": self.stay_awake.isChecked(),
            "show_touches": self.show_touches.isChecked(),
        }

    def set_values(self, values: dict) -> None:
        self.control.setChecked(bool(values.get("control_enabled", True)))
        self.screen_off.setChecked(bool(values.get("turn_screen_off")))
        self.stay_awake.setChecked(bool(values.get("stay_awake", True)))
        self.show_touches.setChecked(bool(values.get("show_touches")))
