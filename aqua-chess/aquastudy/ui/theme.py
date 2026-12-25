"""AQUA palette and the application style sheet."""
from ..core import review

AQUA = "#00E6E0"
BACKGROUND = "#05090C"
SURFACE = "#0C1418"
RAISED = "#132026"
BORDER = "#1E3239"
TEXT = "#E8F6F6"
MUTED = "#8AA6AB"

LABEL_COLORS = {
    review.BEST: AQUA,
    review.GOOD: "#7FA8A6",
    review.INACCURACY: "#F2C94C",
    review.MISTAKE: "#F2994A",
    review.BLUNDER: "#FF5A5F",
}

STYLE = f"""
* {{ font-family: "Segoe UI"; font-size: 14px; color: {TEXT}; }}
QMainWindow, QDialog, QMessageBox {{ background: {BACKGROUND}; }}
#sidebar {{ background: {SURFACE}; border-right: 1px solid {BORDER}; }}
#brand {{ font-family: "Bahnschrift"; font-size: 22px; font-weight: 700; color: {AQUA}; }}
#title {{ font-size: 18px; font-weight: 600; }}
#muted {{ color: {MUTED}; }}
#card {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 10px; }}
#card QLabel {{ background: transparent; }}
QPushButton {{ background: {RAISED}; border: 1px solid {BORDER}; border-radius: 7px; padding: 8px 14px; }}
QPushButton:hover {{ border-color: {AQUA}; }}
QPushButton:disabled {{ color: #4C6166; border-color: {RAISED}; }}
QPushButton#primary {{ background: {AQUA}; color: #00201F; font-weight: 600; border-color: {AQUA}; }}
QPushButton#primary:disabled {{ background: #0D5553; color: #06302F; border-color: #0D5553; }}
QPushButton#nav {{ background: transparent; border: none; text-align: left; padding: 11px 14px; }}
QPushButton#nav:hover {{ background: {RAISED}; }}
QPushButton#nav:checked {{ background: {RAISED}; color: {AQUA}; font-weight: 600; }}
QComboBox {{ background: {RAISED}; border: 1px solid {BORDER}; border-radius: 7px; padding: 7px 10px; }}
QComboBox QAbstractItemView {{ background: {RAISED}; selection-background-color: {BORDER}; }}
QListWidget {{ background: {SURFACE}; border: 1px solid {BORDER}; border-radius: 10px; padding: 4px; outline: 0; }}
QListWidget::item {{ padding: 5px 8px; border-radius: 5px; }}
QListWidget::item:selected {{ background: {BORDER}; color: {TEXT}; }}
QSlider::groove:horizontal {{ height: 4px; background: {BORDER}; border-radius: 2px; }}
QSlider::handle:horizontal {{ width: 16px; margin: -6px 0; border-radius: 8px; background: {AQUA}; }}
QScrollBar:vertical {{ background: transparent; width: 10px; }}
QScrollBar::handle:vertical {{ background: {BORDER}; border-radius: 5px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
"""
