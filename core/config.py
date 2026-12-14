"""Read and write the settings file."""

import json
import logging
from pathlib import Path

from core.paths import config_file

LOG = logging.getLogger(__name__)

DEFAULTS = {
    # Connection
    "connection_mode": "usb",          # usb | wifi
    "wifi_ip": "",
    "wifi_port": 5555,
    "last_serial": "",
    # Display
    "resolution_preset": "Native",
    "resolution_width": 0,
    "resolution_height": 0,
    "custom_width": 1920,
    "custom_height": 1080,
    "lock_aspect": True,
    "aspect_ratio": "Original",
    "display_mode": "virtual",         # virtual | mirror
    "mirror_limit": True,
    "mirror_max_size": 1024,
    "mirror_fill_crop": False,
    "fullscreen": False,
    "always_on_top": False,
    "borderless": False,
    # Virtual display
    "vd_app": "",                      # package name, "home", or empty
    "vd_app_label": "",
    "vd_dpi": 240,
    "vd_system_decorations": False,    # False adds --no-vd-system-decorations
    "vd_keep_content": False,          # True adds --no-vd-destroy-content
    "vd_show_system_apps": False,
    # Audio and video
    "bitrate": "8M",
    "max_fps": 60,
    "video_codec": "H.264",
    "audio_enabled": True,
    "audio_buffer": 50,
    # Control
    "control_enabled": True,
    "turn_screen_off": False,
    "stay_awake": True,
    "show_touches": False,
    # Extras
    "screenshot_dir": "",
    "record_dir": "",
    "last_profile": "Default",
    "resolution_kind": "",
    "custom_resolutions": [],
}


class Config:
    def __init__(self, path: Path | None = None):
        self.path = path or config_file()
        self.values = dict(DEFAULTS)

    def load(self) -> "Config":
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for key, value in raw.items():
                    if key in DEFAULTS:
                        self.values[key] = value
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            LOG.warning("Cannot read settings file %s: %s", self.path, exc)
        return self

    def save(self) -> None:
        try:
            self.path.write_text(
                json.dumps(self.values, indent=2, sort_keys=True), encoding="utf-8"
            )
        except OSError as exc:
            LOG.warning("Cannot write settings file %s: %s", self.path, exc)

    def get(self, key: str, default=None):
        return self.values.get(key, DEFAULTS.get(key, default))

    def update(self, values: dict) -> None:
        self.values.update(values)

    def reset(self) -> None:
        self.values = dict(DEFAULTS)
