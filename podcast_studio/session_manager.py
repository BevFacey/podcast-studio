"""Session manager for handling session folders, state persistence, and auto-recovery."""

import json
import os
import time
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import QObject, Signal, QTimer


def get_recordings_dir():
    """Get the PodcastRecordings directory under Documents."""
    documents = Path.home() / "Documents"
    recordings_dir = documents / "PodcastRecordings"
    recordings_dir.mkdir(parents=True, exist_ok=True)
    return recordings_dir


class SessionManager(QObject):
    """Manages session folders and state persistence."""

    session_changed = Signal(str)  # Emitted with new session path

    def __init__(self, parent=None):
        super().__init__(parent)
        self._session_path = None
        self._session_data = {
            "project_name": "",
            "email": "",
            "takes": [],  # List of {"filename": str, "duration": float}
            "created_at": "",
            "clean_exit": False,
        }
        
        # Auto-save timer
        self._auto_save_timer = QTimer()
        self._auto_save_timer.setInterval(30000)  # 30 seconds
        self._auto_save_timer.timeout.connect(self.save_session)

    @property
    def session_path(self):
        return self._session_path

    @property
    def takes(self):
        return self._session_data.get("takes", [])

    @property
    def project_name(self):
        return self._session_data.get("project_name", "")

    @project_name.setter
    def project_name(self, value):
        self._session_data["project_name"] = value

    @property
    def email(self):
        return self._session_data.get("email", "")

    @email.setter
    def email(self, value):
        self._session_data["email"] = value

    def create_new_session(self):
        """Create a new session folder with timestamp name."""
        now = datetime.now()
        folder_name = now.strftime("%Y-%m-%d %H-%M-%S")
        session_path = get_recordings_dir() / folder_name
        session_path.mkdir(parents=True, exist_ok=True)
        
        self._session_path = str(session_path)
        self._session_data = {
            "project_name": "",
            "email": "",
            "takes": [],
            "created_at": now.isoformat(),
            "clean_exit": False,
        }
        self.save_session()
        self._auto_save_timer.start()
        self.session_changed.emit(self._session_path)
        return self._session_path

    def open_session(self, session_path):
        """Open an existing session from its folder path."""
        session_file = os.path.join(session_path, "session.json")
        if os.path.exists(session_file):
            with open(session_file, "r", encoding="utf-8") as f:
                self._session_data = json.load(f)
        else:
            # Create a new session.json for this folder
            self._session_data = {
                "project_name": "",
                "email": "",
                "takes": [],
                "created_at": datetime.now().isoformat(),
                "clean_exit": False,
            }
            # Scan for existing WAV files
            wav_files = sorted(
                [f for f in os.listdir(session_path) if f.endswith(".wav")],
                key=lambda x: x,
            )
            for wf in wav_files:
                self._session_data["takes"].append({
                    "filename": wf,
                    "duration": 0.0,
                })
        
        self._session_path = session_path
        self._session_data["clean_exit"] = False
        self.save_session()
        self._auto_save_timer.start()
        self.session_changed.emit(self._session_path)
        return self._session_path

    def list_sessions(self):
        """List available session folders, newest first."""
        recordings_dir = get_recordings_dir()
        sessions = []
        if recordings_dir.exists():
            for entry in sorted(recordings_dir.iterdir(), reverse=True):
                if entry.is_dir():
                    sessions.append({
                        "path": str(entry),
                        "name": entry.name,
                    })
        return sessions

    def check_recovery(self):
        """Check if there's a session that needs recovery. Returns path or None."""
        sessions = self.list_sessions()
        for session in sessions:
            session_file = os.path.join(session["path"], "session.json")
            if os.path.exists(session_file):
                try:
                    with open(session_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    if not data.get("clean_exit", True):
                        return session["path"]
                except (json.JSONDecodeError, KeyError):
                    continue
        return None

    def add_take(self, filename, duration=0.0):
        """Add a take to the session."""
        self._session_data["takes"].append({
            "filename": filename,
            "duration": duration,
        })
        self.save_session()

    def remove_take(self, index):
        """Remove a take by index."""
        if 0 <= index < len(self._session_data["takes"]):
            take = self._session_data["takes"].pop(index)
            # Delete the file
            if self._session_path:
                filepath = os.path.join(self._session_path, take["filename"])
                if os.path.exists(filepath):
                    os.remove(filepath)
            self.save_session()

    def update_take_duration(self, index, new_duration):
        """Update the duration of a specific take."""
        if 0 <= index < len(self._session_data["takes"]):
            self._session_data["takes"][index]["duration"] = new_duration
            self.save_session()

    def reorder_takes(self, new_order):
        """Reorder takes based on a list of indices."""
        old_takes = self._session_data["takes"]
        self._session_data["takes"] = [old_takes[i] for i in new_order if i < len(old_takes)]
        self.save_session()

    def set_takes_order(self, takes_list):
        """Set the takes list directly (after drag-reorder)."""
        self._session_data["takes"] = takes_list
        self.save_session()

    def get_take_path(self, index):
        """Get the full path to a take's WAV file."""
        if 0 <= index < len(self._session_data["takes"]):
            filename = self._session_data["takes"][index]["filename"]
            return os.path.join(self._session_path, filename)
        return None

    def get_next_take_number(self):
        """Get the next take number."""
        return len(self._session_data["takes"]) + 1

    def get_take_filename(self, take_number):
        """Generate filename for a take number."""
        return f"take-{take_number:02d}.wav"

    def save_session(self):
        """Save session state to session.json."""
        if not self._session_path:
            return
        session_file = os.path.join(self._session_path, "session.json")
        try:
            with open(session_file, "w", encoding="utf-8") as f:
                json.dump(self._session_data, f, indent=2)
        except OSError:
            pass  # Silently fail on save errors

    def mark_clean_exit(self):
        """Mark the session as cleanly exited."""
        self._session_data["clean_exit"] = True
        self.save_session()
        self._auto_save_timer.stop()

    def get_all_take_paths(self):
        """Get ordered list of all take file paths."""
        if not self._session_path:
            return []
        paths = []
        for take in self._session_data["takes"]:
            path = os.path.join(self._session_path, take["filename"])
            if os.path.exists(path):
                paths.append(path)
        return paths
