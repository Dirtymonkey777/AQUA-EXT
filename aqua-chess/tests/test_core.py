import chess
import pytest
from chess.engine import Cp, Mate, PovScore

from aquastudy.core import review as rv
from aquastudy.core.pgn import PgnError, load_finished_games


def cp(value: int, *line: str) -> rv.Evaluation:
    return rv.Evaluation(PovScore(Cp(value), chess.WHITE), tuple(map(chess.Move.from_uci, line)))


def test_loads_finished_game(sample):
    game, = load_finished_games(sample)
    assert len(list(game.mainline_moves())) == 45


@pytest.mark.parametrize("text, key", [
    ('[Result "*"]\n\n1. e4 e5 *', "pgn_unfinished"),
    ("1. e4 e5 2. Nf3", "pgn_unfinished"),
    ("", "pgn_empty"),
    ("1. e4 e5 2. Ke3 1-0", "pgn_invalid"),
])
def test_rejects_other_pgn(text, key):
    with pytest.raises(PgnError) as error:
        load_finished_games(text)
    assert error.value.key == key


def test_checkmate_counts_as_finished_without_a_result():
    assert load_finished_games("1. f3 e5 2. g4 Qh4#")


def test_unfinished_games_are_dropped_from_a_collection(sample):
    assert len(load_finished_games(sample + '\n[Event "live"]\n[Result "*"]\n\n1. d4 d5 *\n')) == 1


def test_win_percent():
    even = PovScore(Cp(0), chess.WHITE)
    assert rv.win_percent(even, chess.WHITE) == 50
    ahead = PovScore(Cp(300), chess.WHITE)
    assert rv.win_percent(ahead, chess.WHITE) + rv.win_percent(ahead, chess.BLACK) == pytest.approx(100)
    assert rv.win_percent(PovScore(Mate(0), chess.BLACK), chess.WHITE) > 97


@pytest.mark.parametrize("loss, label", [(0, rv.GOOD), (9.9, rv.GOOD), (10, rv.INACCURACY), (20, rv.MISTAKE),
                                         (30, rv.BLUNDER)])
def test_classify(loss, label):
    assert rv.classify(loss, False) == label
    assert rv.classify(loss, True) == rv.BEST


def test_review_and_exercises():
    game, = load_finished_games("1. f3 e5 2. g4 Qh4# 0-1")
    script = [cp(20, "e2e4"), cp(-60, "e7e5"), cp(-60, "e2e4"),
              rv.Evaluation(PovScore(Mate(1), chess.BLACK), (chess.Move.from_uci("d8h4"),))]
    reviews = rv.review_game(game, lambda board: script[board.ply()])
    assert [r.label for r in reviews] == [rv.GOOD, rv.BEST, rv.BLUNDER, rv.BEST]
    assert [r.san for r in rv.exercises(reviews, {chess.WHITE})] == ["g4"]
    assert rv.exercises(reviews, {chess.BLACK}) == []
    assert rv.summary(reviews, chess.WHITE)[rv.BLUNDER] == 1
    assert rv.format_score(reviews[-1].after.score) == "#"


def test_review_can_be_cancelled(sample):
    game, = load_finished_games(sample)
    assert rv.review_game(game, lambda _b: cp(0), cancelled=lambda: True) is None


def test_translations_are_complete():
    from aquastudy import i18n
    for key, texts in i18n._TEXTS.items():
        assert len(texts) == 2 and all(texts), key


def test_real_engine_reviews_the_sample(engine, sample):
    game, = load_finished_games(sample)
    reviews = rv.review_game(game, lambda b: engine.analyse(b, 0.05))
    assert len(reviews) == 45
    assert reviews[-1].san == "Be7#" and reviews[-1].label == rv.BEST
    # Mate is forced at the end, so the evaluation must not dip there.
    assert all(rv.win_percent(r.after.score, chess.WHITE) > 95 for r in reviews[-4:])


@pytest.mark.parametrize("skill", [0, 20])
def test_real_engine_plays_legal_moves(engine, skill):
    board = chess.Board()
    assert engine.play(board, skill, 0.05) in board.legal_moves
