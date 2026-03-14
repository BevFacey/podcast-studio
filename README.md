# Podcast Studio — Record & Share

A PySide6 desktop application for recording podcast sessions, managing takes, and sharing finished recordings via Google Drive.

## System Requirements

- **Python** 3.10+
- **ffmpeg** — required for MP3 encoding
- **PortAudio** — required by `sounddevice` for audio I/O

### Linux (Debian/Ubuntu)

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv ffmpeg portaudio19-dev
```

### macOS

```bash
brew install python ffmpeg portaudio
```

### Windows

- Install Python from [python.org](https://python.org)
- Install ffmpeg: download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
- PortAudio is bundled with the `sounddevice` pip package on Windows

## Installation

```bash
# Create a virtual environment
python3 -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
```

## Google Drive Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use an existing one)
3. Enable the **Google Drive API**
4. Create **OAuth 2.0 Client ID** credentials (Desktop application type)
5. Download the credentials JSON and save it as `credentials.json` in this directory
6. On first use, click **Settings → Authenticate Google** to sign in

## Usage

```bash
python run.py
```

### Quick Start

1. Enter a **Project Name** (required)
2. Enter the **Email Address** to share the finished recording with
3. Click **Record** to start recording a take
4. Click **Stop** to finish the take — it appears in the takes list
5. Record more takes as needed
6. Reorder takes by dragging in the takes list
7. Click **Finish & Share** to mix all takes into an MP3 and upload to Google Drive

### Session Management

- **Clear All & Restart**: Creates a new session folder (old files are preserved)
- **Settings → Open Existing Session**: Re-open a previous session
- Sessions are stored in `~/Documents/PodcastRecordings/`
- Auto-recovery: if the app crashes, it will offer to restore on next launch

## Recording Limits

- Maximum recording time per take: **1.5 hours**
- Audio is recorded as **mono WAV** at 44100 Hz / 16-bit
- Automatic gain control normalizes input volume
