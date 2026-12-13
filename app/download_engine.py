"""Download options, retries, and progress hooks without GUI dependencies."""

import os
import re
import time
from tempfile import TemporaryFile
from urllib.parse import urlsplit

from yt_dlp import YoutubeDL
from yt_dlp.postprocessor.common import PostProcessor
from yt_dlp.utils import DownloadError, ExtractorError, format_bytes

from download_quality import audio_quality_options, video_quality_options


def is_youtube_url(url):
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        return (
            parsed.scheme in ("http", "https")
            and parsed.username is None
            and not any(char.isspace() for char in url)
            and (host == "youtu.be" or host == "youtube.com" or host.endswith(".youtube.com"))
        )
    except ValueError:
        return False


def build_download_options(path, name, playlist, media, file_format, quality, subtitles):
    if name and (name in (".", "..") or re.search(r'[<>:"/\\|?*\x00-\x1f]', name)):
        raise ValueError("Enter a filename without path separators or invalid characters.")
    stem = name.replace("%", "%%") if name else "%(title)s"
    options = {
        "paths": {"home": path},
        "outtmpl": stem + "%(playlist_index& - {}|)s.%(ext)s",
        "noplaylist": not playlist,
        "socket_timeout": 30,
    }
    if subtitles:
        options.update(writesubtitles=True, writeautomaticsub=True,
                       subtitleslangs=["en", "en-US"], subtitlesformat="srt/best")
    if media == "Audio":
        options.update(audio_quality_options(file_format, quality))
    else:
        options.update(video_quality_options(quality, file_format))
    return options


class DownloadStopped(Exception):
    pass


class RecordFinalFile(PostProcessor):
    def __init__(self, downloader, record):
        super().__init__(downloader)
        self.record = record

    def run(self, info):
        path = info.get("filepath")
        if path and os.path.isfile(path):
            self.record(os.path.abspath(path))
        return [], info


def _check_download_control(stop, pause):
    while pause.is_set():
        if stop.wait(0.1):
            raise DownloadStopped()
    if stop.is_set():
        raise DownloadStopped()

def download(url, path, options, *, stop, pause, report_progress, report_file, max_retries=3):
    seen_paths = set()
    last_progress = float("-inf")

    def record(path):
        if path not in seen_paths:
            seen_paths.add(path)
            report_file(path)

    def progress_hook(data):
        nonlocal last_progress
        _check_download_control(stop, pause)
        if data["status"] == "downloading":
            now = time.monotonic()
            if now - last_progress >= 0.2:
                last_progress = now
                total = data.get("total_bytes") or data.get("total_bytes_estimate")
                downloaded = data.get("downloaded_bytes")
                fraction = min(1, max(0, downloaded / total)) if total and downloaded is not None else None
                status = "⬇️ Downloading…" if fraction is None else f"⬇️ Downloading… {fraction:.0%}"
                speed = data.get("speed")
                if speed is not None:
                    status += f" · {format_bytes(speed)}/s"
                report_progress(status, fraction)

    def postprocessor_hook(data):
        if data["status"] == "started":
            report_progress("🔄 Processing file…")

    def match_filter(info, *, incomplete=False):
        _check_download_control(stop, pause)

    options = {**options, "progress_hooks": [progress_hook],
               "postprocessor_hooks": [postprocessor_hook], "match_filter": match_filter}
    _check_download_control(stop, pause)
    try:
        os.makedirs(path, exist_ok=True)
        with TemporaryFile(dir=path):
            pass
    except OSError as error:
        raise ValueError(f"Cannot write to the selected folder: {error}") from error

    for attempt in range(max_retries + 1):
        _check_download_control(stop, pause)
        try:
            with YoutubeDL(options) as ydl:
                ydl.add_post_processor(RecordFinalFile(ydl, record), when="after_move")
                if ydl.download([url]):
                    raise DownloadError("yt-dlp reported a download failure.")
            break
        except (DownloadError, ExtractorError) as error:
            _check_download_control(stop, pause)
            if attempt == max_retries or not any(
                word in str(error).lower() for word in ("timeout", "connection")
            ):
                raise
            report_progress(f"🔄 Retrying… {attempt + 1}/{max_retries}")
            if stop.wait(2):
                raise DownloadStopped() from error

    _check_download_control(stop, pause)


def describe_download_error(error):
    """Handle and interpret yt-dlp errors with user-friendly messages."""
    error_str = str(error).lower()

    if "age restricted" in error_str or "age restriction" in error_str:
        return "⚠️ This video is age-restricted. Unable to fetch details."
    elif "not available" in error_str or "removed" in error_str:
        return "❌ Video not found or has been removed/unavailable."
    elif "private" in error_str:
        return "🔒 This is a private video. Access denied."
    elif "authentication" in error_str or "login" in error_str:
        return "🔐 Authentication required. Video may require login."
    elif "network" in error_str or "connection" in error_str or "timeout" in error_str:
        return "🌐 Network error. Check your internet connection."
    elif "ffmpeg" in error_str or "postprocessor" in error_str:
        return "🎬 FFmpeg not found. Required for this format. Please install FFmpeg."
    elif "invalid url" in error_str or "no video id" in error_str:
        return "❌ Invalid YouTube URL. Please provide a valid URL."
    elif "bot detected" in error_str or "http error 429" in error_str:
        return "🚫 Too many requests detected. Please wait before trying again."
    else:
        return f"❌ Error: {str(error)[:100]}"
