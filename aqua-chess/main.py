"""AQUA CHESS: post-game chess review and practice."""
from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler

import chess

from aquastudy import APP_NAME
from aquastudy.paths import find_engine, resource, user_data_dir


def selfcheck() -> int:
    """Checks the bundled engine. The result also goes to selfcheck.txt, since the .exe has no console."""
    from aquastudy.core.engine import Engine
    path = find_engine()
    if path is None:
        message, code = "Stockfish not found in the engines folder", 1
    else:
        engine = Engine(path)
        try:
            best = engine.analyse(chess.Board(), 0.3).best
            message, code = f"OK: {engine.name} answers {best}", 0
        finally:
            engine.close()
    (user_data_dir() / "selfcheck.txt").write_text(message + "\n", encoding="utf-8")
    if sys.stdout:
        print(message)
    return code


def main() -> int:
    from PySide6.QtCore import QLocale, QSettings
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QApplication, QMessageBox

    from aquastudy.i18n import set_language, tr
    from aquastudy.ui.engine_hub import EngineHub
    from aquastudy.ui.main_window import MainWindow
    from aquastudy.ui.theme import STYLE

    handler = RotatingFileHandler(user_data_dir() / "aqua-chess.log", maxBytes=500_000, backupCount=1, encoding="utf-8")
    logging.basicConfig(level=logging.INFO, handlers=[handler],
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    settings = QSettings(str(user_data_dir() / "settings.ini"), QSettings.IniFormat)
    system = "pt" if QLocale.system().language() == QLocale.Portuguese else "en"
    set_language(settings.value("language", system))

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setWindowIcon(QIcon(str(resource("assets", "icon.ico"))))
    app.setStyleSheet(STYLE)
    hub = EngineHub(find_engine())
    window = MainWindow(hub, settings)
    window.show()
    if not hub.available:
        QMessageBox.warning(window, APP_NAME, tr("engine_missing"))
    return app.exec()


if __name__ == "__main__":
    sys.exit(selfcheck() if "--selfcheck" in sys.argv else main())
