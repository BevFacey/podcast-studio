"""Waveform visualization widget with scrubbing and zooming capabilities."""

import numpy as np
from PySide6.QtWidgets import QWidget, QVBoxLayout, QSlider, QHBoxLayout
from PySide6.QtCore import Qt, Signal, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush

class WaveformCanvas(QWidget):
    """The actual canvas that draws the waveform."""
    
    seek_requested = Signal(float)  # Emitted with time in seconds when clicked

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(150)
        
        # Data and state
        self._audio_data = np.array([], dtype=np.float32)
        self._sample_rate = 44100
        
        self._zoom_level = 1.0  # 1.0 means fit current data or show full view
        self._offset_x = 0  # Scroll offset in pixels
        
        self._is_recording = False
        self._is_playing = False
        self._playback_pos_sec = 0.0
        
        # Colors (Dark mode)
        self._bg_color = QColor("#0d1b2a")
        self._wave_color = QColor("#533483")
        self._wave_color_recording = QColor("#cc0000")
        self._ruler_color = QColor("#0f3460")
        self._text_color = QColor("#b0b0c0")
        self._cursor_color = QColor("#ffaa00")
        self._grid_color = QColor("#16213e")

    def set_audio_data(self, data, sample_rate=44100):
        """Set the complete audio data to display."""
        self._audio_data = data
        self._sample_rate = sample_rate
        self.update()

    def append_audio_chunk(self, chunk):
        """Append a chunk of audio data (used during live recording)."""
        if len(self._audio_data) == 0:
            self._audio_data = chunk
        else:
            self._audio_data = np.concatenate((self._audio_data, chunk))
        self.update()

    def clear(self):
        """Clear the waveform data."""
        self._audio_data = np.array([], dtype=np.float32)
        self._playback_pos_sec = 0.0
        self._is_recording = False
        self._is_playing = False
        self._offset_x = 0
        self.update()

    def set_recording(self, recording):
        """Set recording mode (changes color and auto-scrolls)."""
        self._is_recording = recording
        self.update()

    def set_playing(self, playing):
        self._is_playing = playing
        self.update()

    def set_playback_position(self, seconds):
        """Update playback cursor position."""
        self._playback_pos_sec = seconds
        self.update()

    def set_zoom(self, zoom):
        """Set zoom level (>1 is zoomed in)."""
        self._zoom_level = max(1.0, zoom)
        self.update()

    @property
    def duration(self):
        """Duration of current data in seconds."""
        if len(self._audio_data) == 0:
            return 0.0
        return len(self._audio_data) / self._sample_rate

    def mousePressEvent(self, event):
        """Handle click for scrubbing."""
        if self._is_recording or len(self._audio_data) == 0:
            return
            
        if event.button() == Qt.LeftButton:
            x_pos = event.pos().x()
            sec = self._x_to_time(x_pos)
            self.seek_requested.emit(sec)

    def mouseMoveEvent(self, event):
        """Handle drag for scrubbing/panning if needed."""
        # For simple scrubbing, we can emit seek continuously if button is held
        if self._is_recording or len(self._audio_data) == 0:
            return
            
        if event.buttons() & Qt.LeftButton:
            x_pos = event.pos().x()
            sec = self._x_to_time(x_pos)
            self.seek_requested.emit(sec)

    def wheelEvent(self, event):
        """Handle mouse wheel for zooming."""
        if self._is_recording:
            return
            
        delta = event.angleDelta().y()
        zoom_factor = 1.1 if delta > 0 else 0.9
        self.set_zoom(self._zoom_level * zoom_factor)

    def _time_to_x(self, seconds, width):
        """Convert a time in seconds to an x-coordinate."""
        dur = max(self.duration, 1.0)  # avoid div by zero, baseline 1s
        # Total pixels representing the full audio if fully unzoomed
        total_pixels = width * self._zoom_level
        x = (seconds / dur) * total_pixels
        return x - self._offset_x

    def _x_to_time(self, x, width=None):
        """Convert an x-coordinate to time in seconds."""
        if width is None:
            width = self.width()
        dur = max(self.duration, 1.0)
        total_pixels = width * self._zoom_level
        x_abs = x + self._offset_x
        sec = (x_abs / total_pixels) * dur
        return max(0.0, min(sec, self.duration))

    def paintEvent(self, event):
        """Draw the waveform, ruler, and cursor."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        
        w = self.width()
        h = self.height()
        half_h = h / 2.0
        
        # 1. Fill background
        painter.fillRect(0, 0, w, h, self._bg_color)
        
        dur = max(self.duration, 1.0)  # at least 1s on timeline to start
        
        # Auto-scroll logic if recording
        if self._is_recording:
            # Keep zoom at 1 or lock it
            total_pixels = w * self._zoom_level
            current_x = (self.duration / dur) * total_pixels
            if current_x > w * 0.9:  # Keep cursor near the 90% mark
                self._offset_x = current_x - (w * 0.9)
            else:
                self._offset_x = 0
        else:
            # Clamp offset when not recording
            total_pixels = w * self._zoom_level
            max_offset = max(0, total_pixels - w)
            self._offset_x = max(0, min(self._offset_x, max_offset))

        # 2. Draw Grid & Ruler
        painter.setPen(QPen(self._ruler_color, 1))
        painter.drawLine(0, 20, w, 20)  # Ruler bottom line
        
        # Determine tick interval based on zoom and duration
        pixels_per_sec = (w * self._zoom_level) / dur
        
        if pixels_per_sec > 100:
            tick_interval = 1.0
        elif pixels_per_sec > 20:
            tick_interval = 5.0
        elif pixels_per_sec > 5:
            tick_interval = 15.0
        else:
            tick_interval = 60.0
            
        start_sec = max(0, self._x_to_time(0, w))
        start_tick = int(start_sec / tick_interval) * tick_interval
        
        painter.setPen(QPen(self._grid_color, 1))
        # Draw ticks and grid lines
        curr_tick = start_tick
        while True:
            x = self._time_to_x(curr_tick, w)
            if x > w + 50:
                break
            
            if x >= 0:
                # Vertical grid line
                painter.drawLine(int(x), 20, int(x), h)
                # Ruler text
                painter.setPen(self._text_color)
                
                # Format time
                mins = int(curr_tick // 60)
                secs = int(curr_tick % 60)
                text = f"{mins}:{secs:02d}"
                painter.drawText(int(x) + 3, 15, text)
                painter.setPen(QPen(self._grid_color, 1))
                
            curr_tick += tick_interval

        # 3. Draw Waveform
        if len(self._audio_data) > 0:
            color = self._wave_color_recording if self._is_recording else self._wave_color
            painter.setPen(QPen(color, 1))
            
            # Subsample data for drawing performance
            # We want roughly 1 min/max pair per pixel
            total_pixels = w * self._zoom_level
            samples_per_pixel = max(1, int(len(self._audio_data) / total_pixels))
            
            if samples_per_pixel > 1:
                # Reshape and find min/max
                num_chunks = len(self._audio_data) // samples_per_pixel
                if num_chunks > 0:
                    truncated_data = self._audio_data[:num_chunks * samples_per_pixel]
                    reshaped = truncated_data.reshape((num_chunks, samples_per_pixel))
                    mins = np.min(reshaped, axis=1)
                    maxs = np.max(reshaped, axis=1)
                    
                    # Draw vertical lines for each pixel block
                    for i in range(num_chunks):
                        time_sec = (i * samples_per_pixel) / self._sample_rate
                        x = self._time_to_x(time_sec, w)
                        
                        if x < 0:
                            continue
                        if x > w:
                            break
                            
                        y1 = half_h - (maxs[i] * half_h)
                        y2 = half_h - (mins[i] * half_h)
                        
                        # Apply some scaling so small noises are visible
                        y1 = min(y1, half_h - 1)
                        y2 = max(y2, half_h + 1)
                        
                        painter.drawLine(int(x), int(y1 + 20), int(x), int(y2 + 20))
            else:
                # Draw direct samples (very zoomed in)
                path_pts = []
                for i in range(len(self._audio_data)):
                    time_sec = i / self._sample_rate
                    x = self._time_to_x(time_sec, w)
                    
                    if x < 0:
                        continue
                    if x > w:
                        break
                        
                    y = half_h - (self._audio_data[i] * half_h) + 20
                    if not path_pts:
                        path_pts.append(QPointF(x, y))
                    else:
                        painter.drawLine(path_pts[-1], QPointF(x, y))
                        path_pts.append(QPointF(x, y))

        # 4. Draw Center Line
        painter.setPen(QPen(self._ruler_color, 1))
        painter.drawLine(0, int(half_h + 20), w, int(half_h + 20))

        # 5. Draw Cursor
        if self._is_playing or self._is_recording or self._playback_pos_sec > 0:
            cursor_sec = self._playback_pos_sec if not self._is_recording else self.duration
            cursor_x = self._time_to_x(cursor_sec, w)
            
            if 0 <= cursor_x <= w:
                painter.setPen(QPen(self._cursor_color, 2))
                painter.drawLine(int(cursor_x), 0, int(cursor_x), h)
                
                # Little triangle at top
                triangle = [
                    QPointF(cursor_x - 4, 0),
                    QPointF(cursor_x + 4, 0),
                    QPointF(cursor_x, 8)
                ]
                painter.setBrush(QBrush(self._cursor_color))
                painter.drawPolygon(triangle)


class WaveformWidget(QWidget):
    """Wrapper that includes the waveform canvas and zoom controls."""

    seek_requested = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.canvas = WaveformCanvas(self)
        self.canvas.seek_requested.connect(self.seek_requested.emit)
        
        # Zoom slider layout
        self.zoom_layout = QHBoxLayout()
        self.zoom_layout.setContentsMargins(5, 5, 5, 5)
        
        self.zoom_slider = QSlider(Qt.Horizontal)
        self.zoom_slider.setMinimum(10)  # 1.0x
        self.zoom_slider.setMaximum(200) # 20.0x
        self.zoom_slider.setValue(10)
        self.zoom_slider.setToolTip("Zoom")
        self.zoom_slider.valueChanged.connect(self._on_zoom_changed)
        
        self.zoom_layout.addStretch()
        self.zoom_layout.addWidget(self.zoom_slider)
        
        self.layout.addWidget(self.canvas)
        self.layout.addLayout(self.zoom_layout)

    def _on_zoom_changed(self, val):
        self.canvas.set_zoom(val / 10.0)

    # Proxy methods to canvas
    def set_audio_data(self, data, sample_rate=44100):
        self.canvas.set_audio_data(data, sample_rate)

    def append_audio_chunk(self, chunk):
        self.canvas.append_audio_chunk(chunk)

    def clear(self):
        self.canvas.clear()
        self.zoom_slider.setValue(10)

    def set_recording(self, recording):
        self.canvas.set_recording(recording)

    def set_playing(self, playing):
        self.canvas.set_playing(playing)

    def set_playback_position(self, seconds):
        self.canvas.set_playback_position(seconds)
