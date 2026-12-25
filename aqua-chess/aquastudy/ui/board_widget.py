"""The program's own chess board: shows a position and lets the user move by click or drag."""
from __future__ import annotations

import math

import chess
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QMenu, QWidget

from ..i18n import tr
from .theme import AQUA

GLYPHS = {chess.KING: "♚", chess.QUEEN: "♛", chess.ROOK: "♜", chess.BISHOP: "♝", chess.KNIGHT: "♞", chess.PAWN: "♟"}
LIGHT, DARK = QColor("#CFE3E4"), QColor("#3E7F86")
BEST_ARROW = AQUA
PROMOTIONS = ((chess.QUEEN, "queen"), (chess.ROOK, "rook"), (chess.BISHOP, "bishop"), (chess.KNIGHT, "knight"))


class BoardWidget(QWidget):
    move_played = Signal(object)        # chess.Move, always legal

    def __init__(self):
        super().__init__()
        self.board = chess.Board()
        self.flipped = False
        self.interactive = False
        self.last_move: chess.Move | None = None
        self.arrows: list[tuple[chess.Move, str]] = []
        self._selected: int | None = None
        self._drag_pos: QPointF | None = None
        self.setMinimumSize(440, 440)

    def show_position(self, board: chess.Board, last_move: chess.Move | None = None,
                      arrows: list[tuple[chess.Move, str]] | None = None) -> None:
        self.board = board.copy()
        self.last_move = last_move
        self.arrows = arrows or []
        self._selected = self._drag_pos = None
        self.update()

    # ---- geometry ----
    def _layout(self) -> tuple[float, float, float]:
        cell = min(self.width(), self.height()) // 8
        return cell, (self.width() - cell * 8) / 2, (self.height() - cell * 8) / 2

    def _rect(self, square: int) -> QRectF:
        cell, x0, y0 = self._layout()
        file, rank = chess.square_file(square), chess.square_rank(square)
        col, row = (7 - file, rank) if self.flipped else (file, 7 - rank)
        return QRectF(x0 + col * cell, y0 + row * cell, cell, cell)

    def _square_at(self, pos: QPointF) -> int | None:
        return next((s for s in chess.SQUARES if self._rect(s).contains(pos)), None)

    # ---- painting ----
    def paintEvent(self, _event):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cell = self._layout()[0]
        targets = {m.to_square for m in self.board.legal_moves if m.from_square == self._selected}
        for square in chess.SQUARES:
            self._paint_square(p, square, cell)
        for square, piece in self.board.piece_map().items():
            if not (self._drag_pos and square == self._selected):
                self._paint_piece(p, piece, self._rect(square))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 60, 62, 150))
        for square in targets:
            p.drawEllipse(self._rect(square).center(), cell * 0.14, cell * 0.14)
        for move, color in self.arrows:
            self._paint_arrow(p, move, QColor(color), cell)
        if self._drag_pos and self._selected is not None and (piece := self.board.piece_at(self._selected)):
            self._paint_piece(p, piece, QRectF(self._drag_pos.x() - cell / 2, self._drag_pos.y() - cell / 2, cell, cell))

    def _paint_square(self, p: QPainter, square: int, cell: float) -> None:
        rect = self._rect(square)
        light = (chess.square_file(square) + chess.square_rank(square)) % 2 == 1
        p.fillRect(rect, LIGHT if light else DARK)
        if self.last_move and square in (self.last_move.from_square, self.last_move.to_square):
            p.fillRect(rect, QColor(0, 230, 224, 95))
        if square == self._selected:
            p.fillRect(rect, QColor(0, 230, 224, 150))
        if self.board.is_check() and square == self.board.king(self.board.turn):
            p.fillRect(rect, QColor(255, 90, 95, 150))
        font = QFont("Segoe UI")
        font.setPixelSize(max(9, int(cell * 0.16)))
        font.setBold(True)
        p.setFont(font)
        p.setPen(DARK if light else LIGHT)
        inner = rect.adjusted(4, 2, -4, -2)
        if chess.square_rank(square) == (7 if self.flipped else 0):
            p.drawText(inner, Qt.AlignRight | Qt.AlignBottom, chess.FILE_NAMES[chess.square_file(square)])
        if chess.square_file(square) == (7 if self.flipped else 0):
            p.drawText(inner, Qt.AlignLeft | Qt.AlignTop, chess.RANK_NAMES[chess.square_rank(square)])

    @staticmethod
    def _paint_piece(p: QPainter, piece: chess.Piece, rect: QRectF) -> None:
        font = QFont("Segoe UI Symbol")
        font.setPixelSize(int(rect.width() * 0.8))
        path = QPainterPath()
        path.addText(0, 0, font, GLYPHS[piece.piece_type])
        path.translate(rect.center() - path.boundingRect().center())
        white = piece.color == chess.WHITE
        p.setPen(QPen(QColor("#10292C" if white else "#9FD9DA"), max(1.0, rect.width() * 0.022)))
        p.setBrush(QColor("#FFFFFF" if white else "#0B1A1D"))
        p.drawPath(path)

    def _paint_arrow(self, p: QPainter, move: chess.Move, color: QColor, cell: float) -> None:
        start, end = self._rect(move.from_square).center(), self._rect(move.to_square).center()
        angle = math.atan2(end.y() - start.y(), end.x() - start.x())
        length = math.hypot(end.x() - start.x(), end.y() - start.y())
        half, head, wing = cell * 0.08, cell * 0.36, cell * 0.2
        shape = [(cell * 0.2, -half), (length - head, -half), (length - head, -wing), (length, 0),
                 (length - head, wing), (length - head, half), (cell * 0.2, half)]
        cos, sin = math.cos(angle), math.sin(angle)
        color.setAlpha(215)
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawPolygon(QPolygonF([QPointF(start.x() + x * cos - y * sin, start.y() + x * sin + y * cos)
                                 for x, y in shape]))

    # ---- input ----
    def mousePressEvent(self, event):  # noqa: N802
        if not self.interactive or event.button() != Qt.LeftButton:
            return
        square = self._square_at(event.position())
        piece = self.board.piece_at(square) if square is not None else None
        if piece and piece.color == self.board.turn:
            self._selected, self._drag_pos = square, event.position()
        elif self._selected is not None:
            self._try_move(square, event.globalPosition().toPoint())
        self.update()

    def mouseMoveEvent(self, event):  # noqa: N802
        if self._drag_pos is not None:
            self._drag_pos = event.position()
            self.update()

    def mouseReleaseEvent(self, event):  # noqa: N802
        if self._drag_pos is None:
            return
        self._drag_pos = None
        square = self._square_at(event.position())
        if square != self._selected:
            self._try_move(square, event.globalPosition().toPoint())
        self.update()

    def _try_move(self, target: int | None, menu_pos) -> None:
        origin, self._selected = self._selected, None
        if target is None or origin is None:
            return
        options = [m for m in self.board.legal_moves if m.from_square == origin and m.to_square == target]
        if len(options) > 1:
            menu = QMenu(self)
            menu.addSection(tr("promotion"))
            actions = {menu.addAction(tr(key)): piece for piece, key in PROMOTIONS}
            chosen = menu.exec(menu_pos)
            options = [m for m in options if chosen and m.promotion == actions[chosen]]
        if options:
            self.move_played.emit(options[0])
