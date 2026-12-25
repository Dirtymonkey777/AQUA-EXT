"""Post-game review: turns engine evaluations into a verdict for each move.

A move is judged by how much of the mover's winning chances it gave away, not by raw
centipawns, so losing a pawn matters less when the game is already decided.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

import chess
import chess.engine
import chess.pgn

BEST, GOOD, INACCURACY, MISTAKE, BLUNDER = "best", "good", "inaccuracy", "mistake", "blunder"
LABELS = (BEST, GOOD, INACCURACY, MISTAKE, BLUNDER)
ERRORS = (INACCURACY, MISTAKE, BLUNDER)

# Winning chances lost, in percentage points.
INACCURACY_LOSS, MISTAKE_LOSS, BLUNDER_LOSS = 10.0, 20.0, 30.0


@dataclass(frozen=True)
class Evaluation:
    score: chess.engine.PovScore
    line: tuple[chess.Move, ...] = ()

    @property
    def best(self) -> chess.Move | None:
        return self.line[0] if self.line else None


@dataclass(frozen=True)
class MoveReview:
    ply: int                    # 0 = first move of the game
    board: chess.Board          # position before the move
    move: chess.Move
    before: Evaluation
    after: Evaluation
    loss: float
    label: str

    @property
    def san(self) -> str:
        return self.board.san(self.move)

    @property
    def number(self) -> str:
        return f"{self.board.fullmove_number}{'.' if self.board.turn else '…'}"


Analyse = Callable[[chess.Board], Evaluation]


def win_percent(score: chess.engine.PovScore, color: chess.Color) -> float:
    """Winning chances (0-100) for `color`. The curve is the one published by Lichess."""
    cp = score.pov(color).score(mate_score=100_000)
    cp = max(-1000, min(1000, cp))
    return 100.0 / (1.0 + math.exp(-0.00368208 * cp))


def format_score(score: chess.engine.PovScore) -> str:
    """Evaluation from White's point of view, in pawns, or `#n` for a forced mate."""
    white = score.white()
    if white.is_mate():
        n = white.mate()
        return "#" if n == 0 else f"#{n}"
    return f"{white.score() / 100:+.2f}"


def terminal_evaluation(board: chess.Board) -> Evaluation | None:
    """Evaluation of a finished position, which the engine cannot search."""
    if board.is_checkmate():
        return Evaluation(chess.engine.PovScore(chess.engine.Mate(0), board.turn))
    if board.is_game_over():
        return Evaluation(chess.engine.PovScore(chess.engine.Cp(0), board.turn))
    return None


def loss_of(before: Evaluation, after: Evaluation, mover: chess.Color) -> float:
    return max(0.0, win_percent(before.score, mover) - win_percent(after.score, mover))


def classify(loss: float, is_best: bool) -> str:
    if is_best:
        return BEST
    if loss >= BLUNDER_LOSS:
        return BLUNDER
    if loss >= MISTAKE_LOSS:
        return MISTAKE
    if loss >= INACCURACY_LOSS:
        return INACCURACY
    return GOOD


def review_game(game: chess.pgn.Game, analyse: Analyse,
                progress: Callable[[int, int], None] = lambda done, total: None,
                cancelled: Callable[[], bool] = lambda: False) -> list[MoveReview] | None:
    """Reviews the main line. Returns None when cancelled.

    Positions go to the engine from last to first: its hash table then already knows how the
    game continued, which makes short searches agree with the evaluations that follow them.
    """
    moves = list(game.mainline_moves())
    board = game.board()
    boards = [board.copy()]
    for move in moves:
        board.push(move)
        boards.append(board.copy())

    evaluations: list[Evaluation] = []
    for i, position in enumerate(reversed(boards)):
        if cancelled():
            return None
        evaluations.append(terminal_evaluation(position) or analyse(position))
        progress(i + 1, len(boards))
    evaluations.reverse()

    reviews = []
    for ply, move in enumerate(moves):
        before, after = evaluations[ply], evaluations[ply + 1]
        loss = loss_of(before, after, boards[ply].turn)
        reviews.append(MoveReview(ply, boards[ply], move, before, after, loss,
                                  classify(loss, move == before.best)))
    return reviews


def summary(reviews: list[MoveReview], color: chess.Color) -> dict[str, int]:
    counts = dict.fromkeys(LABELS, 0)
    for r in reviews:
        if r.board.turn == color:
            counts[r.label] += 1
    return counts


def exercises(reviews: list[MoveReview], colors: set[chess.Color]) -> list[MoveReview]:
    """Positions worth replaying: the ones where the player went wrong."""
    return [r for r in reviews if r.label in ERRORS and r.board.turn in colors and r.before.best]


def line_san(board: chess.Board, line: tuple[chess.Move, ...], limit: int = 8) -> str:
    return board.variation_san(line[:limit]) if line else ""
