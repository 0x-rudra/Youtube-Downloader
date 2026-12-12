# 🎬 YouTube Video Downloader

**A simple, modern desktop app for downloading videos, playlists, and audio.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-2E8B57)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-0x--rudra-1C1C1C?logo=github)](https://github.com/0x-rudra/Youtube-Downloader)

A cross-platform downloader with a **Liquid Glass–inspired, ultra-minimal interface** built using **PySide6 and Qt Quick/QML**. Choose a video or playlist, preview its details, select your preferred format, and download without unnecessary steps.

## ✨ Features

### Downloads
- **Videos and playlists** — Download a single video or a full playlist.
- **Flexible quality** — Choose Best or limit resolution from 144p up to 8K, subject to availability.
- **Video formats** — Auto, MP4, WebM, and MKV.
- **Audio extraction** — Original audio, MP3, M4A, or WAV.
- **Subtitles** — Download English subtitles when available.
- **Custom filenames** — Name your downloaded files.
- **Download controls** — Track progress, pause, resume, or stop.
- **History** — Find and open previously downloaded files.

## Download & Install

### Option 1 — Download the app

Check [GitHub Releases](https://github.com/0x-rudra/Youtube-Downloader/releases) for an available build for your operating system. If no build is listed, use the source installation below.

### Option 2 — Install from source

**Requirements:** Python 3.10+ and Git. The platform installer sets up Python dependencies and helps install FFmpeg where supported.

First, clone the project:

```bash
git clone https://github.com/0x-rudra/Youtube-Downloader.git
cd Youtube-Downloader
```

**Windows** — run in Command Prompt from the project folder:

```bat
windows\install.bat
windows\run.bat
```

**Linux** — run in a terminal from the project folder:

```bash
chmod +x linux/install.sh linux/run.sh
./linux/install.sh
./linux/run.sh
```

**macOS** — run in Terminal from the project folder:

```bash
chmod +x mac/install.sh mac/run.sh
./mac/install.sh
./mac/run.sh
```

The installers create a local `.venv/` and install dependencies from `app/requirements.txt`. Run the installer again after dependency updates.

**Platform notes:**
- **Windows:** Install Python 3.10+ and ensure it is on PATH. The installer can use WinGet for FFmpeg.
- **Linux:** APT, pacman, and DNF are supported by the installer. Other distributions may need Python, venv, FFmpeg, and FFprobe installed manually.
- **macOS:** Homebrew may be required to install missing Python or FFmpeg tools.

## 🧭 How to Use

1. **Paste** a YouTube video or playlist URL.
2. **Preview** the title and available video information.
3. **Choose** Video or Audio, then select quality and format.
4. **Optional:** Expand advanced options for subtitles or a custom filename.
5. **Choose a destination** and select **Download**.
6. **Monitor progress** or use Pause, Resume, and Stop as needed.
7. **Open History** to find your completed downloads.

### Format notes

| Option | What it does |
| --- | --- |
| Best + Auto | Requests the best available streams; may merge video and audio. |
| 1080p / 4K + Auto | Caps video resolution; does not upscale. |
| MP4 / WebM | Requests a specific output container; conversion may be required. |
| MKV | Flexible container for combining compatible streams. |
| Audio + Original | Keeps the best available audio stream without converting when possible. |
| MP3 / M4A / WAV | Exports audio to the selected format. |

Actual formats and resolutions depend on the source video and available streams. FFmpeg is needed for many merge and conversion operations.

## 📁 Project Structure

```text
Youtube-Downloader/
├── app/             # Python application, QML UI, icons, dependencies
├── windows/         # Windows install and launch scripts
├── linux/           # Linux install and launch scripts
├── mac/             # macOS install and launch scripts
├── README.md
├── LICENSE
└── .venv/           # Created locally during installation
```

The interface uses **Qt Quick/QML** while Python handles metadata, downloads, and history. The command-line fallback, when included, can be started with `python app/Backup_CLI.py`.

**Connect with me:**

- [GitHub — @0x-rudra](https://github.com/0x-rudra)
- [LinkedIn — Rudransha Gupta](https://www.linkedin.com/in/rudransha-gupta-6b8051296)
- [X — @0x_rudra3000](https://x.com/0x_rudra3000)
- [Reddit — u/rudranha957](https://www.reddit.com/u/rudransha_957)

### 🔔 Updates and Releases

For the latest updates, new features, bug fixes, and releases, check the [GitHub repository](https://github.com/0x-rudra/Youtube-Downloader).

## 🤝 Contributing

Bug reports, feature suggestions, and pull requests are welcome. Please open an issue before proposing major changes.

## 📄 License

Licensed under the [MIT License](LICENSE).

## ⚠️ Disclaimer

Download only content you have permission to save. Respect copyright and YouTube's terms of service.

---

<p align="center"><strong>Designed & developed by Rudransha Gupta</strong><br><em>Made with passion for clean design and better software.</em></p>
