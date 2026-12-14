"""Thin wrapper around the bundled adb.exe."""

import logging
import re
from pathlib import Path

from core.paths import adb_exe
from core.proc import ToolError, run_hidden

LOG = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 25

ADB_HINTS = {
    "unauthorized": (
        "Device is unauthorized. Unlock the phone and approve the "
        "\"Allow USB debugging\" prompt."
    ),
    "offline": "Device is offline. Replug the USB cable and try again.",
    "no devices": (
        "No device found. Enable USB debugging on the phone and reconnect."
    ),
    "not found": "ADB was not found in the app folder. Reinstall ScreenBridge.",
}


class AdbError(Exception):
    """A plain message that can be shown to the user."""


def _friendly(text: str) -> str:
    low = text.lower()
    for key, hint in ADB_HINTS.items():
        if key in low:
            return hint
    return text.strip() or "ADB command failed."


def _clean_label(text: str) -> str:
    """Remove the quotes and the resource prefix from a label value."""
    value = text.strip().strip('"')
    if value.startswith("res/"):
        return ""
    return value


class AdbManager:
    def __init__(self, adb_path: Path | None = None):
        self.adb_path = Path(adb_path) if adb_path else adb_exe()
        self.serial: str = ""

    # -- process helpers -------------------------------------------------
    def _run(self, args: list[str], timeout: float = DEFAULT_TIMEOUT,
             text: bool = True):
        """Every adb call goes through here: no console window, always a timeout."""
        if not self.adb_path.is_file():
            raise AdbError(ADB_HINTS["not found"])
        cmd = [str(self.adb_path)] + args
        try:
            return run_hidden(cmd, timeout=timeout, text=text)
        except ToolError as exc:
            LOG.warning("adb %s failed: %s", " ".join(args), exc)
            raise AdbError(str(exc))

    def _run_ok(self, args: list[str], timeout: float = DEFAULT_TIMEOUT) -> str:
        proc = self._run(args, timeout)
        out = (proc.stdout or "") + (proc.stderr or "")
        if proc.returncode != 0:
            raise AdbError(_friendly(out))
        return out.strip()

    # -- devices ---------------------------------------------------------
    def list_devices(self) -> list[dict]:
        out = self._run_ok(["devices"])
        devices = []
        for line in out.splitlines()[1:]:
            line = line.strip()
            if not line or line.startswith("*"):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            serial, state = parts[0], parts[1]
            devices.append({
                "serial": serial,
                "state": state,
                "model": self._model_for(serial) if state == "device" else "",
            })
        return devices

    def _model_for(self, serial: str) -> str:
        try:
            proc = self._run(["-s", serial, "shell", "getprop", "ro.product.model"], 10)
            return (proc.stdout or "").strip()
        except AdbError:
            return ""

    def device_info(self, serial: str) -> dict:
        """Android version and SDK level, plus the physical screen size."""
        info = {"model": "", "android": "", "sdk": 0, "width": 0, "height": 0}
        if not serial:
            return info
        try:
            proc = self._run(
                ["-s", serial, "shell",
                 "getprop ro.product.model; getprop ro.build.version.release; "
                 "getprop ro.build.version.sdk; wm size"],
                15,
            )
            lines = [line.strip() for line in (proc.stdout or "").splitlines() if line.strip()]
            if len(lines) >= 3:
                info["model"], info["android"] = lines[0], lines[1]
                try:
                    info["sdk"] = int(lines[2])
                except ValueError:
                    info["sdk"] = 0
            for line in lines:
                match = re.search(r"(\d+)x(\d+)", line)
                if match:
                    info["width"] = int(match.group(1))
                    info["height"] = int(match.group(2))
                    break
        except AdbError as exc:
            LOG.warning("Cannot read device info: %s", exc)
        return info

    def physical_size(self, serial: str) -> tuple[int, int]:
        """The physical screen size from "wm size", for example (1080, 2408).

        This only reads the size. It never changes the phone display.
        """
        args = ["-s", serial, "shell", "wm", "size"] if serial else [
            "shell", "wm", "size"
        ]
        out = self._run_ok(args, 15)
        for line in out.splitlines():
            match = re.search(r"(\d+)x(\d+)", line)
            if match:
                return int(match.group(1)), int(match.group(2))
        return 0, 0

    # -- apps ------------------------------------------------------------
    def list_packages(self, serial: str, include_system: bool = False) -> list[str]:
        """Third-party packages, or every package with include_system."""
        args = ["-s", serial, "shell", "pm", "list", "packages"] if serial else [
            "shell", "pm", "list", "packages"
        ]
        if not include_system:
            args.append("-3")
        out = self._run_ok(args, 40)
        packages = set()
        for line in out.splitlines():
            line = line.strip()
            if line.startswith("package:"):
                name = line.split(":", 1)[1].strip()
                if name:
                    packages.add(name)
        return sorted(packages)

    def app_labels(self, serial: str, packages: list[str]) -> dict[str, str]:
        """App labels, where the phone gives them. Empty dict when it does not."""
        if not packages:
            return {}
        # Some phones and Android builds do not expose the label text. Probe one
        # package first, so that a refresh does not wait for nothing.
        if not self._label_for(serial, packages[0]):
            return {}
        names = packages[:60]
        script = (
            'for p in ' + " ".join(names) + '; do '
            'printf "%s|" "$p"; '
            'dumpsys package "$p" | grep -m1 -o "nonLocalizedLabel=[^ ]*" '
            '| cut -d= -f2; done'
        )
        try:
            proc = self._run(["-s", serial, "shell", script], 25) if serial else self._run(
                ["shell", script], 25
            )
        except AdbError:
            return {}
        labels = {}
        for line in (proc.stdout or "").splitlines():
            if "|" not in line:
                continue
            package, value = line.split("|", 1)
            label = _clean_label(value)
            if label:
                labels[package.strip()] = label
        return labels

    def _label_for(self, serial: str, package: str) -> str:
        args = ["-s", serial, "shell", "dumpsys", "package", package] if serial else [
            "shell", "dumpsys", "package", package
        ]
        try:
            proc = self._run(args, 12)
        except AdbError:
            return ""
        match = re.search(r"nonLocalizedLabel=(\S+)", proc.stdout or "")
        return _clean_label(match.group(1)) if match else ""

    def list_apps(self, serial: str, include_system: bool = False) -> list[dict]:
        """Packages with a label when the phone provides one."""
        packages = self.list_packages(serial, include_system)
        labels = self.app_labels(serial, packages)
        return [
            {"package": package, "label": labels.get(package, "")}
            for package in packages
        ]

    def home_package(self, serial: str) -> str:
        """Package of the launcher, for the Home fallback."""
        args = [
            "-s", serial, "shell", "cmd", "package", "resolve-activity",
            "--brief", "-a", "android.intent.action.MAIN",
            "-c", "android.intent.category.HOME",
        ] if serial else [
            "shell", "cmd", "package", "resolve-activity", "--brief",
            "-a", "android.intent.action.MAIN", "-c", "android.intent.category.HOME",
        ]
        try:
            out = self._run_ok(args, 15)
        except AdbError:
            return ""
        for line in reversed(out.splitlines()):
            line = line.strip()
            if "/" in line and "=" not in line:
                return line.split("/", 1)[0]
        return ""

    # -- connection ------------------------------------------------------
    def enable_tcpip(self, serial: str, port: int = 5555) -> str:
        if serial and ":" in serial:
            raise AdbError("The phone is already connected over Wi-Fi.")
        args = ["tcpip", str(port)] if not serial else ["-s", serial, "tcpip", str(port)]
        out = self._run_ok(args, 20)
        return out or f"TCP/IP mode enabled on port {port}."

    def connect(self, ip: str, port: int = 5555) -> str:
        address = f"{ip}:{port}"
        out = self._run_ok(["connect", address], 20)
        if "connected" not in out.lower() or "cannot" in out.lower() or "failed" in out.lower():
            raise AdbError(
                f"Cannot connect to {address}. Check the IP address, "
                "that the phone is on the same Wi-Fi, and that wireless debugging is on."
            )
        return out

    def disconnect(self, address: str = "") -> str:
        args = ["disconnect", address] if address else ["disconnect"]
        try:
            return self._run_ok(args, 15)
        except AdbError as exc:
            return str(exc)

    def pair(self, ip: str, port: int, code: str) -> str:
        address = f"{ip}:{port}"
        out = self._run_ok(["pair", address, code], 40)
        if "successfully" not in out.lower():
            raise AdbError(
                f"Pairing with {address} failed. Use the pairing port and code "
                "shown under Wireless debugging on the phone."
            )
        return out

    # -- capture ---------------------------------------------------------
    def screencap(self, serial: str, target: Path) -> Path:
        target.parent.mkdir(parents=True, exist_ok=True)
        args = ["-s", serial, "exec-out", "screencap", "-p"] if serial else [
            "exec-out", "screencap", "-p"
        ]
        proc = self._run(args, 44, text=False)
        if proc.returncode != 0 or not proc.stdout:
            error = (proc.stderr or b"").decode("utf-8", "ignore")
            raise AdbError(_friendly(error))
        target.write_bytes(proc.stdout)
        return target
