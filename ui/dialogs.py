"""Dialogs: pairing and About. Both use the app theme."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QSpinBox,
    QVBoxLayout,
)

from core.paths import APP_NAME, APP_VERSION
from ui import build_info
from ui.widgets import Page, primary_button, secondary_button


class PairDialog(QDialog):
    def __init__(self, ip: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Pair with phone")
        self.setModal(True)
        self.setMinimumWidth(430)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        info = QLabel(
            "On the phone, open Settings > Developer options > Wireless debugging. "
            "Tap \"Pair device with pairing code\" and copy the address and the code."
        )
        info.setObjectName("Helper")
        info.setWordWrap(True)
        layout.addWidget(info)

        form = QFormLayout()
        form.setHorizontalSpacing(12)
        form.setVerticalSpacing(10)
        self.ip_edit = QLineEdit(ip)
        self.ip_edit.setPlaceholderText("192.168.1.20")
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(37123)
        self.port_spin.setButtonSymbols(QSpinBox.NoButtons)
        self.code_edit = QLineEdit()
        self.code_edit.setMaxLength(8)
        self.code_edit.setPlaceholderText("123456")
        form.addRow("IP address", self.ip_edit)
        form.addRow("Pairing port", self.port_spin)
        form.addRow("Pairing code", self.code_edit)
        layout.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        cancel = secondary_button("Cancel")
        ok = primary_button("Pair")
        cancel.clicked.connect(self.reject)
        ok.clicked.connect(self._check)
        ok.setDefault(True)
        buttons.addWidget(cancel)
        buttons.addWidget(ok)
        layout.addLayout(buttons)

    def _check(self) -> None:
        if not self.ip_edit.text().strip() or not self.code_edit.text().strip():
            QMessageBox.warning(
                self, APP_NAME, "Enter the IP address and the pairing code."
            )
            return
        self.accept()

    def values(self) -> tuple[str, int, str]:
        return (
            self.ip_edit.text().strip(),
            self.port_spin.value(),
            self.code_edit.text().strip(),
        )


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"About {APP_NAME}")
        self.setModal(True)
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(10)

        title = QLabel(APP_NAME)
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        subtitle = QLabel(f"Version {APP_VERSION}")
        subtitle.setObjectName("Helper")
        layout.addWidget(subtitle)

        for text in (
            f"Build: {build_info.BUILD_STAMP}",
            f"Interface: {build_info.UI_LAYOUT}",
            "Uses scrcpy 5.1 and Android Debug Bridge (ADB) 37.0.4.",
            "scrcpy is made by Genymobile and is licensed under Apache 2.0.",
        ):
            label = QLabel(text)
            label.setObjectName("Helper")
            label.setWordWrap(True)
            layout.addWidget(label)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        close = primary_button("Close")
        close.clicked.connect(self.accept)
        buttons.addWidget(close)
        layout.addLayout(buttons)


def show_about(parent) -> None:
    AboutDialog(parent).exec_()
