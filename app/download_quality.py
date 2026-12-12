"""Shared yt-dlp quality choices for the GUI and backup CLI."""

VIDEO_QUALITIES = ("Best", "8K", "4K", "2K", "1080p", "720p", "480p", "360p", "240p", "144p")
MP3_BITRATES = (320, 256, 224, 192, 160, 128, 112, 96, 80, 64, 56, 48, 40, 32)
AUDIO_QUALITIES = ("Best", *(f"{rate} kbps" for rate in MP3_BITRATES))
RESOLUTION_LIMITS = {"8k": 4320, "4k": 2160, "2k": 1440}


def video_quality_options(quality, container="auto"):
    quality = quality.lower()
    resolution = RESOLUTION_LIMITS.get(quality, quality.removesuffix("p"))
    limit = "" if quality == "best" else f"[height<={resolution}]"
    options = {
        "format": f"bestvideo{limit}+bestaudio/best{limit}",
        "merge_output_format": "mkv" if container == "auto" else f"{container}/mkv",
    }
    if container != "auto":
        options.update(final_ext=container, postprocessors=[{
            "key": "FFmpegVideoRemuxer" if container == "mkv" else "FFmpegVideoConvertor",
            "preferedformat": container,
        }])
    return options


def audio_quality_options(file_format="original", quality="Best"):
    if file_format == "original":
        return {"format": "bestaudio"}
    bitrate = "0"
    if file_format == "mp3" and quality != "Best":
        if quality not in AUDIO_QUALITIES:
            raise ValueError("Choose a supported MP3 bitrate.")
        bitrate = quality.split()[0]
    return {
        "format": "bestaudio/best",
        "final_ext": file_format,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": file_format,
            "preferredquality": bitrate,
        }],
    }
