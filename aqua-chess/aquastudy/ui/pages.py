"""The three pages of the program: review, retry mistakes and practice."""
from __future__ import annotations

import datetime
from pathlib import Path

import chess
import chess.pgn
from PySide6.QtCore import QSignalBlocker, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QKeySequence, QShortcut
from PySide6.QtWidgets import (QComboBox, QFileDialog, QFrame, QHBoxLayout, QInputDialog, QLabel, QListWidget,
                               QListWidgetItem, QMessageBox, QPushButton, QSlider, QVBoxLayout, QWidget)

from ..core import review as rv
from ..core.engine import MAX_SKILL
from ..core.pgn import PgnError, game_title, load_finished_games
from ..i18n import tr
from ..paths import resource
from .board_widget import BEST_ARROW, BoardWidget
from .engine_hub import EngineHub
from .eval_graph import EvalGraph
from .theme import LABEL_COLORS

TIMES = (0.1, 0.3, 1.0)


def label(text: str = "", name: str = "") -> QLabel:
    w = QLabel(text)
    w.setObjectName(name)
    w.setWordWrap(True)
    return w


def button(text: str, slot, name: str = "") -> QPushButton:
    w = QPushButton(text)
    w.setObjectName(name)
    w.clicked.connect(lambda: slot())
    return w


def row(*widgets) -> QHBoxLayout:
    lay = QHBoxLayout()
    lay.setSpacing(8)
    for w in widgets:
        lay.addStretch(1) if w is None else lay.addWidget(w)
    return lay


def card(*widgets) -> QFrame:
    frame = QFrame()
    frame.setObjectName("card")
    lay = QVBoxLayout(frame)
    lay.setContentsMargins(16, 14, 16, 14)
    lay.setSpacing(6)
    for w in widgets:
        lay.addWidget(w)
    return frame


class Page(QWidget):
    """Board on the left, a fixed-width column on the right."""

    def __init__(self):
        super().__init__()
        self.board = BoardWidget()
        side = QWidget()
        side.setFixedWidth(400)
        self.side = QVBoxLayout(side)
        self.side.setContentsMargins(0, 0, 0, 0)
        self.side.setSpacing(12)
        self.under_board = QVBoxLayout()
        left = QVBoxLayout()
        left.setSpacing(12)
        left.addWidget(self.board, 1)
        left.addLayout(self.under_board)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(20)
        lay.addLayout(left, 1)
        lay.addWidget(side)


