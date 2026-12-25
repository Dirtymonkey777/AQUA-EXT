"""Stockfish over UCI."""
from __future__ import annotations

import asyncio
import os
import subprocess
import sys
from pathlib import Path

import chess
import chess.engine

from .review import Evaluation

MAX_SKILL = 20
TIMEOUT = 20.0


class Engine:
    """One engine process. Not thread-safe: call it from a single worker thread."""

    def __init__(self, path: Path):
        self.path = path
        self._engine: chess.engine.SimpleEngine | None = None

    def _running(self) -> chess.engine.SimpleEngine:
        if self._engine is None:
            flags = {"creationflags": subprocess.CREATE_NO_WINDOW} if sys.platform == "win32" else {}
            self._engine = chess.engine.SimpleEngine.popen_uci(str(self.path), timeout=TIMEOUT, **flags)
            self._engine.configure({"Threads": max(1, (os.cpu_count() or 2) // 2), "Hash": 128})
        return self._engine

    @property
    def name(self) -> str:
        return self._running().id.get("name", self.path.stem)

    def analyse(self, board: chess.Board, seconds: float) -> Evaluation:
        """Last exact evaluation found in the given time.

        When time runs out mid-search, Stockfish's last report can be only an upper or lower
        bound, which may be pawns away from the real score. Those reports are skipped.
        """
        protocol = self._running().protocol

        async def search() -> Evaluation | None:
            found = None
            with await protocol.analysis(board, chess.engine.Limit(time=seconds)) as analysis:
                async for info in analysis:
                    if "score" in info and info.get("pv") and "lowerbound" not in info and "upperbound" not in info:
                        found = Evaluation(info["score"], tuple(info["pv"]))
            return found

        # The whole search runs on the engine's own event loop: a forced mate can produce
        # hundreds of reports, too many to hand over to this thread one by one.
        found = asyncio.run_coroutine_threadsafe(search(), protocol.loop).result(seconds + TIMEOUT)
        if found is None:
            raise chess.engine.EngineError("engine returned no evaluation")
        return found

    def play(self, board: chess.Board, skill: int, seconds: float = 0.4) -> chess.Move:
        result = self._running().play(board, chess.engine.Limit(time=seconds),
                                      options={"Skill Level": max(0, min(MAX_SKILL, skill))})
        if result.move is None:
            raise chess.engine.EngineError("engine returned no move")
        return result.move

    def close(self) -> None:
        engine, self._engine = self._engine, None
        if engine is None:
            return
        try:
            engine.quit()
        except (chess.engine.EngineError, TimeoutError):
            engine.close()
