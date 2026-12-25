"""Drives the real window without showing it on any monitor."""
import time

import chess
import pytest
from PySide6.QtCore import QEventLoop, QSettings, Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox

from aquastudy.paths import find_engine
from aquastudy.ui.engine_hub import EngineHub
from aquastudy.ui.main_window import MainWindow

pytestmark = pytest.mark.skipif(find_engine() is None, reason="Stockfish is not installed in engines/")


def wait(condition, seconds=20):
    end = time.monotonic() + seconds
    while not condition():
        assert time.monotonic() < end, "timed out"
        loop = QEventLoop()         # unlike QTest.qWait, exec() lets the engine thread run
        QTimer.singleShot(20, loop.quit)
        loop.exec()


@pytest.fixture
def window(tmp_path):
    app = QApplication.instance() or QApplication([])
    w = MainWindow(EngineHub(find_engine()), QSettings(str(tmp_path / "s.ini"), QSettings.IniFormat))
    w.setAttribute(Qt.WA_DontShowOnScreen)
    w.show()
    app.processEvents()
    yield w
    w.close()


def drag(board, uci):
    move = chess.Move.from_uci(uci)
    start, end = (board._rect(s).center().toPoint() for s in (move.from_square, move.to_square))
    QTest.mousePress(board, Qt.LeftButton, Qt.NoModifier, start)
    QTest.mouseMove(board, end)
    QTest.mouseRelease(board, Qt.LeftButton, Qt.NoModifier, end)


def test_review_then_retry_mistakes(window):
    page = window.review
    page.open_sample()
    page.time.setCurrentIndex(0)
    page.toggle_analysis()
    wait(lambda: not page.busy)
    assert len(page.reviews) == 45
    page.go_to(45)
    assert page.board.board.is_checkmate()

    mistakes = window.mistakes
    window.open_page(1)
    item = mistakes.items[0]
    mistakes._played(item.move)
    assert mistakes.board.interactive                   # the original mistake is refused
    mistakes._played(item.before.best)
    assert not mistakes.board.interactive


@pytest.mark.parametrize("uci, accepted", [("d2d4", True), ("g2g4", False)])
def test_engine_judges_other_moves(window, uci, accepted):
    window.review.load_text("1. f3 e5 2. Kf2 Qh4+ 3. g3 1-0")
    window.review.toggle_analysis()
    wait(lambda: not window.review.busy)
    page = window.mistakes
    item = next(r for r in window.review.reviews if r.san == "Kf2")
    page.items, page.index = [item], 0
    page._go(0)
    if chess.Move.from_uci(uci) == item.before.best:
        pytest.skip("this is the engine's first choice")
    from aquastudy.i18n import tr
    page._played(chess.Move.from_uci(uci))
    wait(lambda: page.feedback.text() != tr("checking"))
    assert page.board.interactive is not accepted


def test_cancel_review(window):
    window.review.open_sample()
    window.review.toggle_analysis()
    window.review.toggle_analysis()
    wait(lambda: not window.review.busy)
    assert window.review.reviews == []


def test_unfinished_game_is_refused(window, monkeypatch):
    shown = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a: shown.append(a[2]))
    window.review.load_text('[Result "*"]\n\n1. e4 e5 *')
    assert shown and window.review.game is None


def test_practice_game(window):
    window.open_page(2)
    page = window.train
    page.new_game()
    drag(page.board, "e2e5")                            # illegal: ignored
    assert not page.position.move_stack
    drag(page.board, "e2e4")
    wait(lambda: len(page.position.move_stack) == 2)
    page.undo()
    assert not page.position.move_stack
    drag(page.board, "d2d4")
    wait(lambda: len(page.position.move_stack) == 2)
    page.resign()
    assert page.to_pgn().headers["Result"] == "0-1"
    page.review_button.click()
    assert window.stack.currentIndex() == 0
    wait(lambda: not window.review.busy)
    assert len(window.review.reviews) == 2


def test_practice_as_black(window):
    page = window.train
    page.color.setCurrentIndex(1)
    page.new_game()
    wait(lambda: len(page.position.move_stack) == 1)
    assert page.board.flipped and page.board.interactive and not page.undo_button.isEnabled()