class ReviewPage(Page):
    reviewed = Signal(object)           # list[MoveReview]

    def __init__(self, hub: EngineHub):
        super().__init__()
        self.hub = hub
        self.game: chess.pgn.Game | None = None
        self.reviews: list[rv.MoveReview] = []
        self.positions: list[chess.Board] = [chess.Board()]
        self.moves: list[chess.Move] = []
        self.index = 0
        self.busy = False

        self.title = label(tr("no_game"), "title")
        self.time = QComboBox()
        for s in TIMES:
            self.time.addItem(tr("time_per_move", s=s), s)
        self.time.setCurrentIndex(1)
        self.open_button = button(tr("open_pgn"), self.open_file)
        self.paste_button = button(tr("paste_pgn"), self.paste)
        self.sample_button = button(tr("sample"), self.open_sample)
        self.analyse_button = button(tr("analyse"), self.toggle_analysis, "primary")
        self.graph = EvalGraph()
        self.graph.position_clicked.connect(self.go_to)
        self.list = QListWidget()
        self.list.currentRowChanged.connect(lambda r: self.go_to(r + 1) if r >= 0 else None)
        self.verdict, self.detail = label("", "title"), label("", "muted")
        self.counts = label("", "muted")

        self.side.addWidget(self.title)
        self.side.addLayout(row(self.open_button, self.paste_button, self.sample_button))
        self.side.addLayout(row(self.time, None, self.analyse_button))
        self.side.addWidget(card(self.verdict, self.detail))
        self.side.addWidget(self.list, 1)
        self.side.addWidget(self.counts)
        self.under_board.addWidget(self.graph)
        self.under_board.addLayout(row(None, button("«", lambda: self.go_to(0)),
                                       button("‹", lambda: self.go_to(self.index - 1)),
                                       button("›", lambda: self.go_to(self.index + 1)),
                                       button("»", lambda: self.go_to(len(self.moves))), None))
        for key, step in ((Qt.Key_Left, -1), (Qt.Key_Right, 1)):
            shortcut = QShortcut(QKeySequence(key), self, context=Qt.WidgetWithChildrenShortcut)
            shortcut.activated.connect(lambda s=step: self.go_to(self.index + s))

        hub.review_progress.connect(self._progress)
        hub.review_finished.connect(self._finished)
        self._refresh()

    # ---- loading ----
    def open_file(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, tr("open_pgn"), "", "PGN (*.pgn);;* (*)")
        if path:
            self._load_path(Path(path))

    def open_sample(self) -> None:
        self._load_path(resource("samples", "immortal-game-1851.pgn"))

    def paste(self) -> None:
        self.load_text(QGuiApplication.clipboard().text())

    def _load_path(self, path: Path) -> None:
        try:
            self.load_text(path.read_text(encoding="utf-8", errors="replace"))
        except OSError as exc:
            QMessageBox.warning(self, tr("error"), f"{tr('file_error')}\n{exc}")

    def load_text(self, text: str) -> None:
        try:
            games = load_finished_games(text)
        except PgnError as exc:
            QMessageBox.warning(self, tr("error"), "\n".join(filter(None, (tr(exc.key), exc.detail))))
            return
        game = games[0]
        if len(games) > 1:
            names = [f"{i}. {game_title(g)}" for i, g in enumerate(games, 1)]
            name, ok = QInputDialog.getItem(self, tr("nav_review"), tr("pick_game"), names, 0, False)
            if not ok:
                return
            game = games[names.index(name)]
        self.set_game(game)

    def set_game(self, game: chess.pgn.Game) -> None:
        self.game = game
        self.reviews = []
        self.moves = list(game.mainline_moves())
        board = game.board()
        self.positions = [board.copy()]
        for move in self.moves:
            board.push(move)
            self.positions.append(board.copy())
        self.title.setText(game_title(game))
        self.reviewed.emit([])
        self._fill_list()
        self.go_to(0)
        self._refresh()

    # ---- analysis ----
    def toggle_analysis(self) -> None:
        if self.busy:
            self.hub.cancel_review()
            return
        self.busy = True
        self._refresh()
        self._progress(0, len(self.positions))
        self.hub.review(self.game, self.time.currentData())

    def _progress(self, done: int, total: int) -> None:
        if self.busy:
            self.counts.setText(tr("analysing", done=done, total=total))

    def _finished(self, reviews) -> None:
        self.busy = False
        if reviews is not None:
            self.reviews = reviews
            self._fill_list()
            self.reviewed.emit(reviews)
        self.go_to(self.index)
        self._refresh()

    def engine_failed(self) -> None:
        self.busy = False
        self._refresh()

    # ---- display ----
    def _refresh(self) -> None:
        for w in (self.open_button, self.paste_button, self.sample_button, self.time):
            w.setEnabled(not self.busy)
        self.analyse_button.setText(tr("cancel" if self.busy else "analyse"))
        self.analyse_button.setEnabled(self.hub.available and self.game is not None)
        self.graph.set_reviews(self.reviews)
        if self.busy:
            return
        if self.reviews:
            lines = []
            for color, name in ((chess.WHITE, "white"), (chess.BLACK, "black")):
                counts = rv.summary(self.reviews, color)
                lines.append(f"<b>{tr(name)}</b>: " + " · ".join(
                    f"<span style='color:{LABEL_COLORS[k]}'>{tr(k)} {counts[k]}</span>" for k in rv.LABELS))
            self.counts.setText("<br>".join(lines))
        else:
            self.counts.setText(tr("not_analysed") if self.game else "")

    def _fill_list(self) -> None:
        blocker = QSignalBlocker(self.list)
        self.list.clear()
        for i, move in enumerate(self.moves):
            board = self.positions[i]
            text = f"{board.fullmove_number}{'.' if board.turn else '…'} {board.san(move)}"
            item = QListWidgetItem(text)
            if self.reviews:
                r = self.reviews[i]
                item.setText(f"{text}   {rv.format_score(r.after.score)}   {tr(r.label)}")
                item.setForeground(QColor(LABEL_COLORS[r.label]))
            self.list.addItem(item)
        del blocker

    def go_to(self, index: int) -> None:
        self.index = max(0, min(len(self.moves), index))
        i = self.index - 1
        arrows = []
        if i >= 0 and self.reviews:
            r = self.reviews[i]
            self.verdict.setText(f"<span style='color:{LABEL_COLORS[r.label]}'>{tr(r.label)}</span>")
            lines = [tr("played", san=f"{r.number} {r.san}"),
                     tr("evaluation", before=rv.format_score(r.before.score), after=rv.format_score(r.after.score))]
            if r.label != rv.BEST and r.before.best:
                lines += [tr("best_was", san=r.board.san(r.before.best)),
                          tr("line", line=rv.line_san(r.board, r.before.line)), tr("chances_lost", loss=int(r.loss))]
                arrows = [(r.before.best, BEST_ARROW)]
            self.detail.setText("\n".join(lines))
        elif i >= 0:
            board = self.positions[i]
            self.verdict.setText(tr("played", san=board.san(self.moves[i])))
            self.detail.setText("")
        else:
            self.verdict.setText(tr("start_position"))
            self.detail.setText("")
        # With a better move to show, the board stays on the position where the choice was made.
        shown = self.positions[i] if arrows else self.positions[self.index]
        if arrows:
            arrows.insert(0, (self.moves[i], LABEL_COLORS[self.reviews[i].label]))
        self.board.show_position(shown, self.moves[i] if i >= 0 and not arrows else None, arrows)
        blocker = QSignalBlocker(self.list)
        self.list.setCurrentRow(i)
        del blocker
        self.graph.set_current(self.index)


