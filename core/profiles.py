"""Profile storage. Built-in profiles are read-only presets of settings."""

import json
import logging

from core.config import DEFAULTS
from core.paths import profiles_file

LOG = logging.getLogger(__name__)

BUILTIN_PROFILES = {
    "Default": {},
    "Full screen (virtual display)": {
        "display_mode": "virtual",
        "resolution_preset": "Native",
        "resolution_kind": "native",
        "vd_dpi": 240,
        "fullscreen": True,
        "borderless": True,
        "always_on_top": False,
        "mirror_limit": False,
    },
    "Work": {
        "display_mode": "virtual",
        "resolution_preset": "Custom",
        "resolution_kind": "custom",
        "aspect_ratio": "Original",
        "custom_width": 1920,
        "custom_height": 1200,
        "bitrate": "8M",
        "max_fps": 60,
        "control_enabled": True,
        "audio_enabled": False,
        "stay_awake": True,
        "show_touches": False,
        "turn_screen_off": False,
        "always_on_top": False,
    },
    "Low latency": {
        "bitrate": "4M",
        "max_fps": 60,
        "video_codec": "H.264",
        "audio_enabled": False,
        "mirror_limit": True,
        "mirror_max_size": 1024,
        "display_mode": "mirror",
        "always_on_top": False,
    },
    "High quality": {
        "bitrate": "32M",
        "max_fps": 90,
        "video_codec": "H.265",
        "audio_enabled": True,
        "audio_buffer": 50,
        "mirror_limit": False,
        "display_mode": "virtual",
        "stay_awake": True,
    },
}


class ProfileStore:
    def __init__(self, path=None):
        self.path = path or profiles_file()
        self.user_profiles: dict[str, dict] = {}

    def load(self) -> "ProfileStore":
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                self.user_profiles = {
                    str(name): dict(values)
                    for name, values in raw.items()
                    if isinstance(values, dict)
                }
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            LOG.warning("Cannot read profiles file %s: %s", self.path, exc)
        return self

    def save(self) -> None:
        try:
            self.path.write_text(
                json.dumps(self.user_profiles, indent=2, sort_keys=True), encoding="utf-8"
            )
        except OSError as exc:
            LOG.warning("Cannot write profiles file %s: %s", self.path, exc)

    def names(self) -> list[str]:
        return list(BUILTIN_PROFILES) + sorted(self.user_profiles)

    def is_builtin(self, name: str) -> bool:
        return name in BUILTIN_PROFILES

    def get(self, name: str) -> dict:
        if name in BUILTIN_PROFILES:
            values = dict(BUILTIN_PROFILES[name])
            if values.get("resolution_preset") == "Native":
                # The native size belongs to the PC that runs the app now.
                from core.display import native_size

                width, height = native_size()
                values["resolution_width"] = width
                values["resolution_height"] = height
                values["custom_width"] = width
                values["custom_height"] = height
            return values
        profile = dict(self.user_profiles.get(name, {}))
        return {key: value for key, value in profile.items() if key in DEFAULTS}

    def save_profile(self, name: str, values: dict) -> None:
        clean = {key: value for key, value in values.items() if key in DEFAULTS}
        self.user_profiles[name] = clean
        self.save()

    def delete(self, name: str) -> bool:
        if name in BUILTIN_PROFILES or name not in self.user_profiles:
            return False
        del self.user_profiles[name]
        self.save()
        return True
