"""Entry point for the Podcast Studio."""

import sys
from PySide6.QtWidgets import QApplication
from podcast_studio.main_window import MainWindow
from podcast_studio.styles import DARK_STYLESHEET

def main():
    app = QApplication(sys.argv)
    # Apply dark theme
    app.setStyleSheet(DARK_STYLESHEET)
    
    # Run main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
