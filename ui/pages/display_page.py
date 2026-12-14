"""Display page: resolution, aspect ratio, display mode and window options."""

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from core.display import (
    ASPECT_RATIOS,
    MAX_SIZE,
    MIN_SIZE,
    RESOLUTION_PRESETS,
    native_size,
)
from ui.widgets import (
    Card,
    ComboBox,
    Page,
    SearchCombo,
    SegmentedControl,
    SpinBox,
    ToggleRow,
    secondary_button,
)

DPI_PRESETS = [("160", 160), ("240", 240), ("320", 320), ("420", 420)]

ASPECT_NOTES = {
    "Original": "The chosen resolution is used unchanged.",
    "16:9": "The resolution is fitted to 16:9.",
    "16:10": "The resolution is fitted to 16:10.",
    "21:9": "The resolution is fitted to 21:9.",
    "4:3": "The resolution is fitted to 4:3.",
    "Fit to window": "The video stays visible when the window is resized.",
    "Fill": "The window can be resized to any shape.",
    "Stretch": "The window can be resized to any shape.",
}


class DisplayPage(Page):
    savePresetRequested = pyqtSignal()
    deletePresetRequested = pyqtSignal()
    refreshAppsRequested = pyqtSignal()
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(
            "Display",
            "Choose the size and shape of the phone window.",
            parent,
        )
        self._native = native_size()
        self._updating = False
        self._custom_resolutions: list[dict] = []
        self._wanted_app = ""
        self._apps_loaded = False
        self._ratio = self._native[0] / self._native[1] if self._native[1] else 16 / 9

        # -- Display mode --------------------------------------------
        mode_card = Card(
            "Display mode",
            "Virtual display makes a second screen on the phone. The phone screen "
            "stays free.",
        )
        self.mode = SegmentedControl(
            [("Virtual display", "virtual"), ("Mirror", "mirror")]
        )
        self.mode.setMinimumWidth(240)
        mode_card.add_row(self.mode, None)
        self.mode_note = QLabel(
            "Apps without second display support stay on the phone. Use Mirror then."
        )
        self.mode_note.setObjectName("Helper")
        self.mode_note.setWordWrap(True)
        mode_card.add(self.mode_note)
        self.mirror_note = QLabel(
            "Mirror mode shows the phone screen as it is. Use Virtual display "
            "for a full-screen picture."
        )
        self.mirror_note.setObjectName("Helper")
        self.mirror_note.setWordWrap(True)
        self.mirror_note.setVisible(False)
        mode_card.add(self.mirror_note)

        self.mirror_fill = ToggleRow(
            "Fill screen (crop)",
            "Removes black bars by cutting the edges of the phone screen. "
            "Best for landscape videos.",
            checked=False,
        )
        mode_card.add(self.mirror_fill)

        self.mirror_limit = ToggleRow(
            "Limit the mirrored size",
            "Mirror mode only. Makes the video smaller and faster.",
            checked=True,
        )
        self.mirror_spin = SpinBox()
        self.mirror_spin.setRange(320, 4096)
        self.mirror_spin.setSingleStep(64)
        self.mirror_spin.setValue(1024)
        self.mirror_spin.setSuffix(" px")
        self.mirror_spin.setToolTip("Longest side of the mirrored video, in pixels.")
        mode_card.add(self.mirror_limit)
        mode_card.add_row(self.mirror_spin, None)
        self.add(mode_card)

        # -- Virtual display ------------------------------------------
        self.vd_card = Card(
            "Virtual display apps",
            "The new screen starts empty. Choose the app that opens on it.",
        )
        app_label = QLabel("Launch app")
        app_label.setObjectName("FieldLabel")
        self.vd_app = SearchCombo()
        self.vd_app.setMinimumWidth(300)
        self.vd_app.setToolTip(
            "Search the apps on the phone. The choice becomes --start-app."
        )
        self.app_refresh = secondary_button(
            "Refresh app list", "refresh", "Read the app list from the phone again."
        )
        self.vd_card.add_row(app_label, self.vd_app, self.app_refresh,
                             stretch_last=False)

        self.app_status = QLabel("Connect a phone to load the apps.")
        self.app_status.setObjectName("Helper")
        self.app_status.setWordWrap(True)
        self.vd_card.add(self.app_status)

        self.system_apps = ToggleRow(
            "Show system apps", "Include the apps that come with the phone.", False
        )
        self.vd_card.add(self.system_apps)

        dpi_label = QLabel("DPI")
        dpi_label.setObjectName("FieldLabel")
        self.vd_dpi = SpinBox()
        self.vd_dpi.setRange(120, 640)
        self.vd_dpi.setSingleStep(20)
        self.vd_dpi.setValue(240)
        self.vd_dpi.setSuffix(" dpi")
        self.vd_dpi.setMinimumWidth(112)
        self.vd_dpi.setToolTip(
            "Density of the new display. 240 is the default."
        )
        self.vd_dpi_preset = SegmentedControl(DPI_PRESETS)
        self.vd_dpi_preset.setMinimumWidth(250)
        self.vd_card.add_row(dpi_label, self.vd_dpi, self.vd_dpi_preset,
                             stretch_last=False)
        dpi_helper = QLabel(
            "Lower DPI shows more content, higher DPI makes things bigger."
        )
        dpi_helper.setObjectName("Helper")
        dpi_helper.setWordWrap(True)
        self.vd_card.add(dpi_helper)

        self.vd_fit_note = QLabel(
            "The window keeps the shape of the virtual display, so fullscreen "
            "has no black bars. If the video player shows small bars, use its "
            "Crop, Zoom or Fill option."
        )
        self.vd_fit_note.setObjectName("Helper")
        self.vd_fit_note.setWordWrap(True)
        self.vd_card.add(self.vd_fit_note)

        self.vd_decorations = ToggleRow(
            "System decorations",
            "Show the status bar and the navigation bar on the new display.",
            False,
        )
        self.vd_keep = ToggleRow(
            "Keep apps running after the window closes",
            "The apps stay open on the phone when you stop the session.",
            False,
        )
        self.vd_card.add(self.vd_decorations)
        self.vd_card.add(self.vd_keep)

        self.vd_warning = QLabel(
            "This phone or Android version may not support apps on a virtual "
            "display. Use Mirror mode."
        )
        self.vd_warning.setObjectName("Error")
        self.vd_warning.setWordWrap(True)
        self.vd_warning.setVisible(False)
        self.vd_card.add(self.vd_warning)

        self.scrcpy_note = QLabel("")
        self.scrcpy_note.setObjectName("Error")
        self.scrcpy_note.setWordWrap(True)
        self.scrcpy_note.setVisible(False)
        self.vd_card.add(self.scrcpy_note)
        self.add(self.vd_card)

        # -- Resolution ----------------------------------------------
        size_card = Card("Resolution", "Size of the video that the phone sends.")
        self.preset_combo = ComboBox()
        self.preset_combo.setMinimumWidth(240)
        self.preset_combo.setToolTip("Size of the phone window content.")
        size_card.add_row(self.preset_combo, None, stretch_last=False)

        width_label = QLabel("Width")
        width_label.setObjectName("FieldLabel")
        height_label = QLabel("Height")
        height_label.setObjectName("FieldLabel")
        self.width_spin = SpinBox()
        self.width_spin.setRange(MIN_SIZE, MAX_SIZE)
        self.width_spin.setSingleStep(80)
        self.width_spin.setValue(1920)
        self.width_spin.setToolTip("Custom width in pixels. Range 320 to 7680.")
        self.height_spin = SpinBox()
        self.height_spin.setRange(MIN_SIZE, MAX_SIZE)
        self.height_spin.setSingleStep(80)
        self.height_spin.setValue(1080)
        self.height_spin.setToolTip("Custom height in pixels. Range 320 to 7680.")
        size_card.add_row(
            width_label, self.width_spin, height_label, self.height_spin,
            None, stretch_last=False,
        )

        self.lock_aspect = ToggleRow(
            "Lock aspect ratio", "Keep the width and height in the same ratio.", True
        )
        size_card.add(self.lock_aspect)

        self.save_preset_button = secondary_button(
            "Save preset", "plus", "Save the current width and height as a preset."
        )
        self.delete_preset_button = secondary_button(
            "Delete preset", "trash", "Delete the selected saved preset."
        )
        size_card.add_row(None, self.save_preset_button, self.delete_preset_button,
                          stretch_last=False)
        self.add(size_card)

        # -- Aspect ratio --------------------------------------------
        aspect_card = Card("Aspect ratio", "How the video is fitted.")
        self.aspect_combo = ComboBox()
        self.aspect_combo.set_items(ASPECT_RATIOS)
        self.aspect_combo.setMinimumWidth(200)
        self.aspect_combo.setToolTip(
            "Original keeps the phone ratio. Fill and Stretch unlock the window size."
        )
        self.aspect_hint = QLabel(ASPECT_NOTES["Original"])
        self.aspect_hint.setObjectName("Helper")
        self.aspect_hint.setWordWrap(True)
        aspect_card.add_row(self.aspect_combo, None, stretch_last=False)
        aspect_card.add(self.aspect_hint)
        self.add(aspect_card)

        # -- Window --------------------------------------------------
        window_card = Card("Window", "How the phone window opens.")
        self.fullscreen = ToggleRow("Start in fullscreen", "Open the phone window fullscreen.")
        self.on_top = ToggleRow("Always on top", "Keep the phone window above other windows.")
        self.borderless = ToggleRow("Borderless window", "Remove the title bar and border.")
        for row in (self.fullscreen, self.on_top, self.borderless):
            window_card.add(row)
        self.add(window_card)
        self.add_stretch()

        self.rebuild_presets([])

        # -- Signals -------------------------------------------------
        self.preset_combo.currentIndexChanged.connect(self._on_preset_changed)
        self.width_spin.valueChanged.connect(self._on_width_changed)
        self.height_spin.valueChanged.connect(self._on_height_changed)
        self.lock_aspect.toggled.connect(self._on_lock_toggled)
        self.aspect_combo.currentTextChanged.connect(self._on_aspect_changed)
        self.mode.changed.connect(self._on_mode_changed)
        self.mirror_limit.toggled.connect(self._on_mode_changed)
        self.mirror_fill.toggled.connect(self.changed)
        self.save_preset_button.clicked.connect(self.savePresetRequested)
        self.delete_preset_button.clicked.connect(self.deletePresetRequested)
        for row in (self.fullscreen, self.on_top, self.borderless):
            row.toggled.connect(self.changed)
        self.app_refresh.clicked.connect(self.refreshAppsRequested)
        self.vd_app.currentIndexChanged.connect(self._on_app_changed)
        self.system_apps.toggled.connect(self._on_system_apps)
        self.vd_dpi.valueChanged.connect(self._on_dpi_changed)
        self.vd_dpi_preset.changed.connect(self._on_dpi_preset)
        self.vd_decorations.toggled.connect(self.changed)
        self.vd_keep.toggled.connect(self.changed)
        self._on_mode_changed()

    # -- presets ------------------------------------------------------
    def rebuild_presets(self, custom_resolutions: list[dict], select: str = "") -> None:
        self._custom_resolutions = list(custom_resolutions)
        self._updating = True
        self.preset_combo.clear()
        self.preset_combo.addItem(
            f"Native ({self._native[0]}x{self._native[1]})",
            {"kind": "native", "width": self._native[0], "height": self._native[1]},
        )
        for width, height in RESOLUTION_PRESETS:
            self.preset_combo.addItem(
                f"{width}x{height}",
                {"kind": "preset", "width": width, "height": height},
            )
        for item in self._custom_resolutions:
            self.preset_combo.addItem(
                item["name"],
                {"kind": "custom-saved",
                 "width": int(item["width"]), "height": int(item["height"])},
            )
        self.preset_combo.addItem("Custom", {"kind": "custom", "width": 0, "height": 0})
        self._updating = False
        if select:
            index = self.preset_combo.findText(select)
            if index >= 0:
                self.preset_combo.setCurrentIndex(index)

    def current_size(self) -> tuple[int, int]:
        data = self.preset_combo.currentData() or {}
        if data.get("kind") in ("custom", None):
            return self.width_spin.value(), self.height_spin.value()
        return int(data.get("width", 0)), int(data.get("height", 0))

    def selected_custom_resolution(self) -> dict:
        data = self.preset_combo.currentData() or {}
        if data.get("kind") == "custom-saved":
            return {
                "name": self.preset_combo.currentText(),
                "width": int(data.get("width", 0)),
                "height": int(data.get("height", 0)),
            }
        return {}

    # -- handlers -----------------------------------------------------
    def _on_preset_changed(self) -> None:
        if self._updating:
            return
        data = self.preset_combo.currentData() or {}
        kind = data.get("kind")
        is_custom = kind == "custom"
        self.lock_aspect.setEnabled(is_custom)
        self.delete_preset_button.setEnabled(kind == "custom-saved")
        if not is_custom:
            self._updating = True
            width, height = int(data.get("width", 0)), int(data.get("height", 0))
            if width and height:
                self.width_spin.setValue(width)
                self.height_spin.setValue(height)
                self._ratio = width / height
            self._updating = False
        else:
            self._on_aspect_changed()
        self.changed.emit()

    def _on_lock_toggled(self, checked: bool) -> None:
        if checked and self.height_spin.value() > 0:
            self._ratio = self.width_spin.value() / self.height_spin.value()

    def _on_width_changed(self, value: int) -> None:
        if self._updating:
            return
        if (self.preset_combo.currentData() or {}).get("kind") != "custom":
            self._select_custom()
        if self.lock_aspect.isChecked() and self.height_spin.value() > 0:
            self._updating = True
            self.height_spin.setValue(
                max(MIN_SIZE, min(MAX_SIZE, round(value / self._ratio)))
            )
            self._updating = False
        else:
            self._ratio = value / max(1, self.height_spin.value())
        self.changed.emit()

    def _on_height_changed(self, value: int) -> None:
        if self._updating:
            return
        if (self.preset_combo.currentData() or {}).get("kind") != "custom":
            self._select_custom()
        if self.lock_aspect.isChecked() and self.width_spin.value() > 0:
            self._updating = True
            self.width_spin.setValue(
                max(MIN_SIZE, min(MAX_SIZE, round(value * self._ratio)))
            )
            self._updating = False
        else:
            self._ratio = self.width_spin.value() / max(1, value)
        self.changed.emit()

    def _select_custom(self) -> None:
        self._updating = True
        self.preset_combo.setCurrentIndex(self.preset_combo.count() - 1)
        self._updating = False
        self.lock_aspect.setEnabled(True)
        self.delete_preset_button.setEnabled(False)

    def _on_aspect_changed(self) -> None:
        if self._updating:
            return
        self.aspect_hint.setText(ASPECT_NOTES.get(self.aspect_combo.currentText(), ""))
        self.changed.emit()

    def _on_mode_changed(self) -> None:
        mirror = self.mode.currentData() == "mirror"
        self.mirror_limit.setEnabled(mirror)
        self.mirror_spin.setEnabled(mirror and self.mirror_limit.isChecked())
        self.mode_note.setVisible(not mirror)
        self.mirror_note.setVisible(mirror)
        self.mirror_fill.setVisible(mirror)
        self.mirror_fill.setEnabled(mirror)
        self.vd_card.setVisible(not mirror)
        self.changed.emit()

    # -- virtual display apps ------------------------------------------
    def _on_app_changed(self, _index: int) -> None:
        if self._updating:
            return
        self._wanted_app = self.app_value()
        self.changed.emit()

    def _on_system_apps(self, _checked: bool) -> None:
        self.refreshAppsRequested.emit()
        self.changed.emit()

    def _on_dpi_changed(self, value: int) -> None:
        if self._updating:
            return
        self._sync_dpi_preset(value)
        self.changed.emit()

    def _on_dpi_preset(self, index: int) -> None:
        data = self.vd_dpi_preset.buttonAt(index).property("segmentData")
        self.vd_dpi.setValue(int(data))

    def _sync_dpi_preset(self, value: int) -> None:
        for index in range(self.vd_dpi_preset.count()):
            data = self.vd_dpi_preset.buttonAt(index).property("segmentData")
            if int(data) == int(value):
                self.vd_dpi_preset.setCurrentIndex(index)
                return

    def app_value(self) -> str:
        """The package of the chosen app, "home", or an empty string."""
        index = self.vd_app.currentIndex()
        if index >= 0:
            data = self.vd_app.itemData(index)
            if data:
                return str(data)
        text = self.vd_app.currentText().strip()
        return text if "." in text and " " not in text else ""

    def current_app_label(self) -> str:
        index = self.vd_app.currentIndex()
        return self.vd_app.itemText(index) if index >= 0 else ""

    def set_apps_loading(self, loading: bool) -> None:
        self.app_refresh.setEnabled(not loading)
        self.vd_app.setEnabled(not loading)
        if loading:
            self.app_status.setText("Loading the app list...")

    def set_apps(self, apps: list[dict], error: str = "") -> None:
        """Fill the app list. Each item is {"package": ..., "label": ...}."""
        self._updating = True
        self.vd_app.clear()
        self.vd_app.addItem("Home / Launcher", "home")
        for item in apps:
            package = str(item.get("package") or "")
            label = str(item.get("label") or "")
            if not package:
                continue
            text = f"{label}  -  {package}" if label else package
            self.vd_app.addItem(text, package)
        self._updating = False
        self._apps_loaded = True
        self._select_app(self._wanted_app)
        count = len(apps)
        if error:
            self.app_status.setText(error)
        elif count:
            self.app_status.setText(f"{count} apps loaded. Choose one for the new screen.")
        else:
            self.app_status.setText("No apps found on the phone. Tap Refresh app list.")

    def _select_app(self, package: str) -> None:
        index = self.vd_app.findData(package) if package else 0
        if index < 0:
            index = 0
        self._updating = True
        self.vd_app.setCurrentIndex(index)
        self._updating = False

    def show_virtual_warning(self, show: bool) -> None:
        self.vd_warning.setVisible(bool(show))

    def show_scrcpy_note(self, text: str) -> None:
        """A plain message about the bundled scrcpy version. Empty hides it."""
        self.scrcpy_note.setText(text)
        self.scrcpy_note.setVisible(bool(text))

    def set_mode(self, mode: str) -> None:
        self.mode.setCurrentIndex(1 if mode == "mirror" else 0)
        self._on_mode_changed()

    # -- settings ------------------------------------------------------
    def values(self) -> dict:
        data = self.preset_combo.currentData() or {}
        width, height = self.current_size()
        return {
            "resolution_preset": self.preset_combo.currentText(),
            "resolution_kind": data.get("kind", ""),
            "resolution_width": width,
            "resolution_height": height,
            "custom_width": self.width_spin.value(),
            "custom_height": self.height_spin.value(),
            "lock_aspect": self.lock_aspect.isChecked(),
            "aspect_ratio": self.aspect_combo.currentText(),
            "display_mode": self.mode.currentData(),
            "mirror_limit": self.mirror_limit.isChecked(),
            "mirror_max_size": self.mirror_spin.value(),
            "mirror_fill_crop": self.mirror_fill.isChecked(),
            "fullscreen": self.fullscreen.isChecked(),
            "always_on_top": self.on_top.isChecked(),
            "borderless": self.borderless.isChecked(),
            "vd_app": self.app_value(),
            "vd_app_label": self.current_app_label(),
            "vd_dpi": self.vd_dpi.value(),
            "vd_system_decorations": self.vd_decorations.isChecked(),
            "vd_keep_content": self.vd_keep.isChecked(),
            "vd_show_system_apps": self.system_apps.isChecked(),
        }

    def set_values(self, values: dict) -> None:
        self._updating = True
        self.aspect_combo.setCurrentText(values.get("aspect_ratio", "Original"))
        self.width_spin.setValue(int(values.get("custom_width") or 1920))
        self.height_spin.setValue(int(values.get("custom_height") or 1080))
        self.lock_aspect.setChecked(bool(values.get("lock_aspect", True)))
        self.mirror_limit.setChecked(bool(values.get("mirror_limit", True)))
        self.mirror_spin.setValue(int(values.get("mirror_max_size") or 1024))
        self.mirror_fill.setChecked(bool(values.get("mirror_fill_crop")))
        self.fullscreen.setChecked(bool(values.get("fullscreen")))
        self.on_top.setChecked(bool(values.get("always_on_top")))
        self.borderless.setChecked(bool(values.get("borderless")))
        self.vd_dpi.setValue(int(values.get("vd_dpi") or 240))
        self._sync_dpi_preset(self.vd_dpi.value())
        self.system_apps.setChecked(bool(values.get("vd_show_system_apps")))
        self.vd_decorations.setChecked(bool(values.get("vd_system_decorations")))
        self.vd_keep.setChecked(bool(values.get("vd_keep_content")))
        self._wanted_app = str(values.get("vd_app") or "")
        if self._apps_loaded:
            self._select_app(self._wanted_app)
        self.mode.setCurrentIndex(
            0 if values.get("display_mode", "virtual") != "mirror" else 1
        )
        self.preset_combo.setCurrentIndex(self._find_preset(values))
        width, height = self.current_size()
        if width and height:
            self._ratio = width / height
        self._updating = False
        self._on_preset_changed()
        self._on_aspect_changed()
        self._on_mode_changed()

    def _find_preset(self, values: dict) -> int:
        name = values.get("resolution_preset", "")
        kind = values.get("resolution_kind", "")
        width = int(values.get("resolution_width") or 0)
        height = int(values.get("resolution_height") or 0)

        if name.startswith("Native"):
            return 0
        if name and kind != "custom":
            index = self.preset_combo.findText(name)
            if index >= 0:
                return index
        if not width or not height or kind == "custom":
            return self.preset_combo.count() - 1
        for i in range(self.preset_combo.count()):
            data = self.preset_combo.itemData(i) or {}
            if (int(data.get("width", 0)), int(data.get("height", 0))) == (width, height):
                return i
        return 0
