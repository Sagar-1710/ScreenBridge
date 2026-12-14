"""Render the interface kit to a PNG for review."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PyQt5.QtCore import QTimer  # noqa: E402
from PyQt5.QtWidgets import (  # noqa: E402
    QApplication,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

from ui import theme  # noqa: E402
from ui.widgets import (  # noqa: E402
    Card,
    ComboBox,
    DeviceCard,
    LineEdit,
    Page,
    SegmentedControl,
    Sidebar,
    SliderRow,
    SpinBox,
    StatusPill,
    ToggleRow,
    danger_button,
    icon_button,
    primary_button,
    secondary_button,
)


class Preview(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ScreenBridge interface kit")
        self.resize(1100, 800)
        self.setMinimumSize(820, 560)

        central = QWidget()
        central.setObjectName("Root")
        row = QHBoxLayout(central)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)

        self.sidebar = Sidebar()
        row.addWidget(self.sidebar)

        page = Page("Interface kit", "Cards, switches, inputs and buttons used across the app.")
        row.addWidget(page, 1)

        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(16)
        page.add_layout(grid)

        # -- Devices ----------------------------------------------------
        devices = Card("Device", "Select the phone to use.")
        first = DeviceCard("Pixel 7", "Android 14  -  USB")
        first.setChecked(True)
        devices.add(first)
        devices.add(DeviceCard("Galaxy S22", "Android 13  -  Wi-Fi 192.168.1.24"))
        pills = QHBoxLayout()
        pills.setSpacing(8)
        for text, state in (("Connected", "connected"), ("Mirroring", "live"),
                            ("Disconnected", "idle"), ("Error", "error")):
            pills.addWidget(StatusPill(text, state))
        pills.addStretch(1)
        devices.add_layout(pills)
        devices.add(secondary_button("Connect", "plug"))
        grid.addWidget(devices, 0, 0)

        # -- Connection mode -------------------------------------------
        mode = Card("Connection mode", "USB is the fastest. Wi-Fi needs the same network.")
        segmented = SegmentedControl(["USB", "Wi-Fi"])
        mode.add(segmented)
        mode.add(ToggleRow("Keep the phone awake", "The phone does not sleep during a session.", True))
        mode.add(ToggleRow("Show touches", "Draw a circle where the phone registers a touch."))
        grid.addWidget(mode, 1, 0)

        # -- Inputs -----------------------------------------------------
        inputs = Card("Video quality", "Higher values use more bandwidth.")
        bitrate = SliderRow("Bit rate", ["4 Mbps", "8 Mbps", "16 Mbps", "32 Mbps"],
                            helper="Sharpness of the picture.")
        bitrate.setValue("8 Mbps")
        inputs.add(bitrate)
        fps = SliderRow("Frame rate", ["30 FPS", "60 FPS", "90 FPS"],
                        helper="Smoothness of motion.")
        fps.setValue("60 FPS")
        inputs.add(fps)
        codec_row = QHBoxLayout()
        codec_row.setSpacing(10)
        codec_row.addWidget(QLabel("Codec"))
        combo = ComboBox()
        combo.set_items(["H.264", "H.265"])
        codec_row.addWidget(combo, 1)
        codec_row.addWidget(QLabel("Buffer"))
        spin = SpinBox()
        spin.setRange(10, 500)
        spin.setValue(50)
        spin.setSuffix(" ms")
        codec_row.addWidget(spin)
        inputs.add_layout(codec_row)
        path_row = QHBoxLayout()
        path_row.setSpacing(10)
        path_row.addWidget(QLabel("Folder"))
        path = LineEdit()
        path.setPlaceholderText("C:\\Users\\You\\Pictures")
        path_row.addWidget(path, 1)
        path_row.addWidget(secondary_button("Browse...", "folder"))
        inputs.add_layout(path_row)
        grid.addWidget(inputs, 0, 1, 2, 1)

        # -- Buttons ----------------------------------------------------
        buttons = Card("Buttons", "One accent colour for the main action.")
        row1 = QHBoxLayout()
        row1.setSpacing(10)
        row1.addWidget(primary_button("Start Mirroring", "play"))
        row1.addWidget(secondary_button("Screenshot", "camera"))
        row1.addWidget(icon_button("refresh", "Refresh the device list"))
        row1.addWidget(danger_button("Disconnect", "power"))
        row1.addStretch(1)
        buttons.add_layout(row1)
        text_row = QHBoxLayout()
        text_row.setSpacing(10)
        text_row.addWidget(QLabel("Rounded input:"))
        edit = LineEdit()
        edit.setPlaceholderText("192.168.1.20")
        text_row.addWidget(edit, 1)
        buttons.add_layout(text_row)
        grid.addWidget(buttons, 2, 0, 1, 2)

        grid.setRowStretch(3, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        self.setCentralWidget(central)


def main() -> int:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/screenshots/ui_kit.png")
    app = QApplication(sys.argv)
    theme.apply(app, dark=True)
    window = Preview()
    window.show()

    def capture():
        target.parent.mkdir(parents=True, exist_ok=True)
        window.grab().save(str(target), "PNG")
        print("wrote", target, target.stat().st_size)
        app.quit()

    QTimer.singleShot(1200, capture)
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
