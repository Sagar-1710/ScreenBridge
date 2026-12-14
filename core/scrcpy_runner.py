"""Build the scrcpy command line and run scrcpy as a child process."""

import logging
import re
from pathlib import Path

from PyQt5.QtCore import QObject, QProcess, QProcessEnvironment, pyqtSignal

from core.display import fit_ratio, validate_size
from core.paths import scrcpy_exe
from core.proc import ToolError, hide_qprocess, run_hidden

LOG = logging.getLogger(__name__)

CODEC_VALUES = {"H.264": "h264", "H.265": "h265"}

# Virtual display options need scrcpy 3.0 or later.
MIN_SCRCPY_MAJOR = 3


def bundled_scrcpy_version() -> str:
    """The version text of the bundled scrcpy, for example "scrcpy 5.1"."""
    exe = scrcpy_exe()
    if not exe.is_file():
        return ""
    try:
        proc = run_hidden([str(exe), "--version"], 10)
    except ToolError as exc:
        LOG.warning("Cannot read the scrcpy version: %s", exc)
        return ""
    lines = (proc.stdout or "").splitlines()
    return lines[0].strip() if lines else ""


def scrcpy_supports_virtual_display(version: str) -> bool:
    """True when the version text is scrcpy 3.0 or later."""
    match = re.search(r"scrcpy\s+(\d+)", version or "")
    return bool(match) and int(match.group(1)) >= MIN_SCRCPY_MAJOR


def raw_size(settings: dict) -> tuple[int, int]:
    """The width and height the user chose, before the aspect ratio is applied."""
    if settings.get("resolution_preset") == "Custom":
        width = int(settings.get("custom_width") or 1920)
        height = int(settings.get("custom_height") or 1080)
    else:
        width = int(settings.get("resolution_width") or 0)
        height = int(settings.get("resolution_height") or 0)
    if width <= 0 or height <= 0:
        return 0, 0
    return width, height


def resolve_size(settings: dict) -> tuple[int, int]:
    """The width and height scrcpy uses.

    A virtual display keeps its own shape, so the window matches it exactly and
    fullscreen has no black bars. Mirror mode still uses the aspect ratio.
    """
    width, height = raw_size(settings)
    if width <= 0 or height <= 0:
        return 0, 0
    if settings.get("display_mode", "virtual") == "virtual":
        return width, height
    return fit_ratio(width, height, settings.get("aspect_ratio", "Original"))

def build_command(settings: dict, serial: str = "", record_path: str = "") -> list[str]:
    """Translate settings into scrcpy arguments. No shell quoting is involved."""
    args: list[str] = [str(scrcpy_exe())]
    if serial:
        args.append(f"--serial={serial}")

    mode = settings.get("display_mode", "virtual")
    width, height = resolve_size(settings)
    if mode == "virtual":
        # The density belongs to the new display, so it goes in the same option.
        dpi = max(120, min(640, int(settings.get("vd_dpi") or 240)))
        if width and height:
            args.append(f"--new-display={width}x{height}/{dpi}")
        else:
            args.append(f"--new-display=/{dpi}")
        # A new display starts empty: an app must be started on it.
        package = str(settings.get("vd_app") or "")
        if package and package != "home":
            args.append(f"--start-app={package}")
        if not settings.get("vd_system_decorations", True):
            args.append("--no-vd-system-decorations")
        if settings.get("vd_keep_content", False):
            args.append("--no-vd-destroy-content")
    elif mode == "mirror":
        if settings.get("mirror_limit"):
            args.append(f"--max-size={int(settings.get('mirror_max_size') or 1024)}")
        crop = str(settings.get("mirror_crop") or "")
        if settings.get("mirror_fill_crop") and crop:
            args.append(f"--crop={crop}")

    bitrate = str(settings.get("bitrate", "8M"))
    args.append(f"--video-bit-rate={bitrate}")
    args.append(f"--max-fps={int(settings.get('max_fps') or 60)}")
    codec = CODEC_VALUES.get(str(settings.get("video_codec")), "h264")
    args.append(f"--video-codec={codec}")

    if settings.get("audio_enabled", True):
        args.append(f"--audio-buffer={int(settings.get('audio_buffer') or 50)}")
    else:
        args.append("--no-audio")

    if not settings.get("control_enabled", True):
        args.append("--no-control")
    else:
        args.append("--keyboard=sdk")
        args.append("--mouse=sdk")

    if settings.get("turn_screen_off"):
        args.append("--turn-screen-off")
    if settings.get("stay_awake"):
        args.append("--stay-awake")
    if settings.get("show_touches"):
        args.append("--show-touches")

    if settings.get("fullscreen"):
        args.append("--fullscreen")
    if settings.get("always_on_top"):
        args.append("--always-on-top")
    if settings.get("borderless"):
        args.append("--window-borderless")

    aspect = settings.get("aspect_ratio", "Original")
    if mode != "virtual" and aspect in ("Fill", "Stretch"):
        # Let the user resize the window freely instead of locking it to the video.
        # Virtual display keeps the lock, so the window always matches its shape.
        args.append("--no-window-aspect-ratio-lock")

    if record_path:
        args.append(f"--record={record_path}")

    return args


