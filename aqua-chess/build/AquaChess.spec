# -*- mode: python ; coding: utf-8 -*-
# Used by build/build.ps1.
from pathlib import Path

ROOT = Path(SPECPATH).parent

a = Analysis(
    [str(ROOT / "main.py")],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / name), name) for name in ("assets", "samples", "LICENSES")],
    excludes=["tkinter", "PySide6.QtNetwork", "PySide6.QtQml", "PySide6.QtQuick"],
)
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name="AquaChess",
          icon=str(ROOT / "assets" / "icon.ico"), version=str(ROOT / "build" / "version_info.txt"),
          console=False, upx=False)
COLLECT(exe, a.binaries, a.datas, name="AquaChess", upx=False)
