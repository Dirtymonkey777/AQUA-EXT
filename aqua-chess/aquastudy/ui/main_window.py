from __future__ import annotations

from PySide6.QtCore import QSettings
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QHBoxLayout, QMainWindow, QMessageBox, QPushButton,
                               QStackedWidget, QVBoxLayout, QWidget)

from .. import APP_NAME, __version__
from ..i18n import LANGUAGES, language, tr
from .engine_hub import EngineHub
from .pages import MistakesPage, ReviewPage, TrainPage, label


class MainWindow(QMainWindow):
    def __init__(self, hub: EngineHub, settings: QSettings):
        super().__init__()
        self.hub = hub
        self.settings = settings
        self.setWindowTitle(APP_NAME)
        self.resize(1240, 800)

        self.review = ReviewPage(hub)
        self.mistakes = MistakesPage(hub)
        self.train = TrainPage(hub)
        self.stack = QStackedWidget()
        self.nav = QButtonGroup(self)
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        lay = QVBoxLayout(sidebar)
        lay.setContentsMargins(12, 22, 12, 16)
        lay.addWidget(label(APP_NAME, "brand"))
        lay.addSpacing(16)
        for i, (page, key) in enumerate(((self.review, "nav_review"), (self.mistakes, "nav_mistakes"),
                                         (self.train, "nav_train"))):
            self.stack.addWidget(page)
            nav_button = QPushButton(tr(key))
            nav_button.setObjectName("nav")
            nav_button.setCheckable(True)
            self.nav.addButton(nav_button, i)
            lay.addWidget(nav_button)
        lay.addStretch(1)
        lay.addWidget(label(tr("language"), "muted"))
        self.languages = QComboBox()
        for code, name in LANGUAGES.items():
            self.languages.addItem(name, code)
        self.languages.setCurrentIndex(self.languages.findData(language()))
        self.languages.activated.connect(self._change_language)
        lay.addWidget(self.languages)
        lay.addWidget(label(f"v{__version__}", "muted"))
        self.nav.idClicked.connect(self.stack.setCurrentIndex)
        self.nav.button(0).setChecked(True)

        root = QWidget()
        root_lay = QHBoxLayout(root)
        root_lay.setContentsMargins(0, 0, 0, 0)
        root_lay.setSpacing(0)
        root_lay.addWidget(sidebar)
        root_lay.addWidget(self.stack, 1)
        self.setCentralWidget(root)

        self.review.reviewed.connect(self.mistakes.set_reviews)
        self.train.review_requested.connect(self._review_training_game)
        hub.failed.connect(self._engine_failed)

    def open_page(self, index: int) -> None:
        self.nav.button(index).setChecked(True)
        self.stack.setCurrentIndex(index)

    def _review_training_game(self, game) -> None:
        if self.review.busy:
            self.open_page(0)
            return
        self.review.set_game(game)
        self.open_page(0)
        self.review.toggle_analysis()

    def _change_language(self) -> None:
        self.settings.setValue("language", self.languages.currentData())
        QMessageBox.information(self, APP_NAME, tr("language_restart"))

    def _engine_failed(self, detail: str) -> None:
        for page in (self.review, self.mistakes, self.train):
            page.engine_failed()
        QMessageBox.warning(self, tr("error"), tr("engine_failed", detail=detail))

    def closeEvent(self, event):  # noqa: N802
        self.hub.shutdown()
        super().closeEvent(event)
