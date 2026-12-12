# 🎬 YouTube Video Downloader

> A modern, feature-rich YouTube downloader with a cross-platform PySide6 GUI. Download videos, playlists, and extract audio with ease.

[![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![GitHub](https://img.shields.io/badge/github-0x--rudra-black.svg)](https://github.com/0x-rudra)

---

## ✨ Features

### 🎥 Core Download Features
- ✅ **Download Videos & Playlists** - Paste YouTube URLs for instant downloads
- ✅ **Multiple Quality Options** - Best available by default, or cap resolution from 144p to 8K
- ✅ **Audio Extraction** - Keep the original audio stream or export MP3, M4A, or WAV
- ✅ **Video Format Selection** - Auto preserves the source streams; MP4, WebM, and MKV are also available
- ✅ **Subtitle Support** - Automatic subtitle download when available
- ✅ **Custom Filenames** - Personalize downloaded file names
- ✅ **Pause & Resume** - Control downloads with pause/resume functionality
- ✅ **Download History** - Automatic tracking of all downloaded files

### 🎨 UI & UX Features
- ✅ **Modern GUI** - Built with PySide6 and Qt Quick (QML)
- ✅ **Dual Themes** - Toggle between a charcoal dark mode and a warm light mode
- ✅ **Video Information Display** - Real-time metadata (title, uploader, views, likes, date)
- ✅ **Download History Window** - Browse and track previous downloads
- ✅ **Path Memory** - Quick access to save locations with breadcrumb display
- ✅ **Responsive Design** - Smooth, scrollable interface

### ⚡ Additional Features
- 🔄 **Windows setup launcher** - Run.bat creates the environment and checks FFmpeg
- 📝 **Advanced Error Handling** - User-friendly error messages for 10+ error types
- 📊 **Progress Tracking** - Real-time download progress and speed display
- 🔗 **Clipboard Support** - Copy video URLs to clipboard with one click

---

## 🚀 Quick Start

### Which option should I use?

- **Most users:** download the packaged application for their operating system.
  It starts directly and includes the runtime and FFmpeg, so Python and package
  managers are not required.
- **Developers, contributors, and users who want the newest source:** clone the
  repository and run the OS-specific setup/launcher. This installs dependencies
  into a local virtual environment and runs the Python source.

The packaged application is the best distribution method; the source launcher
is the best development and fallback method. Keep both available.

### Option 1: One-Click Launch (Windows)
Simply double-click `Run.bat` - everything installs and runs automatically!

```bash
Run.bat
```

### Option 2: Manual Setup
```bash
# 1. Clone the repository
git clone https://github.com/0x-rudra/Youtube-Downloader.git
cd Youtube-Downloader

# 2. Create virtual environment
python -m venv .venv

# 3. Activate virtual environment (Windows)
.venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
python Main.py
```

---

### Linux setup

Install the system dependencies for your distribution:

- **Arch / CachyOS:** `sudo pacman -S --needed python ffmpeg`
- **Ubuntu / Debian:** `sudo apt install python3 python3-venv ffmpeg`

From the project folder:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python Main.py
```


### macOS setup

Install Python and FFmpeg with Homebrew, then run:

```bash
brew install python ffmpeg
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python Main.py
```

## 📦 Releasing an installable application

Yes, this can be released as a normal desktop application. Build one artifact
per operating system and CPU architecture: a Windows `.exe` does not run on
macOS or Linux, and a macOS app does not run on Windows.

For a release build, bundle the Python application, its dependencies, and both
`ffmpeg` and `ffprobe` for that target platform. A bundled copy means users do
not need Python, FFmpeg, Homebrew, `apt`, `winget`, Chocolatey, or `sudo`.
Keep the FFmpeg license and notices with the release; the licensing depends on
how the binary was built.

Recommended release artifacts:

| Platform | Artifact | Build environment |
|---|---|---|
| Windows x64 | `.exe` installer or portable `.zip` | Windows x64 |
| macOS Apple Silicon | `.app` / `.dmg` | macOS arm64 |
| macOS Intel | `.app` / `.dmg` | macOS x64 |
| Linux x64 | AppImage or `.tar.gz` bundle | Linux x64 |

Use PyInstaller or PySide6's `pyside6-deploy` to package each target. Include
`Main.qml` and the `icons/` directory (Lucide SVGs and their license) next to
the bundled application code. Build in
CI on the target OS, then test on a clean machine with no Python or FFmpeg
installed. Test video, audio, playlists, subtitles, pause/stop, and opening the
download folder before publishing.

## 📋 Requirements

- **Python:** 3.10 or higher
- **FFmpeg:** Required for merging/conversion; source checkouts can install it
  through Windows package managers, while release builds should bundle it
- **OS:** Windows, macOS, or Linux
- **Display:** 900x600 minimum resolution

### Dependencies
- `yt-dlp` - YouTube downloading library
- `PySide6` - Cross-platform Qt GUI framework
- `FFmpeg` - Audio/video conversion and processing

---

## 🎮 Usage Guide

### GUI Application
1. **Launch** - Run `Run.bat` on Windows, or execute `python Main.py` after the
   Linux/macOS setup above
2. **Enter URL** - Paste a YouTube video or playlist link
3. **Configure Settings** - Select quality, format, and options
4. **Download** - Click the download button and monitor progress
5. **Access History** - View all downloads in the History tab

### CLI Application
```bash
python Backup_CLI.py
```
Follow the prompts for URL, destination, filename, quality, and output format. Press Enter for **Best + Auto**.

---

## 🎨 Themes

### Dark Mode
- Charcoal background with a dark navigation rail
- Red primary action color
- Best for low-light use

### Light Mode
- White background with warm highlights with a white navigation rail
- High-contrast red primary action color
- Best for bright environments

**Switch themes anytime** using the theme control in the left navigation rail.

---

## 📁 Project Structure

```
Youtube-Downloader/
├── Main.py                    # Desktop entry point and startup checks
├── Main.qml                   # Qt Quick layout, controls, and themes
├── downloader_bridge.py       # Connects the QML UI to the shared backend
├── download_engine.py         # URL validation, download options, retries, and hooks
├── download_history.py        # History JSON storage
├── video_metadata.py          # Video and playlist details
├── Backup_CLI.py             # CLI application
├── download_quality.py       # Shared download quality options
├── Run.bat                   # One-click launcher (Windows)
├── README.md                 # This file
├── LICENSE                   # MIT License
└── .venv/                    # Virtual environment (auto-created)
```

---

## ⚙️ Download Settings Explained

| Setting | Options | Description |
|---------|---------|-------------|
| **Video Quality** | Best, 8K, 4K, 2K, 1080p, 720p, 480p, 360p, 240p, 144p | Best is uncapped; other choices are resolution limits, not guaranteed resolutions |
| **Video Format** | Auto, MP4, WebM, MKV | Auto keeps a combined stream as delivered or merges separate streams into MKV without re-encoding |
| **Audio Format** | Original, MP3, M4A, WAV | Original keeps the best available audio-only stream as-is |
| **Subtitles** | On/Off | Auto-downloads English if available |
| **Download Type** | Single/Playlist | Playlist downloads all videos |

**Recommended combinations**

- **Best + Auto:** downloads the best separate video and audio streams ranked by yt-dlp, or the best combined stream if separate streams are unavailable. This preserves YouTube's delivered quality, not the creator's original upload.
- **4K/1080p + Auto:** picks the best video at or below the cap, with the best separate audio when available. No upscaling. Each playlist item is selected independently.
- **Any video quality + MP4 or WebM:** request a specific output container. This may re-encode when the source streams cannot be merged directly into that container. Choose **MKV** if you want a fixed container without video re-encoding.
- **Audio + Original:** keeps the original codec and extension, such as Opus in WebM or AAC in M4A. If the source only offers combined streams, choose an audio export format to extract the audio. MP3, M4A, and WAV exports do not improve the source quality.


---

## 🐛 Troubleshooting

### Python Not Found
- **Issue:** "Python is not installed"
- **Solution:** Install Python 3.10+ from [python.org](https://www.python.org/downloads/) and add to PATH

### Permission Denied
- **Issue:** "No write permission for the selected path"
- **Solution:** Run as Administrator or select a writable directory

### Slow Downloads
- **Issue:** Download speed is slow
- **Solution:** Reduce quality, check internet connection, or try a different quality option

### Module Not Found
- **Issue:** "ModuleNotFoundError: No module named..."
- **Solution:** The Run.bat will auto-install. If using manual setup, run `pip install -r requirements.txt`

### FFmpeg Not Found
- **Issue:** "FFmpeg not found" or audio/video conversion fails
- **Solution:**
  - **Windows source checkout:** Run `winget install ffmpeg` or `choco install ffmpeg`; `Run.bat` tries these automatically
  - **Packaged release:** FFmpeg should be bundled; reinstalling Python or FFmpeg should not be necessary
  - **macOS:** Run `brew install ffmpeg`
  - **Linux:** Run `sudo apt install ffmpeg` (Ubuntu/Debian)
  - Or download from [ffmpeg.org](https://ffmpeg.org/download.html)
  - After installation, restart the application

---

## 📝 Tips & Tricks

- 💡 Use **Custom Filenames** to organize downloads by series or date
- 💡 **Pause downloads** to free up bandwidth temporarily
- 💡 Check **History** to quickly re-download or verify completed files
- 💡 **Audio-only mode** for podcasts and music from YouTube
- 💡 **Path Memory** shows your last used folder for quick access

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Rudransha Gupta**

- **GitHub:** [@0x-rudra](https://github.com/0x-rudra)
- **LinkedIn:** [Rudransha Gupta](https://www.linkedin.com/in/rudransha-gupta-6b8051296)
- **Twitter/X:** [@0x_rudra3000](https://x.com/0x_rudra3000)

---

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs by opening an issue
- Suggest features with detailed descriptions
- Submit pull requests with improvements

---

## ⚠️ Disclaimer

This tool is for downloading content you have permission to download. Always respect copyright laws and YouTube's terms of service. The creator is not responsible for misuse.

---

## 📞 Support

Having issues? Try:
1. Check the Troubleshooting section above
2. Verify Python 3.10+ is installed
3. Run `Run.bat` to set up a source checkout, or use the packaged release
4. Open an issue on [GitHub](https://github.com/0x-rudra/Youtube-Downloader/issues)

---

**Made with ❤️ by Rudransha Gupta**
