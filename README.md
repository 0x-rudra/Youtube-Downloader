# YouTube Video Downloader

This project is a YouTube video downloader with a graphical user interface (GUI) and a command-line interface (CLI). It allows you to download videos and playlists from YouTube in various formats and qualities.

## Features

- **Download videos and playlists:** Paste a YouTube video or playlist URL to start downloading.
- **Choose video quality:** Select from a range of video qualities, including 360p, 480p, 720p, 1080p, and 2k. You can also choose the "best" available quality.
- **Download audio only:** Extract the audio from a video and save it in MP3, M4A, or WAV format.
- **Select video format:** Download videos in MP4, WebM, or MKV format.
- **Download subtitles:** If subtitles are available, you can download them along with the video.
- **Pause and resume downloads:** You can pause and resume downloads at any time.
- **Custom filenames:** You can specify a custom filename for your downloaded videos.
- **GUI and CLI:** The project offers both a user-friendly GUI and a convenient CLI for downloading videos.

## How to Run

### GUI

To run the GUI version of the application, execute the `Main.py` file:

```bash
python Main.py
```

Alternatively, you can use the `Run.bat` batch file on Windows:

```bash
Run.bat
```

### CLI

To use the CLI version, run the `Backup_CLI.py` file:

```bash
python Backup_CLI.py
```

The CLI will prompt you for the video/playlist URL, download directory, filename, and quality.

## Dependencies

This project relies on the following Python libraries:

- **yt-dlp:** A command-line program to download videos from YouTube and other video sites.
- **tkinter:** The standard Python interface to the Tcl/Tk GUI toolkit.

You can install the necessary dependencies using pip:

```bash
pip install yt-dlp
```

## Future Development

- **Download complete YouTube channels:** Future versions of this tool will support downloading all videos from a YouTube channel.
- **Standalone application:** There are plans to create a standalone application for this tool.

## Author

This project was created by Rudransha Gupta.

- **LinkedIn:** [www.linkedin.com/in/rudransha-gupta-6b8051296](https://www.linkedin.com/in/rudransha-gupta-6b8051296)
- **X (formerly Twitter):** [@0x_rudra3000](https://x.com/0x_rudra3000)
- **GitHub:** [0x-rudra](https://github.com/0x-rudra)
