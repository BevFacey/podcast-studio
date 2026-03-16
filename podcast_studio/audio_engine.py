"""Audio engine for recording and playback with AGC and mono conversion."""

import time
import threading
import numpy as np
import sounddevice as sd
from scipy.io import wavfile
from PySide6.QtCore import QObject, Signal, QTimer


#SAMPLE_RATE = 44100
SAMPLE_RATE = 24000
CHANNELS = 1  # Always record/play mono
BLOCK_SIZE = 1024
MAX_RECORDING_SECONDS = 5400  # 1.5 hours
DTYPE = "float32"

# AGC parameters
AGC_TARGET_RMS = 0.18
AGC_MIN_GAIN = 0.5
AGC_MAX_GAIN = 20.0
AGC_SMOOTHING = 0.05  # Lower = smoother gain transitions


class AudioEngine(QObject):
    """Handles audio recording and playback with AGC."""

    # Signals
    audio_chunk_ready = Signal(np.ndarray)  # Emitted with each recorded chunk (mono float32)
    recording_stopped = Signal(str)         # Emitted with the file path of the saved take
    playback_position_changed = Signal(float)  # Emitted with current position in seconds
    playback_finished = Signal()
    recording_time_updated = Signal(float)  # Emitted with elapsed recording seconds
    level_updated = Signal(float, float)    # Emitted with (rms, peak) levels

    def __init__(self, parent=None):
        super().__init__(parent)
        self._input_device = None
        self._output_device = None
        self._is_recording = False
        self._is_playing = False
        self._recorded_data = []
        self._agc_gain = 1.0
        self._recording_start_time = 0
        self._record_stream = None
        self._play_stream = None
        self._playback_data = None
        self._playback_pos = 0
        self._playback_lock = threading.Lock()
        self._stop_playback_flag = False
        
        # Timer for recording duration updates
        self._rec_timer = QTimer()
        self._rec_timer.setInterval(200)
        self._rec_timer.timeout.connect(self._update_recording_time)

    @property
    def is_recording(self):
        return self._is_recording

    @property
    def is_playing(self):
        return self._is_playing

    def set_input_device(self, device_index):
        """Set the audio input device."""
        self._input_device = device_index

    def set_output_device(self, device_index):
        """Set the audio output device."""
        self._output_device = device_index

    @staticmethod
    def get_input_devices():
        """Return list of (index, name) for input devices."""
        devices = sd.query_devices()
        result = []
        for i, d in enumerate(devices):
            if d["max_input_channels"] > 0:
                result.append((i, d["name"]))
        return result

    @staticmethod
    def get_output_devices():
        """Return list of (index, name) for output devices."""
        devices = sd.query_devices()
        result = []
        for i, d in enumerate(devices):
            if d["max_output_channels"] > 0:
                result.append((i, d["name"]))
        return result

    def _apply_agc(self, data):
        """Apply automatic gain control to audio data."""
        rms = np.sqrt(np.mean(data ** 2))
        if rms > 1e-6:
            desired_gain = AGC_TARGET_RMS / rms
            desired_gain = np.clip(desired_gain, AGC_MIN_GAIN, AGC_MAX_GAIN)
            # Smooth gain transition
            self._agc_gain += AGC_SMOOTHING * (desired_gain - self._agc_gain)
        
        result = data * self._agc_gain
        # Soft clipping to prevent harsh distortion
        result = np.tanh(result)
        return result

    def _to_mono(self, data):
        """Convert multi-channel audio to mono."""
        if data.ndim > 1 and data.shape[1] > 1:
            return np.mean(data, axis=1)
        elif data.ndim > 1:
            return data[:, 0]
        return data

    def _record_callback(self, indata, frames, time_info, status):
        """Callback for audio input stream."""
        if status:
            pass  # Ignore xruns for now
        
        # Convert to mono
        mono = self._to_mono(indata.copy()).astype(np.float32)
        
        # Apply AGC
        mono = self._apply_agc(mono)
        
        # Store data
        self._recorded_data.append(mono.copy())
        
        # Compute levels for VU meter
        rms = float(np.sqrt(np.mean(mono ** 2)))
        peak = float(np.max(np.abs(mono)))
        
        # Emit signals  
        self.audio_chunk_ready.emit(mono.copy())
        self.level_updated.emit(rms, peak)

    def _update_recording_time(self):
        """Update recording time and check limit."""
        if self._is_recording:
            elapsed = time.time() - self._recording_start_time
            self.recording_time_updated.emit(elapsed)
            if elapsed >= MAX_RECORDING_SECONDS:
                self.stop_recording()

    def start_recording(self):
        """Start recording audio."""
        if self._is_recording:
            return
        
        # Stop playback if active
        if self._is_playing:
            self.stop_playback()
        
        self._is_recording = True
        self._recorded_data = []
        self._agc_gain = 1.0
        self._recording_start_time = time.time()

        # Determine number of input channels to capture
        input_channels = None  # let sounddevice pick default
        if self._input_device is not None:
            try:
                dev_info = sd.query_devices(self._input_device)
                input_channels = min(dev_info["max_input_channels"], 8)
            except Exception:
                input_channels = None

        try:
            self._record_stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                blocksize=BLOCK_SIZE,
                device=self._input_device,
                channels=input_channels or 1,
                dtype=DTYPE,
                callback=self._record_callback,
            )
            self._record_stream.start()
            self._rec_timer.start()
        except Exception as e:
            self._is_recording = False
            raise RuntimeError(f"Failed to start recording: {e}")

    def stop_recording(self, save_path=None):
        """Stop recording and save to WAV file. Returns the file path."""
        if not self._is_recording:
            return None
        
        self._is_recording = False
        self._rec_timer.stop()
        
        if self._record_stream:
            self._record_stream.stop()
            self._record_stream.close()
            self._record_stream = None
        
        if not self._recorded_data:
            return None
        
        # Concatenate all recorded chunks
        audio_data = np.concatenate(self._recorded_data)
        self._recorded_data = []
        
        if save_path:
            self._save_wav(audio_data, save_path)
            self.recording_stopped.emit(save_path)
            return save_path
        
        return audio_data

    def _save_wav(self, audio_data, path):
        """Save audio data as 16-bit WAV."""
        # Convert float32 [-1, 1] to int16
        int_data = np.clip(audio_data * 32767, -32768, 32767).astype(np.int16)
        wavfile.write(path, SAMPLE_RATE, int_data)

    def load_wav(self, path):
        """Load a WAV file and return (sample_rate, data) as float32 mono."""
        sr, data = wavfile.read(path)
        # Convert to float32
        if data.dtype == np.int16:
            data = data.astype(np.float32) / 32768.0
        elif data.dtype == np.int32:
            data = data.astype(np.float32) / 2147483648.0
        elif data.dtype == np.uint8:
            data = (data.astype(np.float32) - 128.0) / 128.0
        
        # Convert to mono
        data = self._to_mono(data)
        return sr, data

    def trim_silence(self, audio_data, threshold=0.005, buffer_sec=0.1):
        """Trim silence from the beginning of the audio data."""
        # Find indices where amplitude > threshold
        non_silent_indices = np.where(np.abs(audio_data) > threshold)[0]
        
        if len(non_silent_indices) == 0:
            # All silence, return unchanged
            return audio_data
            
        first_sound_idx = non_silent_indices[0]
        
        # Calculate buffer in samples
        buffer_samples = int(buffer_sec * SAMPLE_RATE)
        
        # Determine start index, ensuring we don't go below 0
        start_idx = max(0, first_sound_idx - buffer_samples)
        
        return audio_data[start_idx:]

    def start_playback(self, audio_data, start_pos=0.0):
        """Start playing audio data from a given position in seconds."""
        if self._is_recording:
            return
        
        if self._is_playing:
            self.stop_playback()
        
        self._playback_data = audio_data
        self._playback_pos = int(start_pos * SAMPLE_RATE)
        self._stop_playback_flag = False
        self._is_playing = True

        try:
            self._play_stream = sd.OutputStream(
                samplerate=SAMPLE_RATE,
                blocksize=BLOCK_SIZE,
                device=self._output_device,
                channels=1,
                dtype=DTYPE,
                callback=self._playback_callback,
                finished_callback=self._on_playback_finished,
            )
            self._play_stream.start()
        except Exception as e:
            self._is_playing = False
            raise RuntimeError(f"Failed to start playback: {e}")

    def _playback_callback(self, outdata, frames, time_info, status):
        """Callback for audio output stream."""
        with self._playback_lock:
            if self._stop_playback_flag or self._playback_data is None:
                outdata.fill(0)
                raise sd.CallbackAbort()
            
            remaining = len(self._playback_data) - self._playback_pos
            if remaining <= 0:
                outdata.fill(0)
                raise sd.CallbackStop()
            
            chunk_size = min(frames, remaining)
            chunk = self._playback_data[self._playback_pos:self._playback_pos + chunk_size]
            outdata[:chunk_size, 0] = chunk
            if chunk_size < frames:
                outdata[chunk_size:] = 0
            
            self._playback_pos += chunk_size
            
            # Emit position
            pos_seconds = self._playback_pos / SAMPLE_RATE
            self.playback_position_changed.emit(pos_seconds)
            
            # Emit levels for VU meter during playback
            rms = float(np.sqrt(np.mean(chunk ** 2)))
            peak = float(np.max(np.abs(chunk)))
            self.level_updated.emit(rms, peak)

    def _on_playback_finished(self):
        """Called when playback stream finishes."""
        self._is_playing = False
        self._playback_data = None
        self.playback_finished.emit()

    def stop_playback(self):
        """Stop audio playback."""
        if not self._is_playing:
            return
        
        with self._playback_lock:
            self._stop_playback_flag = True
        
        if self._play_stream:
            try:
                self._play_stream.stop()
                self._play_stream.close()
            except Exception:
                pass
            self._play_stream = None
        
        self._is_playing = False
        self._playback_data = None

    def get_duration(self, audio_data):
        """Get duration in seconds of audio data."""
        return len(audio_data) / SAMPLE_RATE

    def cleanup(self):
        """Clean up all resources."""
        self.stop_playback()
        if self._is_recording:
            self._is_recording = False
            self._rec_timer.stop()
            if self._record_stream:
                self._record_stream.stop()
                self._record_stream.close()
                self._record_stream = None
