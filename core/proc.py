"""Start the bundled tools without a console window.

Every adb call goes through this module. On Windows a console program starts
its own CMD window unless the flags below are used, and that window flashes
on the screen.
"""

import logging
import subprocess
import sys
from pathlib import Path

LOG = logging.getLogger(__name__)

CREATE_NO_WINDOW = 0x08000000
SW_HIDE = 0


class ToolError(Exception):
    """A plain message that can be shown to the user."""


def is_windows() -> bool:
    return sys.platform.startswith("win")


def hidden_kwargs() -> dict:
    """Flags that stop a console program from opening a window."""
    if not is_windows():
        return {}
    info = subprocess.STARTUPINFO()
    info.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = SW_HIDE
    return {"creationflags": CREATE_NO_WINDOW, "startupinfo": info}


def run_hidden(
    cmd: list[str],
    timeout: float = 25,
    text: bool = True,
) -> subprocess.CompletedProcess:
    """Run a tool with no window. Raises ToolError with a readable message."""
    path = Path(cmd[0])
    if not path.is_file():
        raise ToolError(f"{path.name} was not found in the app folder. Reinstall ScreenBridge.")
    LOG.debug("run: %s", command_line(cmd))
    try:
        return subprocess.run(
            cmd,
            capture_output=True,
            text=text,
            timeout=timeout,
            stdin=subprocess.DEVNULL,
            **hidden_kwargs(),
        )
    except subprocess.TimeoutExpired:
        raise ToolError("The tool did not answer in time. Check the USB cable and try again.")
    except FileNotFoundError:
        raise ToolError(f"{path.name} was not found in the app folder. Reinstall ScreenBridge.")
    except OSError as exc:
        raise ToolError(f"Cannot start {path.name}: {exc}")


def hide_qprocess(process) -> None:
    """Stop scrcpy from opening a console window. QProcess version of the flags."""
    if not is_windows():
        return
    try:
        process.setCreateProcessArgumentsModifier(_modify_create_process)
    except AttributeError:  # pragma: no cover - very old Qt
        pass


def _modify_create_process(args) -> None:  # pragma: no cover - Windows only
    args.flags |= CREATE_NO_WINDOW
    args.startupInfo = None


def command_line(cmd: list[str]) -> str:
    """The exact command line, quoted the way Windows would see it."""
    if is_windows():
        return subprocess.list2cmdline([str(part) for part in cmd])
    return " ".join(str(part) for part in cmd)
