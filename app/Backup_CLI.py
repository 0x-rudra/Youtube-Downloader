from yt_dlp import YoutubeDL
import os

from download_quality import VIDEO_QUALITIES, audio_quality_options, video_quality_options

# === PROMPT USER FOR INPUTS ===
print("🎥 YT-DLP CLI Downloader\n")

# Video or Playlist URL
video_url = input("🔗 Enter the YouTube video or playlist URL: ").strip()

# Output directory
output_path = input("📁 Enter the download directory (default: current folder): ").strip()
if not output_path:
    output_path = os.getcwd()
if not output_path.endswith(os.sep):
    output_path += os.sep

# Filename (optional)
custom_filename = input("📝 Enter custom filename (leave blank to use video title): ").strip()
filename_template = custom_filename + ".%(ext)s" if custom_filename else "%(title)s.%(ext)s"

# Quality selection
qualities = (*VIDEO_QUALITIES, "Audio only")
print("\nChoose the desired quality:")
for index, quality in enumerate(qualities, start=1):
    print(f"{index}. {quality}")
choice = input("Enter a number (default: 1): ").strip()
quality = dict(zip(map(str, range(1, len(qualities) + 1)), qualities)).get(choice, "Best")

if quality == "Audio only":
    file_format = input("Audio format: Original, MP3, M4A, WAV (default: Original): ").strip().lower()
    if file_format not in {"mp3", "m4a", "wav"}:
        file_format = "original"
    quality_options = audio_quality_options(file_format)
else:
    container = input("Container: Auto, MP4, WebM, MKV (default: Auto): ").strip().lower()
    if container not in {"mp4", "webm", "mkv"}:
        container = "auto"
    quality_options = video_quality_options(quality, container)

ydl_opts = {
    "outtmpl": output_path + filename_template,
    "noplaylist": False,
    **quality_options,
}

# === RUN DOWNLOAD ===
print("\n⬇️ Starting download...\n")
try:
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([video_url])
    print("\n✅ Download completed.")
except Exception as e:
    print(f"\n❌ Error occurred: {e}")
