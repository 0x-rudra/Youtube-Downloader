# 🎬 YouTube Video Downloader

> A modern, feature-rich YouTube downloader with an elegant GUI built with CustomTkinter. Download videos, playlists, and extract audio with ease.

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
- ✅ **Modern GUI** - Built with CustomTkinter for professional appearance
- ✅ **Dual Themes** - Toggle between "Aqua Black" (dark) and "Orange White" (light)
- ✅ **Theme Persistence** - Themes don't affect active downloads
- ✅ **Video Information Display** - Real-time metadata (title, uploader, views, likes, date)
- ✅ **Download History Window** - Browse and track previous downloads
- ✅ **Path Memory** - Quick access to save locations with breadcrumb display
- ✅ **Responsive Design** - Smooth, scrollable interface

### ⚡ Additional Features
- 🔄 **Auto-Dependency Installation** - Run.bat handles all setup automatically
- 📝 **Advanced Error Handling** - User-friendly error messages for 10+ error types
- 🛡️ **Download Safety** - Prevents theme switching during active downloads
- 📊 **Progress Tracking** - Real-time download progress and speed display
- 🔗 **Clipboard Support** - Copy video URLs to clipboard with one click

---

## 🚀 Quick Start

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

- **Arch / CachyOS:** `sudo pacman -S --needed python tk ffmpeg`
- **Ubuntu / Debian:** `sudo apt install python3 python3-venv python3-tk ffmpeg`

From the project folder:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python Main.py
```

If startup reports `libtk8.6.so` or `_tkinter` missing, install the matching Tk
support for the Python interpreter used to create the virtual environment.
Installing the pip dependencies alone does not install system Tk.

## 📋 Requirements

- **Python:** 3.10 or higher
- **FFmpeg:** Latest version (auto-installed by Run.bat)
- **OS:** Windows, macOS, or Linux
- **Display:** 900x600 minimum resolution

### Dependencies
- `yt-dlp` - YouTube downloading library
- `customtkinter` - Modern GUI framework
- `Pillow` - Image processing
- `FFmpeg` - Audio/video conversion and processing

---

## 🎮 Usage Guide

### GUI Application
1. **Launch** - Run `Run.bat` or execute `python Main.py`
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

### Aqua Black (Dark Mode)
- **Primary Color:** Bright Aqua (#00BCD4)
- **Background:** Dark Blue-Black (#0A0E27)
- **Best For:** Night mode, reduced eye strain

### Orange White (Light Mode)
- **Primary Color:** Vibrant Orange (#FF9100)
- **Background:** Clean White (#FFFFFF)
- **Best For:** Day use, maximum visibility

**Switch themes anytime** using the 🎨 button - active downloads won't be interrupted!

---

## 📁 Project Structure

```
Youtube-Downloader/
├── Main.py                    # Desktop entry point and startup checks
├── downloader_ui.py           # Widgets and background-to-UI coordination
├── downloader_theme.py        # Colors for both desktop themes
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
  - **Windows:** Run `winget install ffmpeg` or `choco install ffmpeg`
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
3. Run `Run.bat` to auto-install dependencies
4. Open an issue on [GitHub](https://github.com/0x-rudra/Youtube-Downloader/issues)

---

**Made with ❤️ by Rudransha Gupta**