class ScrcpyRunner(QObject):
    started = pyqtSignal(list)
    log_line = pyqtSignal(str)
    finished = pyqtSignal(int)
    failed_to_start = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.process: QProcess | None = None
        self.command: list[str] = []
        self._buffer = ""

    def is_running(self) -> bool:
        return self.process is not None and self.process.state() != QProcess.NotRunning

    def start(self, settings: dict, serial: str = "", record_path: str = "") -> None:
        if self.is_running():
            raise RuntimeError("scrcpy is already running.")
        exe = scrcpy_exe()
        if not exe.is_file():
            self.failed_to_start.emit(
                "scrcpy was not found in the app folder. Reinstall ScreenBridge."
            )
            return
        error = ""
        if settings.get("display_mode") == "virtual":
            width, height = resolve_size(settings)
            error = validate_size(width, height)
        if error:
            self.failed_to_start.emit(error)
            return

        self.command = build_command(settings, serial, record_path)
        self._buffer = ""

        process = QProcess(self)
        process.setProgram(self.command[0])
        process.setArguments(self.command[1:])
        process.setWorkingDirectory(str(exe.parent))
        env = QProcessEnvironment.systemEnvironment()
        # Make sure scrcpy uses the ADB that ships with the app.
        env.insert("ADB", str(exe.parent / "adb.exe"))
        process.setProcessEnvironment(env)
        process.setProcessChannelMode(QProcess.MergedChannels)
        # scrcpy is a console program: keep its console window hidden.
        hide_qprocess(process)
        process.readyReadStandardOutput.connect(self._read_output)
        process.finished.connect(self._on_finished)
        process.errorOccurred.connect(self._on_error)
        self.process = process

        process.start()
        if not process.waitForStarted(8000):
            self.process = None
            self.failed_to_start.emit(
                "scrcpy did not start. Check that resources/scrcpy/scrcpy.exe exists."
            )
            return
        self.started.emit(self.command)

    def _read_output(self) -> None:
        if self.process is None:
            return
        data = bytes(self.process.readAllStandardOutput()).decode("utf-8", "replace")
        self._buffer += data
        while True:
            index = max(self._buffer.find("\n"), self._buffer.find("\r"))
            if index < 0:
                break
            line, self._buffer = self._buffer[:index], self._buffer[index + 1:]
            line = line.strip()
            if line:
                self.log_line.emit(line)

    def _drain(self) -> None:
        if self.process is not None:
            self._read_output()

    def _on_finished(self, code: int, _status) -> None:
        self._drain()
        if self._buffer.strip():
            self.log_line.emit(self._buffer.strip())
            self._buffer = ""
        self.process = None
        self.finished.emit(code)

    def _on_error(self, error) -> None:
        if error == QProcess.FailedToStart:
            self.failed_to_start.emit(
                "scrcpy did not start. Check that the app folder is complete."
            )

    def stop(self) -> None:
        if self.process is None:
            return
        self.process.terminate()
        if not self.process.waitForFinished(3000):
            self.process.kill()
            self.process.waitForFinished(2000)

    def last_exit_error(self, code: int) -> str:
        return {
            1: "scrcpy stopped with an error. See the log for details.",
            2: "scrcpy could not connect to the device. See the log for details.",
        }.get(code, f"scrcpy exited with code {code}. See the log for details.")
