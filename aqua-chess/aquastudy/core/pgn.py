"""PGN loading. Only finished games are accepted: this is a post-game study tool."""
from __future__ import annotations

import io

import chess
import chess.pgn

FINAL_RESULTS = {"1-0", "0-1", "1/2-1/2"}


class PgnError(ValueError):
    """`key` is a translation key that explains the problem to the user."""

    def __init__(self, key: str, detail: str = ""):
        super().__init__(f"{key}: {detail}" if detail else key)
        self.key = key
        self.detail = detail


def is_finished(game: chess.pgn.Game) -> bool:
    return game.headers.get("Result", "*") in FINAL_RESULTS or game.end().board().is_game_over()


def load_finished_games(text: str) -> list[chess.pgn.Game]:
    stream = io.StringIO(text.lstrip("\ufeff"))
    games: list[chess.pgn.Game] = []
    while (game := chess.pgn.read_game(stream)) is not None:
        if game.errors:
            raise PgnError("pgn_invalid", str(game.errors[0]))
        if game.next() is not None:
            games.append(game)
    if not games:
        raise PgnError("pgn_empty")
    finished = [g for g in games if is_finished(g)]
    if not finished:
        raise PgnError("pgn_unfinished")
    return finished


def game_title(game: chess.pgn.Game) -> str:
    h = game.headers
    return f"{h.get('White', '?')} – {h.get('Black', '?')}  {h.get('Result', '*')}"
