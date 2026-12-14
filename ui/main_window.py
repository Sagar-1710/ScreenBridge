"""Main window: left sidebar, page stack and the session controls."""

import logging
import re
import time
from pathlib import Path

from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QKeySequence
from PyQt5.QtWidgets import (
    QAction,
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from core.adb_manager import AdbError, AdbManager
from core.config import DEFAULTS, Config
from core.display import crop_for_fill, native_size, validate_size
from core.paths import APP_NAME, default_screenshot_dir, icon_path
from core.proc import command_line
from core.profiles import BUILTIN_PROFILES, ProfileStore
from core.scrcpy_runner import (
    ScrcpyRunner,
    bundled_scrcpy_version,
    resolve_size,
    scrcpy_supports_virtual_display,
)
from core.tasks import run_async
from ui import prefs, theme
from ui.dialogs import PairDialog, show_about
from ui.pages import (
    AudioVideoPage,
    ConnectPage,
    ControlPage,
    DisplayPage,
    LogsPage,
    ProfilesPage,
    SettingsPage,
)
from ui.widgets import Sidebar, StatusPill, icon_button, primary_button, secondary_button

LOG = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = Config().load()
        self.profiles = ProfileStore().load()
        self.adb = AdbManager()
        self.runner = ScrcpyRunner(self)
        self.connected_serial = ""
        self.device_sdk = 0
        self.device_label_text = ""
        self.record_path = ""
        self._stopping = False
        self._restart_for_recording = False
        self._devices: list[dict] = []
        self._status_text = "Not connected."
        self._page_index = 0
        self._dark = prefs.load_theme()
        self._refreshing = False
        self._apps_loading = False
        self.home_package = ""
        self._session_virtual = False

        self.setWindowTitle(APP_NAME)
        self.resize(980, 640)
        self.setMinimumSize(820, 560)
        if icon_path().is_file():
            self.setWindowIcon(QIcon(str(icon_path())))

        self._build_ui()
        self._build_actions()
        self._connect_signals()
        self.apply_to_ui(self.config.values)
        self._refresh_profile_list()
        self._update_view_labels()
        self._update_actions()
        QTimer.singleShot(250, self.refresh_devices)
        QTimer.singleShot(400, self._check_scrcpy_version)

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("Root")
        root.setAttribute(Qt.WA_StyledBackground, True)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.sidebar = Sidebar()
        layout.addWidget(self.sidebar)

        content = QWidget()
        content.setObjectName("Content")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        content_layout.addWidget(self._build_top_bar())

        self.stack = QStackedWidget()
        self.stack.setObjectName("Pages")
        # Every page gets the stack as its parent, so no page is a top-level window.
        self.connect_page = ConnectPage(self.stack)
        self.display_page = DisplayPage(self.stack)
        self.av_page = AudioVideoPage(self.stack)
        self.control_page = ControlPage(self.stack)
        self.profiles_page = ProfilesPage(self.stack)
        self.logs_page = LogsPage(self.stack)
        self.settings_page = SettingsPage(self.stack)
        for page in (
            self.connect_page,
            self.display_page,
            self.av_page,
            self.control_page,
            self.profiles_page,
            self.logs_page,
            self.settings_page,
        ):
            self.stack.addWidget(page)
        content_layout.addWidget(self.stack, 1)
        layout.addWidget(content, 1)

        self.setCentralWidget(root)
        self.sidebar.set_current(self._page_index)
        self.stack.setCurrentIndex(self._page_index)

    def _build_top_bar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("TopBar")
        bar.setAttribute(Qt.WA_StyledBackground, True)
        row = QHBoxLayout(bar)
        row.setContentsMargins(24, 12, 24, 12)
        row.setSpacing(12)

        self.pill = StatusPill("Disconnected", "idle")
        row.addWidget(self.pill, 0, Qt.AlignVCenter)

        self.device_label = QLabel("No phone")
        self.device_label.setStyleSheet("font-weight: 600;")
        row.addWidget(self.device_label, 0, Qt.AlignVCenter)

        self.view_label = QLabel("")
        self.view_label.setObjectName("Muted")
        row.addWidget(self.view_label, 0, Qt.AlignVCenter)
        row.addStretch(1)

        self.screenshot_button = icon_button("camera", "Save a screenshot (Ctrl+Shift+S).")
        self.record_button = icon_button("record", "Record the screen (Ctrl+Shift+R).")
        row.addWidget(self.screenshot_button)
        row.addWidget(self.record_button)

        self.start_button = primary_button("Start session", "play")
        self.stop_button = secondary_button("Stop", "stop")
        self.stop_button.setEnabled(False)
        row.addWidget(self.start_button)
        row.addWidget(self.stop_button)
        return bar

    def _build_actions(self) -> None:
        """Keyboard shortcuts. The sidebar replaces the old menu bar."""
        actions = [
            ("Exit", "Ctrl+Q", self.close),
            ("Refresh devices", "F5", self.refresh_devices),
            ("Connect", "Ctrl+K", self.connect_device),
            ("Disconnect", "Ctrl+D", self.disconnect_device),
            ("Start session", "Ctrl+Return", self.start_session),
            ("Stop session", "Shift+F5", self.stop_session),
            ("Fullscreen", "F11", self._toggle_fullscreen),
            ("Screenshot", "Ctrl+Shift+S", self.take_screenshot),
            ("Record", "Ctrl+Shift+R", self.start_recording),
            ("Logs", "Ctrl+L", lambda: self._go_to(5)),
            ("About", "", lambda: show_about(self)),
        ]
        self._actions = []
        for text, keys, slot in actions:
            action = QAction(text, self)
            if keys:
                action.setShortcut(QKeySequence(keys))
            action.triggered.connect(slot)
            self.addAction(action)
            self._actions.append(action)

    def _connect_signals(self) -> None:
        self.sidebar.navigated.connect(self._go_to)

        self.connect_page.refreshRequested.connect(self.refresh_devices)
        self.connect_page.connectRequested.connect(self.connect_device_with)
        self.connect_page.disconnectRequested.connect(self.disconnect_device)
        self.connect_page.pairRequested.connect(self.pair_device)
        self.connect_page.changed.connect(self._update_view_labels)

        self.display_page.savePresetRequested.connect(self.save_resolution_preset)
        self.display_page.deletePresetRequested.connect(self.delete_resolution_preset)
        self.display_page.refreshAppsRequested.connect(self.refresh_apps)
        self.display_page.changed.connect(self._update_view_labels)

        self.av_page.changed.connect(self._update_view_labels)
        self.control_page.changed.connect(self._update_view_labels)

        self.profiles_page.applyRequested.connect(self.apply_profile)
        self.profiles_page.saveRequested.connect(self.save_profile)
        self.profiles_page.deleteRequested.connect(self.delete_profile)
        self.profiles_page.selectionChanged.connect(self._on_profile_selected)
        self.settings_page.resetRequested.connect(self.reset_settings)
        self.settings_page.themeChanged.connect(self.apply_theme)
        self.settings_page.logRequested.connect(lambda: self._go_to(5))

        self.start_button.clicked.connect(self.start_session)
        self.stop_button.clicked.connect(self.stop_session)
        self.screenshot_button.clicked.connect(self.take_screenshot)
        self.record_button.clicked.connect(self.start_recording)

        self.runner.started.connect(self._on_session_started)
        self.runner.log_line.connect(self._on_log_line)
        self.runner.finished.connect(self._on_session_finished)
        self.runner.failed_to_start.connect(self._on_start_failed)

    # ------------------------------------------------------------------
    def _go_to(self, index: int) -> None:
        if 0 <= index < self.stack.count():
            self._page_index = index
            self.stack.setCurrentIndex(index)
            self.sidebar.set_current(index)

    def apply_theme(self, dark: bool) -> None:
        """Reload the stylesheet only. No window is created or rebuilt."""
        self._dark = bool(dark)
        prefs.save_theme(self._dark)
        app = QApplication.instance()
        if app is not None:
            theme.apply(app, self._dark)
        # Icons are pixmaps, so they need their colours again.
        theme.retint(self)
        self._restore_status()
        self._update_view_labels()

    def _restore_status(self) -> None:
        self.connect_page.status_label.setText(self._status_text)
        self.connect_page.set_devices(self._devices)
        if self.connected_serial:
            self.connect_page.select_serial(self.connected_serial)
            state = "live" if self.runner.is_running() else "connected"
            self.pill.set_state(state, "Live" if state == "live" else "Connected")
        else:
            self.pill.set_state("idle", "Disconnected")

    # ------------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------------
    def collect_settings(self) -> dict:
        values = {}
        for part in (
            self.connect_page.values(),
            self.display_page.values(),
            self.av_page.values(),
            self.control_page.values(),
            self.settings_page.values(),
        ):
            values.update(part)
        values["last_profile"] = self.profiles_page.current()
        return values

    def apply_to_ui(self, values: dict) -> None:
        self.connect_page.set_values(values)
        self.display_page.rebuild_presets(values.get("custom_resolutions", []))
        self.display_page.set_values(values)
        self.av_page.set_values(values)
        self.control_page.set_values(values)
        self.settings_page.set_values(values)
        self._update_view_labels()

    def _update_view_labels(self) -> None:
        values = self.collect_settings()
        width, height = resolve_size(values)
        mode = "Virtual" if values.get("display_mode") == "virtual" else "Mirror"
        if width and height:
            text = f"{width}x{height} px, {mode.lower()}"
        else:
            text = f"Phone size, {mode.lower()}"
        self.view_label.setText(text)
        self.device_label.setText(self.device_label_text or "No phone")
        if values.get("display_mode") == "virtual" and self.device_sdk and self.device_sdk < 29:
            self.display_page.show_virtual_warning(True)

    def reset_settings(self) -> None:
        answer = QMessageBox.question(
            self, APP_NAME, "Reset all settings to their default values?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if answer == QMessageBox.Yes:
            self.config.reset()
            self.apply_to_ui(self.config.values)
            self._status_text = "Settings reset."
            self.connect_page.status_label.setText(self._status_text)
            self.config.save()

    # ------------------------------------------------------------------
    # Devices
    # ------------------------------------------------------------------
    def refresh_devices(self) -> None:
        # One refresh at a time: a second click while adb runs must do nothing.
        if self._refreshing:
            return
        self._refreshing = True
        self.connect_page.set_refreshing(True)
        self._status_text = "Searching for phones..."
        self.connect_page.status_label.setText(self._status_text)
        run_async(self.adb.list_devices, self._on_devices, self._on_adb_error)

    def _on_devices(self, devices: list[dict]) -> None:
        self._refreshing = False
        self.connect_page.set_refreshing(False)
        self._devices = list(devices)
        self.connect_page.set_devices(self._devices)
        serial = self.connected_serial or self.config.get("last_serial", "")
        if serial:
            self.connect_page.select_serial(serial)
        self._status_text = self.connect_page.status_label.text()
        self._update_actions()

    def _on_adb_error(self, message: str) -> None:
        self._refreshing = False
        self.connect_page.set_refreshing(False)
        self.connect_page.set_disconnected(message)
        self.pill.set_state("error", "No phone")
        self._status_text = message
        LOG.warning("ADB error: %s", message)

    # -- apps on a virtual display --------------------------------------
    def refresh_apps(self) -> None:
        """Read the app list from the phone in a worker thread."""
        if self._apps_loading:
            return
        serial = self.connected_serial or self.connect_page.current_serial()
        if not serial:
            self.display_page.set_apps(
                [], "Connect a phone to load the apps."
            )
            return
        include_system = self.display_page.system_apps.isChecked()
        self._apps_loading = True
        self.display_page.set_apps_loading(True)
        self._status_text = "Reading the app list..."
        self.connect_page.status_label.setText(self._status_text)

        def work():
            apps = self.adb.list_apps(serial, include_system)
            return apps, self.adb.home_package(serial)

        run_async(work, self._on_apps, self._on_apps_error)

    def _on_apps(self, result) -> None:
        apps, home = result
        self._apps_loading = False
        self.home_package = home or ""
        self.display_page.set_apps_loading(False)
        self.display_page.set_apps(apps)
        note = f"App list: {len(apps)} apps."
        if home:
            note += f" Home is {home}."
        self._append_log(note)
        self._update_view_labels()

    def _on_apps_error(self, message: str) -> None:
        self._apps_loading = False
        self.display_page.set_apps_loading(False)
        self.display_page.set_apps([], f"Cannot read the app list. {message}")
        LOG.warning("App list failed: %s", message)

    def _resolve_virtual_app(self, settings: dict) -> dict:
        """Turn "home" into the launcher package of this phone."""
        if settings.get("display_mode") != "virtual":
            return settings
        if settings.get("vd_app") == "home":
            settings["vd_app"] = self.home_package
            if self.home_package:
                self._append_log(f"Home / Launcher app: {self.home_package}")
            else:
                self._append_log(
                    "Home / Launcher package not known yet. Use Refresh app list."
                )
        if not settings.get("vd_app"):
            self._append_log(
                "No app chosen for the new display. The new screen can stay blank."
            )
            self.display_page.show_virtual_warning(True)
        return settings

    def connect_device(self) -> None:
        self.connect_page.connect_button.click()

    def connect_device_with(self, mode: str, ip: str, port: int, serial: str) -> None:
        if mode == "usb":
            if not serial:
                QMessageBox.warning(
                    self, APP_NAME,
                    "No phone found. Enable USB debugging on the phone and reconnect.",
                )
                return
            self._finish_connect(serial)
            return

        if not re.match(r"^\d{1,3}(\.\d{1,3}){3}$", ip):
            QMessageBox.warning(
                self, APP_NAME, "Enter a valid IP address, for example 192.168.1.20."
            )
            return

        self._status_text = f"Connecting to {ip}:{port}..."
        self.connect_page.status_label.setText(self._status_text)
        self.pill.set_state("warning", "Connecting")

        def work():
            notes = []
            devices = self.adb.list_devices()
            usb = next(
                (d for d in devices if ":" not in d["serial"] and d["state"] == "device"),
                None,
            )
            if usb:
                notes.append(self.adb.enable_tcpip(usb["serial"], port))
                time.sleep(1.2)
            notes.append(self.adb.connect(ip, port))
            return notes

        run_async(work, lambda notes: self._on_wifi_connected(ip, port, notes),
                  self._on_adb_error)

    def _on_wifi_connected(self, ip: str, port: int, notes: list[str]) -> None:
        for line in notes:
            self._append_log(line)
        self._finish_connect(f"{ip}:{port}")

    def _finish_connect(self, serial: str) -> None:
        self.connected_serial = serial
        self._status_text = f"Connected to {serial}."
        self.connect_page.status_label.setText(self._status_text)
        self.connect_page.set_connected(self._status_text)
        self.pill.set_state("connected", "Connected")
        run_async(
            lambda: self.adb.device_info(serial),
            lambda info: self._on_device_info(serial, info),
            self._on_adb_error,
        )

    def _on_device_info(self, serial: str, info: dict) -> None:
        self.device_sdk = int(info.get("sdk") or 0)
        model = info.get("model") or serial
        version = info.get("android") or "?"
        self.device_label_text = (
            f"{model} (Android {version})" if info.get("android") else model
        )
        self.device_label.setText(self.device_label_text)
        self._status_text = f"Connected: {model}, Android {version}."
        self.connect_page.set_connected(self._status_text)
        self.pill.set_state("connected", "Connected")
        self.config.values["last_serial"] = serial
        self.display_page.show_virtual_warning(bool(self.device_sdk and self.device_sdk < 29))
        self._update_actions()
        self.refresh_apps()

    def pair_device(self) -> None:
        dialog = PairDialog(self.connect_page.ip_edit.text().strip(), self)
        if not dialog.exec_():
            return
        ip, port, code = dialog.values()
        self._status_text = f"Pairing with {ip}:{port}..."
        self.connect_page.status_label.setText(self._status_text)
        run_async(lambda: self.adb.pair(ip, port, code), self._on_paired, self._on_adb_error)

    def _on_paired(self, message: str) -> None:
        self._append_log(message)
        self._status_text = "Pairing done. Enter the phone IP address and click Connect."
        self.connect_page.status_label.setText(self._status_text)
        self.pill.set_state("connected", "Paired")

    def disconnect_device(self) -> None:
        self.stop_session()
        serial = self.connected_serial
        if serial and ":" in serial:
            try:
                self.adb.disconnect(serial)
            except AdbError as exc:
                LOG.warning("Disconnect failed: %s", exc)
        self.connected_serial = ""
        self.device_sdk = 0
        self.device_label_text = ""
        self.device_label.setText("No phone")
        self._status_text = "Disconnected."
        self.connect_page.set_disconnected(self._status_text)
        self._update_actions()

    def _append_log(self, line: str) -> None:
        LOG.info("%s", line)
        self.logs_page.append(line)

    def _check_scrcpy_version(self) -> None:
        """Log the bundled scrcpy version. A virtual display needs scrcpy 3.x."""
        run_async(bundled_scrcpy_version, self._on_scrcpy_version,
                  lambda message: LOG.warning("Version check failed: %s", message))

    def _on_scrcpy_version(self, version: str) -> None:
        self._append_log(f"Bundled scrcpy: {version or 'not found'}")
        if not scrcpy_supports_virtual_display(version):
            self.display_page.show_scrcpy_note(
                "Virtual display options need scrcpy 3.0 or later. Update the "
                "scrcpy files in the app folder."
            )

    def _on_log_line(self, line: str) -> None:
        self._append_log(line)
        low = line.lower()
        if "cannot create launch intent" in low:
            self.display_page.show_virtual_warning(True)
            self._append_log(
                "This app has no window that can open on a second display. "
                "Choose another app, or use Mirror mode."
            )

    def show_log(self) -> None:
        self._go_to(5)

    # ------------------------------------------------------------------
    # Session
    # ------------------------------------------------------------------
    def start_session(self) -> None:
        if self.runner.is_running():
            self._status_text = "A session is already running."
            self.connect_page.status_label.setText(self._status_text)
            return
        settings = self._resolve_virtual_app(self.collect_settings())
        width, height = resolve_size(settings)
        if settings.get("display_mode") == "virtual":
            error = validate_size(width, height)
            if error:
                QMessageBox.warning(self, APP_NAME, error)
                return
        serial = self.connected_serial or self.connect_page.current_serial()
        if not serial:
            QMessageBox.warning(
                self, APP_NAME,
                "No phone found. Enable USB debugging on the phone and reconnect.",
            )
            return

        if settings.get("display_mode") == "virtual":
            if self.device_sdk and self.device_sdk < 29:
                answer = QMessageBox.question(
                    self, APP_NAME,
                    "Virtual display needs Android 10 or later.\n\n"
                    "This phone is older. Switch to Mirror mode?",
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes,
                )
                if answer != QMessageBox.Yes:
                    return
                self.display_page.set_mode("mirror")
                settings = self.collect_settings()

        if not self.device_sdk:
            run_async(
                lambda: self.adb.device_info(serial),
                lambda info: self._start_after_info(serial, info),
                self._on_adb_error,
            )
            return
        self._start_session_with(serial, settings)

    def _start_after_info(self, serial: str, info: dict) -> None:
        self.device_sdk = int(info.get("sdk") or 0)
        self._start_session_with(
            serial, self._resolve_virtual_app(self.collect_settings())
        )

    def _start_session_with(self, serial: str, settings: dict) -> None:
        """Add the mirror crop when the user asked for it, then start scrcpy."""
        if settings.get("display_mode") != "mirror" or not settings.get("mirror_fill_crop"):
            self._start_with(serial, settings)
            return
        run_async(
            lambda: self.adb.physical_size(serial),
            lambda size: self._on_mirror_crop_size(serial, settings, size),
            lambda message: self._on_mirror_crop_error(serial, settings, message),
        )

    def _on_mirror_crop_size(self, serial: str, settings: dict, size) -> None:
        width, height = size
        native_w, native_h = native_size()
        ratio = native_w / native_h if native_h else 16 / 10
        crop = crop_for_fill(width, height, ratio)
        if not crop:
            text = (
                "Cannot crop this phone screen to the window shape. "
                "Mirror starts without the crop."
            )
            self._append_log(text)
            QMessageBox.warning(self, APP_NAME, text)
        else:
            settings["mirror_crop"] = crop
            self._append_log(
                f"Fill screen crop: --crop={crop} (phone size {width}x{height})"
            )
        self._start_with(serial, settings)

    def _on_mirror_crop_error(self, serial: str, settings: dict, message: str) -> None:
        text = "Cannot read the phone screen size. Mirror starts without the crop."
        self._append_log(f"{text} {message}")
        QMessageBox.warning(self, APP_NAME, text)
        self._start_with(serial, settings)

    def _start_with(self, serial: str, settings: dict) -> None:
        self._session_virtual = settings.get("display_mode") == "virtual"
        self.display_page.show_virtual_warning(False)
        try:
            self.runner.start(settings, serial, self.record_path)
        except RuntimeError as exc:
            QMessageBox.warning(self, APP_NAME, str(exc))
            return
        self._status_text = "Starting the phone window..."
        self.connect_page.status_label.setText(self._status_text)

    def _on_session_started(self, command: list[str]) -> None:
        # The exact command line, so any problem can be read in the Logs page.
        self._append_log(f"scrcpy: {command_line(command)}")
        self._status_text = "Session running."
        self.connect_page.status_label.setText(self._status_text)
        self.pill.set_state("live", "Live")
        self._update_actions()

    def _on_start_failed(self, message: str) -> None:
        self._status_text = message
        self.connect_page.status_label.setText(message)
        self.pill.set_state("error", "Error")
        self.record_path = ""
        self._update_actions()
        QMessageBox.warning(self, APP_NAME, message)

    def _on_session_finished(self, code: int) -> None:
        if self._restart_for_recording:
            self._restart_for_recording = False
            self._stopping = False
            self.start_session()
            return
        if self._stopping:
            self._stopping = False
            self._status_text = "Session stopped."
            self.pill.set_state("connected" if self.connected_serial else "idle",
                                "Connected" if self.connected_serial else "Disconnected")
        elif code != 0:
            message = self.runner.last_exit_error(code)
            if self._session_virtual:
                message += (
                    "\n\nThis phone or Android version may not support apps on a "
                    "virtual display. Try Mirror mode."
                )
                self.display_page.show_virtual_warning(True)
            self._status_text = message
            self.pill.set_state("error", "Error")
            self._append_log(message)
            QMessageBox.warning(self, APP_NAME, message)
            self.show_log()
        else:
            self._status_text = "Session ended."
            self.pill.set_state("connected" if self.connected_serial else "idle",
                                "Connected" if self.connected_serial else "Disconnected")
        self.connect_page.status_label.setText(self._status_text)
        self.record_path = ""
        self._update_actions()

    def stop_session(self) -> None:
        if not self.runner.is_running():
            return
        self._stopping = True
        self._status_text = "Stopping..."
        self.connect_page.status_label.setText(self._status_text)
        self.runner.stop()

    # ------------------------------------------------------------------
    # Screenshot and recording
    # ------------------------------------------------------------------
    def take_screenshot(self) -> None:
        serial = self.connected_serial or self.connect_page.current_serial()
        if not serial:
            QMessageBox.warning(
                self, APP_NAME,
                "No phone found. Enable USB debugging on the phone and reconnect.",
            )
            return
        folder = (
            self.settings_page.screenshot_edit.text().strip()
            or str(default_screenshot_dir())
        )
        default = Path(folder) / time.strftime("screenshot_%Y%m%d_%H%M%S.png")
        path, _ = QFileDialog.getSaveFileName(
            self, "Save screenshot", str(default), "PNG image (*.png)"
        )
        if not path:
            return
        run_async(
            lambda: self.adb.screencap(serial, Path(path)),
            lambda saved: self._on_screenshot_saved(Path(saved)),
            self._on_capture_error,
        )

    def _on_screenshot_saved(self, path: Path) -> None:
        self._append_log(f"Screenshot saved to {path}")

    def start_recording(self) -> None:
        serial = self.connected_serial or self.connect_page.current_serial()
        if not serial:
            QMessageBox.warning(
                self, APP_NAME,
                "No phone found. Enable USB debugging on the phone and reconnect.",
            )
            return
        folder = (
            self.settings_page.record_edit.text().strip()
            or str(default_screenshot_dir())
        )
        default = Path(folder) / time.strftime("recording_%Y%m%d_%H%M%S.mp4")
        path, _ = QFileDialog.getSaveFileName(
            self, "Record screen to", str(default), "MP4 video (*.mp4)"
        )
        if not path:
            return
        self.record_path = path
        if self.runner.is_running():
            self._restart_for_recording = True
            self._stopping = True
            self.runner.stop()
            return
        self.start_session()

    def _on_capture_error(self, message: str) -> None:
        self._status_text = message
        self.connect_page.status_label.setText(message)
        QMessageBox.warning(self, APP_NAME, message)

    # ------------------------------------------------------------------
    # Resolution presets
    # ------------------------------------------------------------------
    def save_resolution_preset(self) -> None:
        width, height = self.display_page.current_size()
        error = validate_size(width, height)
        if error:
            QMessageBox.warning(self, APP_NAME, error)
            return
        name, ok = QInputDialog.getText(
            self, APP_NAME, f"Name for the preset {width}x{height}:"
        )
        name = name.strip()
        if not ok or not name:
            return
        presets = [
            p for p in self.config.get("custom_resolutions", []) if p.get("name") != name
        ]
        presets.append({"name": name, "width": width, "height": height})
        self.config.values["custom_resolutions"] = presets
        self.display_page.rebuild_presets(presets, select=name)
        self._update_view_labels()
        self.config.save()

    def delete_resolution_preset(self) -> None:
        selected = self.display_page.selected_custom_resolution()
        if not selected:
            QMessageBox.information(self, APP_NAME, "Select a saved preset first.")
            return
        answer = QMessageBox.question(
            self, APP_NAME, f"Delete the preset \"{selected['name']}\"?"
        )
        if answer != QMessageBox.Yes:
            return
        presets = [
            p for p in self.config.get("custom_resolutions", [])
            if p.get("name") != selected["name"]
        ]
        self.config.values["custom_resolutions"] = presets
        self.display_page.rebuild_presets(presets)
        self.config.save()

    # ------------------------------------------------------------------
    # Profiles
    # ------------------------------------------------------------------
    def _refresh_profile_list(self, select: str = "") -> None:
        current = select or self.config.get("last_profile", "Default")
        self.profiles_page.set_profiles(
            self.profiles.names(), current, list(BUILTIN_PROFILES)
        )
        self._update_actions()

    def _on_profile_selected(self, name: str) -> None:
        self.profiles_page.delete_button.setEnabled(
            bool(name) and not self.profiles.is_builtin(name)
        )

    def apply_profile(self, name: str) -> None:
        if not name:
            return
        keep = {
            key: self.config.values.get(key)
            for key in ("connection_mode", "wifi_ip", "wifi_port", "last_serial",
                        "screenshot_dir", "record_dir")
        }
        merged = dict(DEFAULTS)
        merged.update(self.profiles.get(name))
        merged.update(keep)
        self.apply_to_ui(merged)
        self.config.update({key: merged[key] for key in DEFAULTS})
        self.config.values["last_profile"] = name
        self._status_text = f"Profile \"{name}\" loaded."
        self.connect_page.status_label.setText(self._status_text)

    def save_profile(self) -> None:
        name, ok = QInputDialog.getText(self, APP_NAME, "Profile name:")
        name = name.strip()
        if not ok or not name:
            return
        if self.profiles.is_builtin(name):
            QMessageBox.warning(
                self, APP_NAME,
                "This name is used by a built-in profile. Choose another name.",
            )
            return
        self.profiles.save_profile(name, self.collect_settings())
        self._refresh_profile_list(select=name)

    def delete_profile(self) -> None:
        name = self.profiles_page.current()
        if not name:
            return
        if self.profiles.is_builtin(name):
            QMessageBox.information(
                self, APP_NAME, "Built-in profiles cannot be deleted."
            )
            return
        answer = QMessageBox.question(self, APP_NAME, f"Delete the profile \"{name}\"?")
        if answer != QMessageBox.Yes:
            return
        self.profiles.delete(name)
        self._refresh_profile_list()

    # ------------------------------------------------------------------
    # Misc
    # ------------------------------------------------------------------
    def _toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    def _update_actions(self) -> None:
        running = self.runner.is_running()
        self.start_button.setEnabled(not running)
        self.stop_button.setEnabled(running)
        self.record_button.setToolTip(
            "Stop recording (Ctrl+Shift+R)." if running and self.record_path
            else "Record the screen (Ctrl+Shift+R)."
        )

    def closeEvent(self, event) -> None:
        self.stop_session()
        values = self.collect_settings()
        values["last_profile"] = self.profiles_page.current()
        self.config.update(values)
        self.config.save()
        super().closeEvent(event)
