# 🎬 YouTube Video Downloader

> A modern, feature-rich YouTube downloader with an elegant GUI built with CustomTkinter. Download videos, playlists, and extract audio with ease.

[![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![GitHub](https://img.shields.io/badge/github-0x--rudra-black.svg)](https://github.com/0x-rudra)

---

## ✨ Features

### 🎥 Core Download Features
- ✅ **Download Videos & Playlists** - Paste YouTube URLs for instant downloads
- ✅ **Multiple Quality Options** - Choose from 360p, 480p, 720p, 1080p, 2K, or best quality
- ✅ **Audio Extraction** - Download audio-only files in MP3, M4A, or WAV format
- ✅ **Video Format Selection** - Support for MP4, WebM, and MKV formats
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
Follow the interactive prompts for URL, directory, filename, and quality selection.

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
├── Main.py                    # GUI application (CustomTkinter)
├── Backup_CLI.py             # CLI application
├── Run.bat                   # One-click launcher (Windows)
├── README.md                 # This file
├── LICENSE                   # MIT License
└── .venv/                    # Virtual environment (auto-created)
```

---

## ⚙️ Download Settings Explained

| Setting | Options | Description |
|---------|---------|-------------|
| **Video Quality** | 360p, 480p, 720p, 1080p, 2K, Best | Higher = larger file size |
| **Video Format** | MP4, WebM, MKV | MP4 most compatible |
| **Audio Format** | MP3, M4A, WAV | MP3 most portable |
| **Subtitles** | On/Off | Auto-downloads English if available |
| **Download Type** | Single/Playlist | Playlist downloads all videos |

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
