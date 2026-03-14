"""Settings dialog for configuring audio devices and Google Drive authentication."""

import os
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QComboBox, QPushButton, QGroupBox, QMessageBox
)

from .audio_engine import AudioEngine

class SettingsDialog(QDialog):
    """Dialog for configuring app settings."""

    def __init__(self, audio_engine, session_manager, drive_uploader, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumWidth(400)
        
        self.audio_engine = audio_engine
        self.session_manager = session_manager
        self.drive_uploader = drive_uploader
        
        self._setup_ui()
        self._populate_devices()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Audio Settings Group
        audio_group = QGroupBox("Audio Devices")
        audio_layout = QVBoxLayout(audio_group)
        
        # Input device
        lbl_input = QLabel("Input Device (Microphone):")
        self.cb_input = QComboBox()
        self.cb_input.currentIndexChanged.connect(self._on_input_changed)
        
        # Output device
        lbl_output = QLabel("Output Device (Speakers/Headphones):")
        self.cb_output = QComboBox()
        self.cb_output.currentIndexChanged.connect(self._on_output_changed)
        
        audio_layout.addWidget(lbl_input)
        audio_layout.addWidget(self.cb_input)
        audio_layout.addSpacing(10)
        audio_layout.addWidget(lbl_output)
        audio_layout.addWidget(self.cb_output)
        
        # Session Settings Group
        session_group = QGroupBox("Sessions")
        session_layout = QVBoxLayout(session_group)
        
        lbl_open = QLabel("Open Existing Session:")
        self.cb_sessions = QComboBox()
        self._populate_sessions()
        
        btn_open = QPushButton("Open Selected Session")
        btn_open.clicked.connect(self._on_open_session)
        
        session_layout.addWidget(lbl_open)
        session_layout.addWidget(self.cb_sessions)
        session_layout.addWidget(btn_open)
        
        # Google Drive Group
        drive_group = QGroupBox("Google Drive Integration")
        drive_layout = QVBoxLayout(drive_group)
        
        status_text = self.drive_uploader.get_email()
        self.lbl_auth_status = QLabel(f"Status: {status_text}")
        self.btn_auth = QPushButton("Authenticate with Google")
        self.btn_auth.clicked.connect(self._on_auth_clicked)
        
        drive_layout.addWidget(self.lbl_auth_status)
        drive_layout.addWidget(self.btn_auth)
        
        # Close button
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        
        layout.addWidget(audio_group)
        layout.addWidget(session_group)
        layout.addWidget(drive_group)
        layout.addStretch()
        layout.addWidget(btn_close)

    def _populate_devices(self):
        """Populate combo boxes with available audio devices."""
        # Save current selections if any
        current_in = self.audio_engine._input_device
        current_out = self.audio_engine._output_device
        
        # Inputs
        self.cb_input.clear()
        self.cb_input.addItem("Default System Input", -1)
        inputs = AudioEngine.get_input_devices()
        for idx, name in inputs:
            self.cb_input.addItem(name, idx)
            if idx == current_in:
                self.cb_input.setCurrentIndex(self.cb_input.count() - 1)
                
        # Outputs
        self.cb_output.clear()
        self.cb_output.addItem("Default System Output", -1)
        outputs = AudioEngine.get_output_devices()
        for idx, name in outputs:
            self.cb_output.addItem(name, idx)
            if idx == current_out:
                self.cb_output.setCurrentIndex(self.cb_output.count() - 1)

    def _populate_sessions(self):
        """Populate the sessions dropdown."""
        self.cb_sessions.clear()
        sessions = self.session_manager.list_sessions()
        for sess in sessions:
            self.cb_sessions.addItem(sess["name"], sess["path"])

    def _on_input_changed(self, index):
        if index >= 0:
            device_idx = self.cb_input.itemData(index)
            if device_idx == -1:
                device_idx = None
            self.audio_engine.set_input_device(device_idx)

    def _on_output_changed(self, index):
        if index >= 0:
            device_idx = self.cb_output.itemData(index)
            if device_idx == -1:
                device_idx = None
            self.audio_engine.set_output_device(device_idx)

    def _on_open_session(self):
        """Open the selected session."""
        index = self.cb_sessions.currentIndex()
        if index >= 0:
            path = self.cb_sessions.itemData(index)
            self.session_manager.open_session(path)
            self.accept()

    def _on_auth_clicked(self):
        """Trigger Google Drive authentication."""
        try:
            self.drive_uploader.authenticate()
            status_text = self.drive_uploader.get_email()
            self.lbl_auth_status.setText(f"Status: {status_text}")
            QMessageBox.information(self, "Authentication", "Successfully authenticated with Google Drive.")
        except Exception as e:
            QMessageBox.critical(self, "Authentication Error", f"Failed to authenticate: {e}")
