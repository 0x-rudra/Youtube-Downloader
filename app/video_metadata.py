"""Fetch and format YouTube metadata independently of the UI."""

from datetime import datetime

from yt_dlp import YoutubeDL
from yt_dlp.utils import format_bytes

from download_quality import AUDIO_QUALITIES, VIDEO_QUALITIES, audio_quality_options, video_quality_options


def _stream_size(stream, duration):
    size = stream.get("filesize") or stream.get("filesize_approx")
    rate = stream.get("tbr") or stream.get("abr") or stream.get("vbr")
    return size or (duration * rate * 125 if duration and rate else None)


def _size_estimates(downloader, info):
    if info.get("is_live"):
        return {}
    formats = info.get("formats") or []
    duration = info.get("duration")
    context = {
        "formats": formats,
        "has_merged_format": any("none" not in (f.get("acodec"), f.get("vcodec")) for f in formats),
        "incomplete_formats": all(f.get("vcodec") == "none" for f in formats)
        or all(f.get("acodec") == "none" for f in formats),
    }

    def select(options):
        selector = downloader.build_format_selector(options["format"])
        return next(selector(context), None)

    estimates = {}

    def add(key, size):
        if size:
            estimates[key] = format_bytes(size)

    for quality in VIDEO_QUALITIES:
        selected = select(video_quality_options(quality))
        if selected:
            sizes = [_stream_size(stream, duration) for stream in selected.get("requested_formats", [selected])]
            if all(sizes):
                add("Video:" + quality, sum(sizes))

    original = select(audio_quality_options())
    if original:
        add("original:Source", _stream_size(original, duration))

    audio = select(audio_quality_options("mp3"))
    if audio and duration:
        for quality in AUDIO_QUALITIES:
            # LAME's highest-quality VBR mode typically averages around 245 kbps.
            rate = 245 if quality == "Best" else int(quality.split()[0])
            add("mp3:" + quality, duration * rate * 125)
        # AAC is variable bitrate; use the source audio rate as a rough proxy.
        rate = audio.get("abr") or (audio.get("tbr") if audio.get("vcodec") == "none" else None)
        if rate:
            add("m4a:Best", duration * rate * 125)
        sample_rate = audio.get("asr") or 48000
        channels = audio.get("audio_channels") or 2
        add("wav:Uncompressed", duration * sample_rate * channels * 2)
    return estimates


def fetch_details(url, playlist=False):
    options = {"quiet": True, "no_warnings": True, "skip_download": True, "socket_timeout": 30,
               "noplaylist": not playlist, "extract_flat": "in_playlist"}
    with YoutubeDL(options) as downloader:
        info = downloader.extract_info(url, download=False)
        if "entries" in info:
            count = sum(1 for entry in info["entries"] if entry)
            return dict(title=f"📁 Playlist: {info.get('title', 'Unknown Playlist')}",
                        duration=f"{count} videos", uploader="Playlist",
                        views="", likes="N/A", date="N/A",
                        thumbnail=info.get("thumbnail"))
        estimates = _size_estimates(downloader, info)

    minutes, seconds = divmod(int(info.get("duration") or 0), 60)
    date = "N/A"
    try:
        date = datetime.strptime(info.get("upload_date") or "", "%Y%m%d").strftime("%b %d, %Y")
    except ValueError:
        pass

    views = info.get("view_count")
    likes = info.get("like_count")
    return dict(
        title=info.get("title") or "Unknown Title",
        duration=f"{minutes}m {seconds}s" if minutes else f"{seconds}s",
        uploader=info.get("uploader") or "Unknown",
        views=f"{views:,} views" if isinstance(views, int) else "Unknown",
        likes=f"{likes:,} likes" if isinstance(likes, int) else "N/A",
        date=date,
        thumbnail=info.get("thumbnail"),
        estimates=estimates,
    )
