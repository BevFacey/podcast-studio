"""Dark mode QSS stylesheet for the podcast studio application."""

DARK_STYLESHEET = """
/* ===== Global ===== */
QWidget {
    background-color: #1a1a2e;
    color: #e0e0e0;
    font-family: "Segoe UI", "Ubuntu", "Roboto", sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #1a1a2e;
}

/* ===== Menu Bar ===== */
QMenuBar {
    background-color: #16213e;
    color: #e0e0e0;
    border-bottom: 1px solid #0f3460;
    padding: 2px;
}

QMenuBar::item:selected {
    background-color: #0f3460;
    border-radius: 4px;
}

QMenu {
    background-color: #16213e;
    color: #e0e0e0;
    border: 1px solid #0f3460;
    border-radius: 4px;
    padding: 4px;
}

QMenu::item:selected {
    background-color: #0f3460;
    border-radius: 3px;
}

/* ===== Buttons ===== */
QPushButton {
    background-color: #16213e;
    color: #e0e0e0;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 8px 16px;
    min-height: 20px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #0f3460;
    border-color: #533483;
}

QPushButton:pressed {
    background-color: #533483;
}

QPushButton:disabled {
    background-color: #111827;
    color: #4a4a6a;
    border-color: #1a1a3e;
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
    background-color: #1a3a5c;
    color: #e0e0e0;
    border: 2px solid #2a5a8c;
    border-radius: 24px;
    min-width: 48px;
    min-height: 48px;
    max-width: 48px;
    max-height: 48px;
    font-size: 20px;
    font-weight: bold;
}

QPushButton#stopButton:hover {
    background-color: #2a5a8c;
    border-color: #4a8abc;
}

QPushButton#stopButton:pressed {
    background-color: #3a7aac;
}

QPushButton#stopButton:disabled {
    background-color: #111827;
    border-color: #1a2a3e;
    color: #3a4a5a;
}

/* Play button */
QPushButton#playButton {
    background-color: #0a4a2a;
    color: #e0e0e0;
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
    background-color: #533483;
    color: #ffffff;
    border: 1px solid #7a4abf;
    font-weight: bold;
    padding: 8px 20px;
}

QPushButton#finishButton:hover {
    background-color: #7a4abf;
    border-color: #9a6adf;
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
    background-color: #0d1b2a;
    color: #e0e0e0;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 6px 10px;
    selection-background-color: #533483;
    min-height: 20px;
}

QLineEdit:focus {
    border-color: #533483;
    background-color: #111d2e;
}

QLineEdit:disabled {
    background-color: #111827;
    color: #4a4a6a;
}

/* ===== Labels ===== */
QLabel {
    color: #b0b0c0;
    background-color: transparent;
}

QLabel#headerLabel {
    color: #e0e0e0;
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
    background-color: #0d1b2a;
    color: #e0e0e0;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 4px;
    outline: none;
}

QListWidget::item {
    background-color: #16213e;
    border: 1px solid transparent;
    border-radius: 4px;
    padding: 6px;
    margin: 2px 0;
}

QListWidget::item:selected {
    background-color: #0f3460;
    border: 1px solid #533483;
}

QListWidget::item:hover {
    background-color: #1a2a4e;
    border: 1px solid #0f3460;
}

/* ===== Scroll Bars ===== */
QScrollBar:vertical {
    background-color: #0d1b2a;
    width: 10px;
    border-radius: 5px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background-color: #0f3460;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #533483;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: #0d1b2a;
    height: 10px;
    border-radius: 5px;
    margin: 0;
}

QScrollBar::handle:horizontal {
    background-color: #0f3460;
    border-radius: 5px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #533483;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ===== Splitter ===== */
QSplitter::handle {
    background-color: #0f3460;
    width: 2px;
}

QSplitter::handle:hover {
    background-color: #533483;
}

/* ===== Combo Box ===== */
QComboBox {
    background-color: #0d1b2a;
    color: #e0e0e0;
    border: 1px solid #0f3460;
    border-radius: 6px;
    padding: 6px 10px;
    min-height: 20px;
}

QComboBox:hover {
    border-color: #533483;
}

QComboBox::drop-down {
    background-color: #16213e;
    border-left: 1px solid #0f3460;
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
    width: 24px;
}

QComboBox QAbstractItemView {
    background-color: #0d1b2a;
    color: #e0e0e0;
    border: 1px solid #0f3460;
    selection-background-color: #0f3460;
    border-radius: 4px;
}

/* ===== Group Box ===== */
QGroupBox {
    border: 1px solid #0f3460;
    border-radius: 6px;
    margin-top: 12px;
    padding-top: 16px;
    font-weight: bold;
    color: #b0b0c0;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #e0e0e0;
}

/* ===== Dialog ===== */
QDialog {
    background-color: #1a1a2e;
}

/* ===== Message Box ===== */
QMessageBox {
    background-color: #1a1a2e;
}

QMessageBox QLabel {
    color: #e0e0e0;
}

/* ===== Slider ===== */
QSlider::groove:horizontal {
    background-color: #0d1b2a;
    height: 6px;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background-color: #533483;
    width: 14px;
    height: 14px;
    margin: -4px 0;
    border-radius: 7px;
}

QSlider::handle:horizontal:hover {
    background-color: #7a4abf;
}

/* ===== Frame Separators ===== */
QFrame#separator {
    background-color: #0f3460;
    max-height: 1px;
}

/* ===== Tool Tip ===== */
QToolTip {
    background-color: #16213e;
    color: #e0e0e0;
    border: 1px solid #0f3460;
    border-radius: 4px;
    padding: 4px;
}
"""
