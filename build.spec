# PyInstaller spec for ScreenBridge. Build a single folder.
#   py -m PyInstaller build.spec --noconfirm

import sys
from pathlib import Path

ROOT = Path(SPECPATH)
resources = ROOT / "resources"

# The tools are plain files for the app, so keep them as data. This also
# stops PyInstaller from copying their DLLs a second time into _internal.
binaries = []

datas = [
    (str(resources / "icon.ico"), "resources"),
    # The interface stylesheet is read at run time, so it must be on disk.
    (str(ROOT / "ui" / "theme.qss"), "ui"),
]
for folder in ("scrcpy", "adb"):
    for file in sorted((resources / folder).iterdir()):
        if file.is_file() and file.suffix.lower() != ".png":
            datas.append((str(file), f"resources/{folder}"))

# Bundled fonts and their license.
fonts = resources / "fonts"
if fonts.is_dir():
    for file in sorted(fonts.iterdir()):
        if file.is_file():
            datas.append((str(file), "resources/fonts"))

a = Analysis(
    ["main.py"],
    pathex=[str(ROOT)],
    binaries=binaries,
    datas=datas,
    hiddenimports=["PyQt5.sip", "PyQt5.QtSvg"],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "unittest", "pydoc"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ScreenBridge",
    debug=False,
    strip=False,
    upx=False,
    console=False,
    icon=str(resources / "icon.ico"),
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="ScreenBridge",
)
