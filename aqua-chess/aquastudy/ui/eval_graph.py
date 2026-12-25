"""Clickable graph of White's winning chances through the game."""
from __future__ import annotations

import chess
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from ..core.review import ERRORS, MoveReview, win_percent
from .theme import AQUA, BORDER, LABEL_COLORS, SURFACE


class EvalGraph(QWidget):
    position_clicked = Signal(int)      # number of moves played

    def __init__(self):
        super().__init__()
        self._reviews: list[MoveReview] = []
        self._current = 0
        self.setFixedHeight(96)

    def set_reviews(self, reviews: list[MoveReview]) -> None:
        self._reviews = reviews
        self.update()

    def set_current(self, index: int) -> None:
        self._current = index
        self.update()

    def _points(self) -> list[QPointF]:
        chances = [win_percent(self._reviews[0].before.score, chess.WHITE)]
        chances += [win_percent(r.after.score, chess.WHITE) for r in self._reviews]
        step = (self.width() - 16) / (len(chances) - 1)
        return [QPointF(8 + i * step, 8 + (self.height() - 16) * (1 - c / 100)) for i, c in enumerate(chances)]

    def paintEvent(self, _event):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor(BORDER))
        p.setBrush(QColor(SURFACE))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 10, 10)
        middle = self.height() / 2
        p.drawLine(QPointF(8, middle), QPointF(self.width() - 8, middle))
        if not self._reviews:
            return
        points = self._points()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(0, 230, 224, 45))
        p.drawPolygon(QPolygonF([QPointF(points[0].x(), middle), *points, QPointF(points[-1].x(), middle)]))
        p.setPen(QPen(QColor(AQUA), 2))
        p.drawPolyline(QPolygonF(points))
        current = points[min(self._current, len(points) - 1)]
        p.setPen(QPen(QColor("#FFFFFF"), 1))
        p.drawLine(QPointF(current.x(), 8), QPointF(current.x(), self.height() - 8))
        p.setPen(Qt.NoPen)
        for review, point in zip(self._reviews, points[1:]):
            if review.label in ERRORS:
                p.setBrush(QColor(LABEL_COLORS[review.label]))
                p.drawEllipse(point, 4, 4)

    def mousePressEvent(self, event):  # noqa: N802
        if self._reviews:
            step = (self.width() - 16) / len(self._reviews)
            index = round((event.position().x() - 8) / step)
            self.position_clicked.emit(max(0, min(len(self._reviews), index)))
