"""Dark mode QSS stylesheet for the podcast studio application."""

DARK_STYLESHEET = """
/* ===== Global ===== */
QWidget {
    background-color: #0d2f66;
    color: #ffe9a6;
    font-family: "Segoe UI", "Ubuntu", "Roboto", sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #0d2f66;
}

/* ===== Menu Bar ===== */
QMenuBar {
    background-color: #11489c;
    color: #ffe9a6;
    border-bottom: 1px solid #0f3f8a;
    padding: 2px;
}

QMenuBar::item:selected {
    background-color: #0f3f8a;
    border-radius: 4px;
}

QMenu {
    background-color: #11489c;
    color: #ffe9a6;
    border: 1px solid #0f3f8a;
    border-radius: 4px;
    padding: 4px;
}

QMenu::item:selected {
    background-color: #0f3f8a;
    border-radius: 3px;
}

/* ===== Buttons ===== */
QPushButton {
    background-color: #11489c;
    color: #ffe9a6;
    border: 1px solid #0f3f8a;
    border-radius: 6px;
    padding: 8px 16px;
    min-height: 20px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #0f3f8a;
    border-color: #ffbf03;
}

QPushButton:pressed {
    background-color: #ffbf03;
}

QPushButton:disabled {
    background-color: #0a234d;
    color: #7d8fb0;
    border-color: #0f2e63;
}

/* Record button */
QPushButton#recordButton {
    background-color: #8b0000;
    color: #ffffff;
    border: 2px solid #cc0000;
    border-radius: 24px;
    min-width: 48px;
    min-height: 48px;
    max-width: 48px;
    max-height: 48px;
    font-size: 20px;
    font-weight: bold;
}

QPushButton#recordButton:hover {
    background-color: #aa0000;
    border-color: #ff3333;
}

QPushButton#recordButton:pressed {
    background-color: #cc0000;
}

QPushButton#recordButton:disabled {
    background-color: #3a1a1a;
    border-color: #4a2020;
    color: #6a4040;
}

/* Stop button */
QPushButton#stopButton {
    background-color: #0f3c81;
    color: #ffe9a6;
    border: 2px solid #1352ad;
    border-radius: 24px;
    min-width: 48px;
    min-height: 48px;
    max-width: 48px;
    max-height: 48px;
    font-size: 20px;
    font-weight: bold;
}

QPushButton#stopButton:hover {
    background-color: #1352ad;
    border-color: #1a67d1;
}

QPushButton#stopButton:pressed {
    background-color: #1860c4;
}

QPushButton#stopButton:disabled {
    background-color: #0a234d;
    border-color: #0f2e63;
    color: #6f84a8;
}

/* Play button */
QPushButton#playButton {
    background-color: #0a4a2a;
    color: #ffe9a6;
    border: 2px solid #1a7a4a;
    border-radius: 24px;
    min-width: 48px;
    min-height: 48px;
    max-width: 48px;
    max-height: 48px;
    font-size: 20px;
    font-weight: bold;
}

QPushButton#playButton:hover {
    background-color: #1a7a4a;
    border-color: #2aaa6a;
}

QPushButton#playButton:pressed {
    background-color: #2aaa6a;
}

QPushButton#playButton:disabled {
    background-color: #111a17;
    border-color: #1a2a22;
    color: #3a4a3e;
}

/* Finish & Share button */
QPushButton#finishButton {
    background-color: #ffbf03;
    color: #ffffff;
    border: 1px solid #ffd24d;
    font-weight: bold;
    padding: 8px 20px;
}

QPushButton#finishButton:hover {
    background-color: #ffd24d;
    border-color: #ffe08a;
}

/* Clear button */
QPushButton#clearButton {
    background-color: #3a1a1a;
    color: #ff8888;
    border: 1px solid #5a2a2a;
}

QPushButton#clearButton:hover {
    background-color: #5a2a2a;
    border-color: #8a3a3a;
}

/* Delete take button */
QPushButton#deleteButton {
    background-color: transparent;
    border: none;
    color: #ff6666;
    padding: 2px 6px;
    font-size: 14px;
    min-width: 24px;
    min-height: 24px;
}

QPushButton#deleteButton:hover {
    color: #ff3333;
    background-color: rgba(255, 50, 50, 0.15);
    border-radius: 4px;
}

/* Trim take button */
QPushButton#trimButton {
    background-color: transparent;
    border: none;
    color: #66b3ff;
    padding: 2px 6px;
    font-size: 12px;
    min-width: 24px;
    min-height: 24px;
}

QPushButton#trimButton:hover {
    color: #3399ff;
    background-color: rgba(50, 153, 255, 0.15);
    border-radius: 4px;
}

/* ===== Line Edits ===== */
QLineEdit {
    background-color: #0b2a59;
    color: #ffe9a6;
    border: 1px solid #0f3f8a;
    border-radius: 6px;
    padding: 6px 10px;
    selection-background-color: #ffbf03;
    min-height: 20px;
}

QLineEdit:focus {
    border-color: #ffbf03;
    background-color: #0e346f;
}

QLineEdit:disabled {
    background-color: #0a234d;
    color: #7d8fb0;
}

/* ===== Labels ===== */
QLabel {
    color: #ffd86b;
    background-color: transparent;
}

QLabel#headerLabel {
    color: #ffe9a6;
    font-size: 14px;
    font-weight: bold;
}

QLabel#timerLabel {
    color: #ff6666;
    font-size: 16px;
    font-weight: bold;
    font-family: "Consolas", "Courier New", monospace;
}

/* ===== List Widget (Takes) ===== */
QListWidget {
    background-color: #0b2a59;
    color: #ffe9a6;
    border: 1px solid #0f3f8a;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}

QListWidget::item {
    background-color: #11489c;
    border: 1px solid transparent;
    border-radius: 4px;
    padding: 6px;
    margin: 2px 0;
}

QListWidget::item:selected {
    background-color: #0f3f8a;
    border: 1px solid #ffbf03;
}

QListWidget::item:hover {
    background-color: #133f88;
    border: 1px solid #0f3f8a;
}

/* ===== Scroll Bars ===== */
QScrollBar:vertical {
    background-color: #0b2a59;
    width: 10px;
    border-radius: 5px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #0f3f8a;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #ffbf03;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: #0b2a59;
    height: 10px;
    border-radius: 5px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background-color: #0f3f8a;
    border-radius: 5px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #ffbf03;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ===== Splitter ===== */
QSplitter::handle {
    background-color: #0f3f8a;
    width: 2px;
}

QSplitter::handle:hover {
    background-color: #ffbf03;
}

/* ===== Combo Box ===== */
QComboBox {
    background-color: #0b2a59;
    color: #ffe9a6;
    border: 1px solid #0f3f8a;
    border-radius: 6px;
    padding: 6px 10px;
    min-height: 20px;
}

QComboBox:hover {
    border-color: #ffbf03;
}

QComboBox::drop-down {
    background-color: #11489c;
    border-left: 1px solid #0f3f8a;
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
    width: 24px;
}

QComboBox QAbstractItemView {
    background-color: #0b2a59;
    color: #ffe9a6;
    border: 1px solid #0f3f8a;
    selection-background-color: #0f3f8a;
    border-radius: 4px;
}

/* ===== Group Box ===== */
QGroupBox {
    border: 1px solid #0f3f8a;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 16px;
    font-weight: bold;
    color: #ffd86b;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #ffe9a6;
}

/* ===== Dialog ===== */
QDialog {
    background-color: #0d2f66;
}

/* ===== Message Box ===== */
QMessageBox {
    background-color: #0d2f66;
}

QMessageBox QLabel {
    color: #ffe9a6;
}

/* ===== Slider ===== */
QSlider::groove:horizontal {
    background-color: #0b2a59;
    height: 6px;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background-color: #ffbf03;
    width: 14px;
    height: 14px;
    margin: -4px 0;
    border-radius: 7px;
}

QSlider::handle:horizontal:hover {
    background-color: #ffd24d;
}

/* ===== Frame Separators ===== */
QFrame#separator {
    background-color: #0f3f8a;
    max-height: 1px;
}

/* ===== Tool Tip ===== */
QToolTip {
    background-color: #11489c;
    color: #ffe9a6;
    border: 1px solid #0f3f8a;
    border-radius: 4px;
    padding: 4px;
}
"""
