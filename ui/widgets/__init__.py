"""Reusable widgets for the ScreenBridge interface."""

from ui.widgets.buttons import (
    danger_button,
    ghost_button,
    icon_button,
    primary_button,
    secondary_button,
)
from ui.widgets.card import Card, Divider, hbox
from ui.widgets.device_card import DeviceCard
from ui.widgets.fields import ComboBox, LineEdit, SearchCombo, SpinBox
from ui.widgets.page import Page
from ui.widgets.segmented import SegmentedControl
from ui.widgets.sidebar import Sidebar
from ui.widgets.slider_row import SliderRow
from ui.widgets.status_pill import StatusPill
from ui.widgets.switch import ToggleRow, ToggleSwitch

__all__ = [
    "Card",
    "ComboBox",
    "DeviceCard",
    "Divider",
    "LineEdit",
    "Page",
    "SearchCombo",
    "SegmentedControl",
    "Sidebar",
    "SliderRow",
    "SpinBox",
    "StatusPill",
    "ToggleRow",
    "ToggleSwitch",
    "danger_button",
    "ghost_button",
    "hbox",
    "icon_button",
    "primary_button",
    "secondary_button",
]
