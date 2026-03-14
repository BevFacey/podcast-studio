"""Vertical VU meter widget for displaying audio levels."""

import math
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient
from PySide6.QtCore import Qt, QTimer, QRectF

class VUMeter(QWidget):
    """A vertical VU meter with gradient and peak hold."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(20)
        self.setMaximumWidth(40)
        
        self._rms = 0.0
        self._peak = 0.0
        self._peak_hold = 0.0
        self._peak_decay = 0.05
        
        # Colors
        self._bg_color = QColor("#0d1b2a")
        self._border_color = QColor("#0f3460")
        
        # We need a timer to decay the peak hold
        self._decay_timer = QTimer(self)
        self._decay_timer.setInterval(50)  # 20fps decay update
        self._decay_timer.timeout.connect(self._update_decay)
        self._decay_timer.start()

    def set_levels(self, rms, peak):
        """Update the meter levels (0.0 to 1.0 ideally)."""
        # Convert to dB roughly, then map back to 0-1 for display
        # Let's say -60dB is 0, 0dB is 1
        def to_linear(val):
            if val < 1e-6:
                return 0.0
            db = 20 * math.log10(val)
            # Map -60 to 0 to 0 to 1
            linear = (db + 60) / 60
            return max(0.0, min(1.0, linear))
            
        self._rms = to_linear(rms)
        self._peak = to_linear(peak)
        
        if self._peak > self._peak_hold:
            self._peak_hold = self._peak
            
        self.update()

    def reset(self):
        """Reset levels to 0."""
        self._rms = 0.0
        self._peak = 0.0
        self._peak_hold = 0.0
        self.update()

    def _update_decay(self):
        """Decay the peak hold value."""
        if self._peak_hold > 0:
            self._peak_hold -= self._peak_decay
            if self._peak_hold < 0:
                self._peak_hold = 0
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # Draw background
        painter.fillRect(0, 0, w, h, self._bg_color)
        painter.setPen(QPen(self._border_color, 1))
        painter.drawRect(0, 0, w - 1, h - 1)
        
        # Create gradient for the meter
        # Green at bottom, yellow in middle, red at top
        gradient = QLinearGradient(0, h, 0, 0)
        gradient.setColorAt(0.0, QColor("#00cc00"))
        gradient.setColorAt(0.7, QColor("#cccc00"))
        gradient.setColorAt(0.9, QColor("#cc0000"))
        gradient.setColorAt(1.0, QColor("#ff0000"))
        
        # Draw RMS bar (filled)
        rms_h = self._rms * h
        rms_rect = QRectF(2, h - rms_h, w - 4, rms_h)
        painter.fillRect(rms_rect, gradient)
        
        # Draw Peak bar (thinner, filled over RMS)
        peak_h = self._peak * h
        if peak_h > rms_h:
            peak_rect = QRectF(w/2 - 2, h - peak_h, 4, peak_h - rms_h)
            painter.fillRect(peak_rect, gradient)
            
        # Draw Peak Hold line
        if self._peak_hold > 0:
            hold_y = h - (self._peak_hold * h)
            if self._peak_hold > 0.9:
                hold_color = QColor("#ff0000")
            elif self._peak_hold > 0.7:
                hold_color = QColor("#cccc00")
            else:
                hold_color = QColor("#00cc00")
                
            painter.setPen(QPen(hold_color, 2))
            painter.drawLine(2, int(hold_y), w - 3, int(hold_y))