class MistakesPage(Page):
    def __init__(self, hub: EngineHub):
        super().__init__()
        self.hub = hub
        self.reviews: list[rv.MoveReview] = []
        self.items: list[rv.MoveReview] = []
        self.index = 0

        self.color = QComboBox()
        for key, colors in (("both", {chess.WHITE, chess.BLACK}), ("white", {chess.WHITE}), ("black", {chess.BLACK})):
            self.color.addItem(tr(key), colors)
        self.color.currentIndexChanged.connect(lambda _i: self._reload())
        self.heading, self.prompt = label("", "title"), label("", "muted")
        self.feedback = label()
        self.answer_button = button(tr("show_answer"), self.show_answer)
        self.previous_button = button(tr("previous"), lambda: self._go(self.index - 1))
        self.next_button = button(tr("next"), lambda: self._go(self.index + 1), "primary")

        self.side.addWidget(self.color)
        self.side.addWidget(card(self.heading, self.prompt))
        self.side.addWidget(card(self.feedback))
        self.side.addLayout(row(self.previous_button, self.answer_button, None, self.next_button))
        self.side.addStretch(1)
        self.board.move_played.connect(self._played)
        hub.move_checked.connect(self._checked)
        self._reload()

    def set_reviews(self, reviews: list[rv.MoveReview]) -> None:
        self.reviews = reviews
        self._reload()

    def _reload(self) -> None:
        self.items = rv.exercises(self.reviews, self.color.currentData())
        self._go(0)

    def _go(self, index: int) -> None:
        self.index = max(0, min(len(self.items) - 1, index))
        self.feedback.setText("")
        self.feedback.parentWidget().hide()
        has = bool(self.items)
        self.answer_button.setEnabled(has)
        self.previous_button.setEnabled(self.index > 0)
        self.next_button.setEnabled(has and self.index < len(self.items) - 1)
        self.board.interactive = has
        if not has:
            self.heading.setText(tr("nav_mistakes"))
            self.prompt.setText(tr("mistakes_none" if self.reviews else "mistakes_empty"))
            self.board.show_position(chess.Board())
            return
        item = self.items[self.index]
        self.heading.setText(tr("exercise", n=self.index + 1, total=len(self.items)))
        self.prompt.setText(tr("exercise_prompt", side=tr("white" if item.board.turn else "black"),
                               move=f"{item.number} {item.san}", label=tr(item.label).lower()))
        self.board.flipped = item.board.turn == chess.BLACK
        self.board.show_position(item.board)

    def _say(self, text: str, color: str = "") -> None:
        self.feedback.setText(f"<span style='color:{color}'>{text}</span>" if color else text)
        self.feedback.parentWidget().show()

    def _played(self, move: chess.Move) -> None:
        item = self.items[self.index]
        after = item.board.copy()
        after.push(move)
        self.board.interactive = False
        self.board.show_position(after, move)
        self._say(tr("checking"))
        if move == item.before.best:
            self._checked(item, move, 0.0)
        elif move == item.move:         # already judged by the review
            self._checked(item, move, item.loss)
        else:
            self.hub.check_move(item, move)

    def _checked(self, item: rv.MoveReview, move: chess.Move, loss: float) -> None:
        if not self.items or item is not self.items[self.index] or self.board.interactive:
            return
        san = item.board.san(move)
        if move == item.before.best:
            self._say(tr("correct_best", san=san), LABEL_COLORS[rv.BEST])
        elif loss < rv.INACCURACY_LOSS:
            self._say(tr("correct", san=san), LABEL_COLORS[rv.BEST])
        else:
            self._say(tr("wrong", san=san, loss=int(loss)), LABEL_COLORS[rv.MISTAKE])
            self.board.show_position(item.board)
            self.board.interactive = True

    def show_answer(self) -> None:
        item = self.items[self.index]
        self.board.interactive = False
        self.board.show_position(item.board, None, [(item.before.best, BEST_ARROW)])
        self._say(tr("answer", line=rv.line_san(item.board, item.before.line)))

    def engine_failed(self) -> None:
        self._go(self.index)


