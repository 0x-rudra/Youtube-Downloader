"""Interactive terminal fallback for YT Downloader."""

import sys
from pathlib import Path
from threading import Event

from download_engine import (
    DownloadStopped,
    build_download_options,
    describe_download_error,
    download,
    is_youtube_url,
)
from download_quality import AUDIO_QUALITIES, VIDEO_QUALITIES
from yt_dlp.utils import DownloadError, ExtractorError


def choose(label, choices):
    """Prompt for a numbered choice, defaulting to the first option."""
    print(f"\n{label}:")
    for index, choice in enumerate(choices, start=1):
        print(f"  {index:2}. {choice}")

    while True:
        answer = input("Selection [1]: ").strip()
        if not answer:
            return choices[0]

        for index, choice in enumerate(choices, start=1):
            if answer == str(index) or answer.casefold() == choice.casefold():
                return choice
        print("Enter an option number or name from the list.")


def main():
    print("YT Downloader — Terminal")
    try:
        while True:
            url = input("YouTube video or playlist URL: ").strip()
            if is_youtube_url(url):
                break
            print("Enter a valid YouTube URL.")

        media = choose("Download type", ("Video", "Audio"))
        if media == "Audio":
            file_format = choose("Audio format", ("MP3", "Original", "M4A", "WAV")).lower()
            quality = choose("MP3 bitrate", AUDIO_QUALITIES) if file_format == "mp3" else "Best"
        else:
            quality = choose("Video quality", VIDEO_QUALITIES)
            file_format = choose("Video format", ("Auto", "MP4", "WebM", "MKV")).lower()

        playlist = choose("For playlist links", ("Full playlist", "Linked video only")) == "Full playlist"
        subtitles = choose("Download English subtitles", ("No", "Yes")) == "Yes"
        folder = Path(input("\nSave to [current folder]: ").strip() or ".").expanduser().absolute()
        filename = input("Filename [video title]: ").strip()
        options = build_download_options(str(folder), filename, playlist, media, file_format, quality, subtitles)

        print(f"\nSaving to {folder}\n")
        download(
            url,
            str(folder),
            options,
            stop=Event(),
            pause=Event(),
            report_progress=lambda status, fraction=None: None,  # yt-dlp renders terminal progress.
            report_file=lambda path: print(f"Saved: {path}"),
        )
    except (KeyboardInterrupt, EOFError, DownloadStopped):
        print("\nDownload cancelled.", file=sys.stderr)
        return 130
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except (DownloadError, ExtractorError) as error:
        print(describe_download_error(error), file=sys.stderr)
        return 1

    print("\nDownload complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
