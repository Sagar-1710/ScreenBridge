"""Connect page: pick a phone over USB or Wi-Fi."""

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import QButtonGroup, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ui.widgets import (
    Card,
    ComboBox,
    DeviceCard,
    LineEdit,
    Page,
    SegmentedControl,
    SpinBox,
    primary_button,
    secondary_button,
)


class ConnectPage(Page):
    refreshRequested = pyqtSignal()
    connectRequested = pyqtSignal(str, str, int, str)  # mode, ip, port, serial
    disconnectRequested = pyqtSignal()
    pairRequested = pyqtSignal()
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(
            "Connect",
            "Plug in a phone with USB debugging on, or connect over Wi-Fi.",
            parent,
        )
        self._serial = ""
        self._devices: list[dict] = []

        # -- Connection mode -----------------------------------------
        mode_card = Card(
            "Connection",
            "USB uses the cable. Wi-Fi needs Wireless debugging on the phone.",
        )
        self.mode = SegmentedControl([("USB", "usb"), ("Wi-Fi", "wifi")])
        self.mode.setMinimumWidth(190)
        mode_card.add_row(self.mode, None)

        self.connect_button = primary_button("Connect", "plug")
        self.disconnect_button = secondary_button("Disconnect", "power")
        self.disconnect_button.setEnabled(False)
        mode_card.add_row(
            None, self.disconnect_button, self.connect_button, stretch_last=False
        )
        self.status_label = QLabel("Searching for devices...")
        self.status_label.setObjectName("Helper")
        self.status_label.setWordWrap(True)
        mode_card.add(self.status_label)
        self.add(mode_card)

        # -- Device list ---------------------------------------------
        self.devices_card = Card("Devices", "Phones that the bundled adb can see.")
        self.refresh_button = secondary_button(
            "Refresh", "refresh", "Search for devices again (F5)."
        )
        self.refresh_button.clicked.connect(self.refreshRequested)
        self.devices_card.add_action(self.refresh_button)

        self._device_holder = QWidget()
        self._device_layout = QVBoxLayout(self._device_holder)
        self._device_layout.setContentsMargins(0, 0, 0, 0)
        self._device_layout.setSpacing(8)
        self.devices_card.add(self._device_holder)

        self._empty_label = QLabel(
            "No phone found. Connect the USB cable and enable USB debugging "
            "in the phone developer options."
        )
        self._empty_label.setObjectName("Helper")
        self._empty_label.setWordWrap(True)
        self.devices_card.add(self._empty_label)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self.add(self.devices_card)

        # -- Wi-Fi fields --------------------------------------------
        self.wifi_card = Card(
            "Wi-Fi",
            "Android 11 and later: tap Pair device with pairing code on the phone first.",
        )
        self.ip_edit = LineEdit()
        self.ip_edit.setPlaceholderText("192.168.1.20")
        self.ip_edit.setMaxLength(39)
        self.ip_edit.setToolTip("IP address shown on the phone in the Wi-Fi settings.")
        self.port_spin = SpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(5555)
        self.port_spin.setMinimumWidth(96)
        self.port_spin.setToolTip("Port for adb connect. The default is 5555.")
        pair = secondary_button("Pair code...", "lock", "Pair with a code from the phone.")

        ip_label = QLabel("IP address")
        ip_label.setObjectName("FieldLabel")
        ip_label.setFixedWidth(84)
        port_label = QLabel("Port")
        port_label.setObjectName("FieldLabel")
        port_label.setFixedWidth(84)

        self.wifi_card.add_row(ip_label, self.ip_edit, stretch_last=False)
        self.wifi_card.add_row(port_label, self.port_spin, None, pair, stretch_last=False)
        self.add(self.wifi_card)
        self.add_stretch()

        # -- Signals -------------------------------------------------
        self.mode.changed.connect(self._on_mode_changed)
        self.connect_button.clicked.connect(self._emit_connect)
        self.disconnect_button.clicked.connect(self.disconnectRequested)
        pair.clicked.connect(self.pairRequested)
        self._update_mode()

    # ------------------------------------------------------------------
    def set_refreshing(self, refreshing: bool) -> None:
        """Disable the Refresh button while adb is busy."""
        self.refresh_button.setEnabled(not refreshing)
        self.refresh_button.setText("Searching..." if refreshing else "Refresh")

    def _emit_connect(self) -> None:
        serial = self.current_serial()
        self.connectRequested.emit(
            self.mode.currentData(), self.ip_edit.text().strip(),
            self.port_spin.value(), serial,
        )

    def _on_mode_changed(self, _index: int) -> None:
        self._update_mode()
        self.changed.emit()

    def _update_mode(self) -> None:
        wifi = self.mode.currentData() == "wifi"
        for widget in (self.ip_edit, self.port_spin, self.wifi_card):
            widget.setEnabled(wifi)
        if wifi and not self.ip_edit.text().strip():
            self.status_label.setText("Enter the phone IP address, then click Connect.")

    # ------------------------------------------------------------------
    def set_devices(self, devices: list[dict]) -> None:
        self._devices = list(devices)
        while self._device_layout.count():
            item = self._device_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                self._group.removeButton(widget)
                widget.deleteLater()
        self._empty_label.setVisible(not devices)
        self.devices_card.setVisible(True)

        for index, device in enumerate(devices):
            serial = device["serial"]
            name = device.get("model") or serial
            meta = serial
            if device["state"] != "device":
                meta = f"{serial} - {device['state']}"
            card = DeviceCard(name, meta)
            card.setProperty("serial", serial)
            self._group.addButton(card, index)
            self._device_layout.addWidget(card)
            if serial == self._serial:
                card.setChecked(True)
        if devices and not self._serial:
            first = self._device_layout.itemAt(0).widget()
            if first is not None:
                first.setChecked(True)
                self._serial = first.property("serial") or ""

        states = [device["state"] for device in devices]
        if not devices:
            self.status_label.setText(
                "No phone found. Enable USB debugging on the phone and reconnect."
            )
        elif "unauthorized" in states:
            self.status_label.setText(
                "Phone is unauthorized. Unlock it and approve the USB debugging prompt."
            )
        elif "offline" in states:
            self.status_label.setText("Phone is offline. Replug the USB cable.")
        else:
            self.status_label.setText("Phone found. Click Connect.")

    def select_serial(self, serial: str) -> None:
        self._serial = serial
        for index in range(self._device_layout.count()):
            card = self._device_layout.itemAt(index).widget()
            if card is not None and card.property("serial") == serial:
                card.setChecked(True)

    def current_serial(self) -> str:
        button = self._group.checkedButton()
        if button is not None:
            return button.property("serial") or ""
        return ""

    # ------------------------------------------------------------------
    def set_connected(self, text: str) -> None:
        self.status_label.setText(text)
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(True)

    def set_disconnected(self, text: str = "Not connected.") -> None:
        self.status_label.setText(text)
        self.connect_button.setEnabled(True)
        self.disconnect_button.setEnabled(False)

    # ------------------------------------------------------------------
    def values(self) -> dict:
        return {
            "connection_mode": self.mode.currentData(),
            "wifi_ip": self.ip_edit.text().strip(),
            "wifi_port": self.port_spin.value(),
            "last_serial": self.current_serial(),
        }

    def set_values(self, values: dict) -> None:
        mode = "wifi" if values.get("connection_mode") == "wifi" else "usb"
        index = 0 if mode == "usb" else 1
        self.mode.setCurrentIndex(index)
        self.ip_edit.setText(values.get("wifi_ip", ""))
        self.port_spin.setValue(int(values.get("wifi_port") or 5555))
        self._update_mode()
