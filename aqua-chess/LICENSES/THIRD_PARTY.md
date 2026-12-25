# Third-party components

AQUA CHESS is distributed under the GNU GPL v3 (`LICENSE`).

| Component | Used for | License | Source |
|---|---|---|---|
| Stockfish | chess engine, a separate executable in `engines/` | GPL v3 (`Stockfish-GPLv3.txt`) | https://github.com/official-stockfish/Stockfish |
| python-chess | rules, PGN and the UCI protocol | GPL v3 (`python-chess-GPLv3.txt`) | https://github.com/niklasf/python-chess |
| PySide6 / Qt 6 | user interface | LGPL v3 | https://www.qt.io/qt-for-python |
| PyInstaller | packaging the Windows executable | GPL v2 with bootloader exception | https://pyinstaller.org |

The Stockfish executable is downloaded unmodified from its official GitHub release.
The version and the SHA-256 hashes are written to `engines/VERSION.txt` and `engines/SHA256SUMS.txt`.
