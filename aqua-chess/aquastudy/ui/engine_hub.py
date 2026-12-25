"""Runs engine work in one background thread and reports back through Qt signals."""
from __future__ import annotations

import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import chess
import chess.engine
import chess.pgn
from PySide6.QtCore import QObject, Signal

from ..core.engine import Engine
from ..core.review import MoveReview, loss_of, review_game, terminal_evaluation

log = logging.getLogger(__name__)
CHECK_SECONDS = 0.8


class EngineHub(QObject):
    review_progress = Signal(int, int)
    review_finished = Signal(object)            # list[MoveReview], or None when cancelled
    move_checked = Signal(object, object, float)   # exercise, move, winning chances lost
    reply_ready = Signal(int, object)           # game token, chess.Move
    failed = Signal(str)

    def __init__(self, engine_path: Path | None):
        super().__init__()
        self.available = engine_path is not None
        self._engine = Engine(engine_path) if engine_path else None
        self._pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="engine")
        self._cancel = threading.Event()

    def _submit(self, work) -> None:
        def run():
            try:
                work()
            except Exception as exc:  # the UI must never be left waiting for an answer
                log.exception("Engine work failed")
                self._engine.close()            # the next request starts a fresh process
                self.failed.emit(str(exc) or type(exc).__name__)
        if self._engine:
            self._pool.submit(run)

    def review(self, game: chess.pgn.Game, seconds: float) -> None:
        self._cancel.clear()
        self._submit(lambda: self.review_finished.emit(review_game(
            game, lambda b: self._engine.analyse(b, seconds), self.review_progress.emit, self._cancel.is_set)))

    def cancel_review(self) -> None:
        self._cancel.set()

    def check_move(self, exercise: MoveReview, move: chess.Move) -> None:
        def work():
            after = exercise.board.copy()
            after.push(move)
            result = terminal_evaluation(after) or self._engine.analyse(after, CHECK_SECONDS)
            self.move_checked.emit(exercise, move, loss_of(exercise.before, result, exercise.board.turn))
        self._submit(work)

    def reply(self, token: int, board: chess.Board, skill: int) -> None:
        position = board.copy()
        self._submit(lambda: self.reply_ready.emit(token, self._engine.play(position, skill)))

    def shutdown(self) -> None:
        self._cancel.set()
        self._pool.shutdown(wait=True, cancel_futures=True)
        if self._engine:
            self._engine.close()
