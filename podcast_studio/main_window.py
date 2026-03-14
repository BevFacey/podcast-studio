"""Main window layout and coordination for the Podcast Studio."""

import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QLineEdit, QSplitter, QMessageBox, QFileDialog
)
from PySide6.QtCore import Qt, QTimer

from .audio_engine import AudioEngine
from .session_manager import SessionManager
from .waveform_widget import WaveformWidget
from .vu_meter import VUMeter
from .takes_panel import TakesPanel
from .settings_dialog import SettingsDialog
from .mixer import Mixer
from .google_drive import GoogleDriveUploader

class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Facey Podcast Studio")
        self.setMinimumSize(1000, 600)

        # Core components
        self.audio_engine = AudioEngine(self)
        self.session_manager = SessionManager(self)
        self.drive_uploader = GoogleDriveUploader()
        
        # State
        self._current_take_path = None
        self._current_take_data = None
        
        # Setup UI
        self._setup_ui()
        self._connect_signals()
        
        # Start a new session on launch
        self._start_new_session()

    def _setup_ui(self):
        """Build the main window layout."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # --- Top Bar ---
        top_bar = QHBoxLayout()
        
        self.btn_clear_all = QPushButton("Clear All & Restart")
        self.btn_clear_all.setObjectName("clearButton")
        
        self.btn_settings = QPushButton("⚙ Settings")
        
        lbl_project = QLabel("Project Name:")
        self.txt_project = QLineEdit()
        self.txt_project.setPlaceholderText("e.g. Episode 42")
        
        lbl_email = QLabel("Share Email:")
        self.txt_email = QLineEdit()
        self.txt_email.setPlaceholderText("guest@example.com")
        
        self.btn_finish = QPushButton("Finish & Share")
        self.btn_finish.setObjectName("finishButton")
        
        top_bar.addWidget(self.btn_clear_all)
        top_bar.addWidget(self.btn_settings)
        top_bar.addStretch()
        top_bar.addWidget(lbl_project)
        top_bar.addWidget(self.txt_project)
        top_bar.addSpacing(10)
        top_bar.addWidget(lbl_email)
        top_bar.addWidget(self.txt_email)
        top_bar.addSpacing(10)
        top_bar.addWidget(self.btn_finish)
        
        # --- Center Area (Splitter for Waveform and Takes) ---
        center_splitter = QSplitter(Qt.Horizontal)
        
        # Left side: Waveform + VU Meter
        left_widget = QWidget()
        left_layout = QHBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        
        self.waveform = WaveformWidget()
        self.vu_meter = VUMeter()
        
        left_layout.addWidget(self.waveform, stretch=1)
        left_layout.addWidget(self.vu_meter)
        
        # Right side: Takes list
        self.takes_panel = TakesPanel()
        
        center_splitter.addWidget(left_widget)
        center_splitter.addWidget(self.takes_panel)
        center_splitter.setSizes([700, 300])  # Initial proportional sizes
        
        # --- Bottom Bar (Transport Controls) ---
        bottom_bar = QHBoxLayout()
        
        self.lbl_time = QLabel("00:00")
        self.lbl_time.setObjectName("timerLabel")
        
        # We'll use emoji/unicode for icons to avoid needing resource files immediately
        self.btn_record = QPushButton("⏺")
        self.btn_record.setObjectName("recordButton")
        self.btn_record.setToolTip("Record a new take")
        
        self.btn_stop = QPushButton("⏹")
        self.btn_stop.setObjectName("stopButton")
        self.btn_stop.setToolTip("Stop")
        self.btn_stop.setEnabled(False)
        
        self.btn_play = QPushButton("▶")
        self.btn_play.setObjectName("playButton")
        self.btn_play.setToolTip("Play selected take")
        self.btn_play.setEnabled(False)
        
        bottom_bar.addStretch()
        bottom_bar.addWidget(self.btn_record)
        bottom_bar.addWidget(self.btn_stop)
        bottom_bar.addWidget(self.btn_play)
        bottom_bar.addStretch()
        bottom_bar.addWidget(self.lbl_time)
        
        # Assemble
        main_layout.addLayout(top_bar)
        main_layout.addWidget(center_splitter, stretch=1)
        main_layout.addLayout(bottom_bar)

    def _connect_signals(self):
        """Connect UI signals to backend slots."""
        # Top bar
        self.btn_clear_all.clicked.connect(self._start_new_session)
        self.btn_settings.clicked.connect(self._open_settings)
        self.btn_finish.clicked.connect(self._on_finish_clicked)
        self.txt_project.textChanged.connect(lambda t: setattr(self.session_manager, 'project_name', t))
        self.txt_email.textChanged.connect(lambda t: setattr(self.session_manager, 'email', t))
        
        # Audio Engine
        self.audio_engine.audio_chunk_ready.connect(self.waveform.append_audio_chunk)
        self.audio_engine.level_updated.connect(self.vu_meter.set_levels)
        self.audio_engine.recording_stopped.connect(self._on_recording_stopped)
        self.audio_engine.playback_position_changed.connect(self._on_playback_position_changed)
        self.audio_engine.playback_finished.connect(self._on_playback_finished)
        self.audio_engine.recording_time_updated.connect(self._on_recording_time_updated)
        
        # Transport
        self.btn_record.clicked.connect(self._on_record_clicked)
        self.btn_stop.clicked.connect(self._on_stop_clicked)
        self.btn_play.clicked.connect(self._on_play_clicked)
        
        # Takes Panel
        self.takes_panel.take_selected.connect(self._on_take_selected)
        self.takes_panel.take_deleted.connect(self._on_take_deleted)
        self.takes_panel.trim_requested.connect(self._on_trim_requested)
        self.takes_panel.takes_reordered.connect(self._on_takes_reordered)
        
        # Waveform Scrubbing
        self.waveform.seek_requested.connect(self._on_waveform_seek)

    def _start_new_session(self):
        """Clear UI and start a fresh session."""
        if self.audio_engine.is_recording or self.audio_engine.is_playing:
            self._on_stop_clicked()
            
        self.session_manager.create_new_session()
        self.txt_project.clear()
        self.txt_email.clear()
        self.takes_panel.update_takes([])
        self.waveform.clear()
        self.vu_meter.reset()
        self.lbl_time.setText("00:00")
        
        self.btn_play.setEnabled(False)
        self.btn_record.setEnabled(True)
        self.btn_stop.setEnabled(False)
        
        self._current_take_path = None
        self._current_take_data = None

    def _format_time(self, seconds):
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"

    def _on_record_clicked(self):
        """Start recording."""
        if self.audio_engine.is_recording:
            return
            
        self.waveform.clear()
        self.waveform.set_recording(True)
        self.vu_meter.reset()
        self.takes_panel.clear_selection()
        
        self.btn_record.setEnabled(False)
        self.btn_play.setEnabled(False)
        self.btn_stop.setEnabled(True)
        
        try:
            self.audio_engine.start_recording()
        except Exception as e:
            QMessageBox.critical(self, "Recording Error", str(e))
            self._on_stop_clicked()

    def _on_stop_clicked(self):
        """Stop recording or playback."""
        if self.audio_engine.is_recording:
            # Generate next filename based on takes count
            take_num = self.session_manager.get_next_take_number()
            filename = self.session_manager.get_take_filename(take_num)
            save_path = os.path.join(self.session_manager.session_path, filename)
            
            # Stop will trigger _on_recording_stopped
            self.audio_engine.stop_recording(save_path)
            
        elif self.audio_engine.is_playing:
            self.audio_engine.stop_playback()
            self.waveform.set_playing(False)
            self.waveform.set_playback_position(0)
            self.vu_meter.reset()

        self.btn_record.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_play.setEnabled(self._current_take_data is not None)

    def _on_play_clicked(self):
        """Play current selected take."""
        if self._current_take_data is None:
            return
            
        self.btn_record.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_play.setEnabled(False)
        
        self.waveform.set_playing(True)
        self.audio_engine.start_playback(self._current_take_data)

    def _on_recording_stopped(self, save_path):
        """Called by audio engine when recording finishes and saves."""
        # Calculate duration
        try:
            _, data = self.audio_engine.load_wav(save_path)
            duration = self.audio_engine.get_duration(data)
            
            filename = os.path.basename(save_path)
            self.session_manager.add_take(filename, duration)
            self.takes_panel.update_takes(self.session_manager.takes)
            
            # Select the newly recorded take to load it
            last_index = len(self.session_manager.takes) - 1
            self.takes_panel.select_take(last_index)
            
        except Exception as e:
            QMessageBox.critical(self, "Save Error", f"Failed to save take: {e}")
            
        self.waveform.set_recording(False)
        self.btn_record.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.lbl_time.setText("00:00")

    def _on_recording_time_updated(self, elapsed_sec):
        self.lbl_time.setText(self._format_time(elapsed_sec))

    def _on_playback_position_changed(self, pos_sec):
        self.waveform.set_playback_position(pos_sec)
        self.lbl_time.setText(self._format_time(pos_sec))

    def _on_playback_finished(self):
        self.waveform.set_playing(False)
        self.vu_meter.reset()
        self.btn_record.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_play.setEnabled(True)

    def _on_waveform_seek(self, seconds):
        if self._current_take_data is not None and not self.audio_engine.is_recording:
            # If playing, stop and restart from new position
            was_playing = self.audio_engine.is_playing
            if was_playing:
                self.audio_engine.stop_playback()
                
            self.waveform.set_playback_position(seconds)
            self.lbl_time.setText(self._format_time(seconds))
            
            if was_playing:
                self.audio_engine.start_playback(self._current_take_data, start_pos=seconds)

    def _on_take_selected(self, index):
        """Load take into waveform viewer."""
        if self.audio_engine.is_recording:
            return
            
        if self.audio_engine.is_playing:
            self._on_stop_clicked()
            
        take_path = self.session_manager.get_take_path(index)
        if take_path and os.path.exists(take_path):
            try:
                sr, data = self.audio_engine.load_wav(take_path)
                self._current_take_path = take_path
                self._current_take_data = data
                self.waveform.set_audio_data(data, sr)
                self.btn_play.setEnabled(True)
                self.lbl_time.setText("00:00")
            except Exception as e:
                QMessageBox.warning(self, "Load Error", f"Cannot load audio file: {e}")
                self._current_take_data = None
                self.btn_play.setEnabled(False)

    def _on_take_deleted(self, index):
        """Delete from session and list."""
        if self.audio_engine.is_playing:
            self._on_stop_clicked()
            
        self.session_manager.remove_take(index)
        self.takes_panel.update_takes(self.session_manager.takes)
        self.waveform.clear()
        self._current_take_data = None
        self.btn_play.setEnabled(False)

    def _on_takes_reordered(self, new_order):
        self.session_manager.reorder_takes(new_order)
        self.takes_panel.update_takes(self.session_manager.takes)

    def _on_trim_requested(self, index):
        """Trim silence from the beginning of a take."""
        if self.audio_engine.is_recording or self.audio_engine.is_playing:
            QMessageBox.warning(self, "Warning", "Cannot trim while recording or playing.")
            return

        take_path = self.session_manager.get_take_path(index)
        if not take_path or not os.path.exists(take_path):
            QMessageBox.warning(self, "Error", "Audio file not found.")
            return

        try:
            # Load original audio
            sr, data = self.audio_engine.load_wav(take_path)
            
            # Trim
            trimmed_data = self.audio_engine.trim_silence(data)
            
            if len(trimmed_data) == len(data):
                # No trimming needed (or entirely silence)
                QMessageBox.information(self, "Trim", "No leading silence found to trim.")
                return
                
            # Overwrite file
            self.audio_engine._save_wav(trimmed_data, take_path)
            
            # Update duration
            new_duration = self.audio_engine.get_duration(trimmed_data)
            self.session_manager.update_take_duration(index, new_duration)
            
            # Update UI
            self.takes_panel.update_takes(self.session_manager.takes)
            
            # If this is the currently loaded take, reload it to show the trimmed waveform
            if self._current_take_path == take_path:
                self._current_take_data = trimmed_data
                self.waveform.set_audio_data(trimmed_data, sr)
                self.waveform.set_playback_position(0)
                
            QMessageBox.information(self, "Trim", "Silence Trimmed.")
                
        except Exception as e:
            QMessageBox.critical(self, "Trim Error", f"Failed to trim audio: {e}")

    def _open_settings(self):
        dialog = SettingsDialog(self.audio_engine, self.session_manager, self.drive_uploader, self)
        if dialog.exec():
            # Dialog accepted (e.g., opened a different session)
            self.txt_project.setText(self.session_manager.project_name)
            self.txt_email.setText(self.session_manager.email)
            self.takes_panel.update_takes(self.session_manager.takes)
            self.waveform.clear()

    def _on_finish_clicked(self):
        project_name = self.txt_project.text().strip()
        email = self.txt_email.text().strip()
        
        if not project_name:
            QMessageBox.warning(self, "Project Name Required", "Please enter a project name before finishing.")
            return
            
        takes_paths = self.session_manager.get_all_take_paths()
        if not takes_paths:
            QMessageBox.warning(self, "No Takes", "There are no takes to mix.")
            return
            
        # 1. Mix takes
        QMessageBox.information(self, "Mixing", "Mixing audio takes... This may take a moment.")
        
        mp3_filename = f"{project_name}.mp3"
        output_path = os.path.join(self.session_manager.session_path, mp3_filename)
        
        try:
            success = Mixer.mix_and_export(takes_paths, output_path)
            if not success:
                raise RuntimeError("Mixer returned failure.")
        except Exception as e:
            QMessageBox.critical(self, "Mixing Error", f"Failed to mix audio: {str(e)}")
            return
            
        # 2. Upload and share
        if not self.drive_uploader.is_authenticated():
            msgBox = QMessageBox()
            msgBox.setWindowTitle("Google Drive")
            msgBox.setText("You are not authenticated with Google Drive. Do you want to authenticate now, or just save the MP3 locally?")
            msgBox.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
            msgBox.button(QMessageBox.Yes).setText("Authenticate & Upload")
            msgBox.button(QMessageBox.No).setText("Save Locally Only")
            
            if msgBox.exec() == QMessageBox.No:
                QMessageBox.information(self, "Success", f"MP3 saved to:\n{output_path}")
                return
                
            try:
                self.drive_uploader.authenticate()
            except Exception as e:
                QMessageBox.critical(self, "Authentication Error", f"Failed to authenticate: {e}")
                return
                
        QMessageBox.information(self, "Uploading", "Uploading to Google Drive... Please wait.")
        
        try:
            success, link, error = self.drive_uploader.upload_and_share(output_path, email)
            if success:
                QMessageBox.information(self, "Success", f"File uploaded and shared successfully!\n\nLink: {link}")
            else:
                QMessageBox.warning(self, "Upload Partial Success", f"File uploaded, but sharing failed: {error}\n\nLink: {link}")
        except Exception as e:
            QMessageBox.critical(self, "Upload Error", f"Failed to upload to Google Drive: {e}")
        
    def closeEvent(self, event):
        """Clean up on exit."""
        self.audio_engine.cleanup()
        self.session_manager.mark_clean_exit()
        super().closeEvent(event)
