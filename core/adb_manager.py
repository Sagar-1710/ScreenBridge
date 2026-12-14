"""Thin wrapper around the bundled adb.exe."""

import logging
import re
import subprocess
from pathlib import Path

from core.paths import adb_exe

LOG = logging.getLogger(__name__)

CREATE_NO_WINDOW = 0x08000000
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


class AdbManager:
    def __init__(self, adb_path: Path | None = None):
        self.adb_path = Path(adb_path) if adb_path else adb_exe()
        self.serial: str = ""

    # -- process helpers -------------------------------------------------
    def _run(self, args: list[str], timeout: int = DEFAULT_TIMEOUT) -> subprocess.CompletedProcess:
        if not self.adb_path.is_file():
            raise AdbError(ADB_HINTS["not found"])
        cmd = [str(self.adb_path)] + args
        LOG.debug("adb %s", " ".join(args))
        try:
            return subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                creationflags=CREATE_NO_WINDOW,
            )
        except subprocess.TimeoutExpired:
            raise AdbError("ADB did not answer in time. Check the USB cable and try again.")
        except OSError as exc:
            raise AdbError(f"Cannot start ADB: {exc}")

    def _run_ok(self, args: list[str], timeout: int = DEFAULT_TIMEOUT) -> str:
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
        if not self.adb_path.is_file():
            raise AdbError(ADB_HINTS["not found"])
        target.parent.mkdir(parents=True, exist_ok=True)
        args = ["-s", serial, "exec-out", "screencap", "-p"] if serial else [
            "exec-out", "screencap", "-p"
        ]
        try:
            proc = subprocess.run(
                [str(self.adb_path)] + args,
                capture_output=True,
                timeout=44,
                creationflags=CREATE_NO_WINDOW,
            )
        except subprocess.TimeoutExpired:
            raise AdbError("Screenshot timed out.")
        except OSError as exc:
            raise AdbError(f"Cannot start ADB: {exc}")
        if proc.returncode != 0 or not proc.stdout:
            raise AdbError(_friendly(proc.stderr.decode("utf-8", "ignore")))
        target.write_bytes(proc.stdout)
        return target
