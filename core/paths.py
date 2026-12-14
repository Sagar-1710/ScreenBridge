"""Locations of the bundled tools and per-user data files."""

import os
import sys
from pathlib import Path

APP_NAME = "ScreenBridge"
APP_VERSION = "1.0.0"


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def resources_dir() -> Path:
    """Folder that holds icon.ico, scrcpy/ and adb/."""
    bundled = getattr(sys, "_MEIPASS", None)
    if bundled:
        return Path(bundled) / "resources"
    return Path(__file__).resolve().parent.parent / "resources"


def scrcpy_exe() -> Path:
    return resources_dir() / "scrcpy" / "scrcpy.exe"


def adb_exe() -> Path:
    adb = resources_dir() / "adb" / "adb.exe"
    if adb.is_file():
        return adb
    # scrcpy ships the same adb next to scrcpy.exe
    return resources_dir() / "scrcpy" / "adb.exe"


def icon_path() -> Path:
    return resources_dir() / "icon.ico"


def data_dir() -> Path:
    """%APPDATA%\\ScreenBridge, created on first use."""
    base = os.environ.get("APPDATA")
    folder = Path(base) / APP_NAME if base else Path.home() / ".screenbridge"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def config_file() -> Path:
    return data_dir() / "config.json"


def profiles_file() -> Path:
    return data_dir() / "profiles.json"


def default_screenshot_dir() -> Path:
    pictures = Path.home() / "Pictures"
    return pictures if pictures.is_dir() else Path.home()
