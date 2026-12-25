"""Locations of bundled resources, user data and the Stockfish executable."""
from __future__ import annotations

import ctypes
import os
import shutil
import sys
from pathlib import Path


def app_dir() -> Path:
    """Folder that holds the program (next to the .exe when packaged)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def resource(*parts: str) -> Path:
    return Path(getattr(sys, "_MEIPASS", app_dir())).joinpath(*parts)


def user_data_dir() -> Path:
    base = Path(os.environ.get("APPDATA") or Path.home() / ".config")
    path = base / "AquaChessStudy"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _has_avx2() -> bool:
    if sys.platform != "win32":
        return False
    return bool(ctypes.windll.kernel32.IsProcessorFeaturePresent(40))  # PF_AVX2_INSTRUCTIONS_AVAILABLE


def find_engine() -> Path | None:
    names = ["stockfish.exe", "stockfish-windows-x86-64.exe", "stockfish"]
    if _has_avx2():
        names.insert(1, "stockfish-windows-x86-64-avx2.exe")
    for name in names:
        candidate = app_dir() / "engines" / name
        if candidate.is_file():
            return candidate
    on_path = shutil.which("stockfish")
    return Path(on_path) if on_path else None
