"""Small user interface preferences that are not scrcpy settings."""

import json
import logging

from core.paths import data_dir

LOG = logging.getLogger(__name__)


def _file():
    return data_dir() / "ui.json"


def load_theme() -> bool:
    """True for the dark theme."""
    try:
        raw = json.loads(_file().read_text(encoding="utf-8"))
        return str(raw.get("theme", "dark")) != "light"
    except FileNotFoundError:
        return True
    except (OSError, ValueError) as exc:
        LOG.warning("Cannot read the interface settings: %s", exc)
        return True


def save_theme(dark: bool) -> None:
    try:
        _file().write_text(
            json.dumps({"theme": "dark" if dark else "light"}, indent=2),
            encoding="utf-8",
        )
    except OSError as exc:
        LOG.warning("Cannot write the interface settings: %s", exc)