class TrainPage(Page):
    review_requested = Signal(object)   # chess.pgn.Game, finished

    def __init__(self, hub: EngineHub):
        super().__init__()
        self.hub = hub
        self.position = chess.Board()
        self.user = chess.WHITE
        self.result: str | None = None
        self.playing = False
        self.token = 0                  # replies to abandoned positions carry an old token

        self.color = QComboBox()
        self.color.addItem(tr("white"), chess.WHITE)
        self.color.addItem(tr("black"), chess.BLACK)
        self.level = QSlider(Qt.Horizontal)
        self.level.setRange(0, MAX_SKILL)
        self.level_text = label()
        self.level.valueChanged.connect(lambda n: self.level_text.setText(tr("level", n=n)))
        self.level.setValue(5)
        self.status = label(tr("train_idle"), "title")
        self.moves = label("", "muted")
        self.undo_button = button(tr("undo"), self.undo)
        self.resign_button = button(tr("resign"), self.resign)
        self.save_button = button(tr("save_pgn"), self.save)
        self.review_button = button(tr("review_this"), lambda: self.review_requested.emit(self.to_pgn()), "primary")

        self.side.addWidget(card(label(tr("you_play"), "muted"), self.color, self.level_text, self.level,
                                 button(tr("new_game"), self.new_game, "primary")))
        self.side.addWidget(card(self.status, self.moves))
        self.side.addLayout(row(self.undo_button, self.resign_button, None))
        self.side.addLayout(row(self.save_button, self.review_button, None))
        self.side.addStretch(1)
        self.board.move_played.connect(self._user_move)
        hub.reply_ready.connect(self._reply)
        self._refresh()

    def new_game(self) -> None:
        self.user = self.color.currentData()
        self.position = chess.Board()
        self.result = None
        self.playing = self.hub.available
        self.board.flipped = self.user == chess.BLACK
        self._advance()

    def _advance(self) -> None:
        """Called whenever the position changes: ends the game or asks the engine to move."""
        self.token += 1
        outcome = self.position.outcome(claim_draw=True)
        if outcome:
            self._end(outcome.result())
            return
        if self.playing and self.position.turn != self.user:
            self.hub.reply(self.token, self.position, self.level.value())
        self._refresh()

    def _end(self, result: str) -> None:
        self.token += 1
        self.playing = False
        self.result = result
        self._refresh()

    def _user_move(self, move: chess.Move) -> None:
        self.position.push(move)
        self._advance()

    def _reply(self, token: int, move: chess.Move) -> None:
        if token == self.token and self.playing:
            self.position.push(move)
            self._advance()

    def undo(self) -> None:
        self.position.pop()
        if self.position.turn != self.user and self.position.move_stack:
            self.position.pop()
        self._advance()

    def resign(self) -> None:
        self._end("0-1" if self.user == chess.WHITE else "1-0")

    def to_pgn(self) -> chess.pgn.Game:
        game = chess.pgn.Game.from_board(self.position)
        names = ("AQUA CHESS", f"Stockfish ({self.level.value()})")
        game.headers["Event"] = "AQUA CHESS"
        game.headers["Date"] = datetime.date.today().strftime("%Y.%m.%d")
        game.headers["White"], game.headers["Black"] = names if self.user == chess.WHITE else names[::-1]
        game.headers["Result"] = self.result or "*"
        return game

    def save(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, tr("save_pgn"), "aqua-chess.pgn", "PGN (*.pgn)")
        if not path:
            return
        try:
            Path(path).write_text(f"{self.to_pgn()}\n", encoding="utf-8")
        except OSError as exc:
            QMessageBox.warning(self, tr("error"), f"{tr('file_error')}\n{exc}")

    def _refresh(self) -> None:
        my_turn = self.playing and self.position.turn == self.user
        finished = self.result is not None and bool(self.position.move_stack)
        user_moves = len(self.position.move_stack) + (0 if self.user == chess.WHITE else -1)
        self.board.interactive = my_turn
        last = self.position.move_stack[-1] if self.position.move_stack else None
        self.board.show_position(self.position, last)
        if self.result:
            self.status.setText(tr("game_over", result=self.result))
        elif self.playing:
            self.status.setText(tr("your_turn" if my_turn else "engine_turn"))
        self.moves.setText(chess.Board().variation_san(self.position.move_stack) if last else "")
        self.undo_button.setEnabled(my_turn and user_moves > 0)
        self.resign_button.setEnabled(self.playing and last is not None)
        self.save_button.setEnabled(finished)
        self.review_button.setEnabled(finished)

    def engine_failed(self) -> None:
        self.playing = False
        self._refresh()
