"""Write the build date and time into ui/build_info.py.

Run before PyInstaller so the packaged app shows when it was built.
"""

import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "ui" / "build_info.py"


def main() -> int:
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    TARGET.write_text(
        '"""Build information shown on the Settings page.\n\n'
        "This file is written by tools/stamp_build.py. Do not edit it by hand.\n"
        '"""\n\n'
        f'BUILD_STAMP = "{stamp}"\n'
        'UI_LAYOUT = "sidebar 2.0"\n',
        encoding="utf-8",
    )
    print(f"Build stamp: {stamp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
