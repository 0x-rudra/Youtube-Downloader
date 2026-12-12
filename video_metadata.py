"""Fetch and format YouTube metadata independently of the UI."""

from datetime import datetime

from yt_dlp import YoutubeDL


def fetch_details(url):
    options = {"quiet": True, "no_warnings": True, "skip_download": True, "socket_timeout": 30}
    with YoutubeDL(options) as downloader:
        info = downloader.extract_info(url, download=False)
        if "entries" in info:
            count = sum(1 for entry in info["entries"] if entry)
            return dict(title=f"📁 Playlist: {info.get('title', 'Unknown Playlist')}",
                        duration=f"{count} videos", uploader="Playlist",
                        views="", likes="N/A", date="N/A",
                        thumbnail=info.get("thumbnail"))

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
    )
