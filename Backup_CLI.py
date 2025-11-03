from yt_dlp import YoutubeDL
import os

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
print("\n🎚️  Choose the desired quality:")
print("1. 1080p\n2. 720p\n3. 480p\n4. 360p\n5. Audio only\n6. Best available")
quality_input = input("Enter the number corresponding to your choice (default: 6): ").strip()

quality_map = {
    '1': '1080p',
    '2': '720p',
    '3': '480p',
    '4': '360p',
    '5': 'audio',
    '6': 'best',
    '': 'best',
}
quality_choice = quality_map.get(quality_input, 'best')

# === FORMAT SELECTION MAP ===
format_map = {
    '1080p': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
    '720p':  'bestvideo[height<=720]+bestaudio/best[height<=720]',
    '480p':  'bestvideo[height<=480]+bestaudio/best[height<=480]',
    '360p':  'bestvideo[height<=360]+bestaudio/best[height<=360]',
    'audio': 'bestaudio/best',
    'best':  'bestvideo+bestaudio/best',
}

# === YTDLP CONFIGURATION ===
ydl_opts = {
    'outtmpl': output_path + filename_template,
    'format': format_map.get(quality_choice, 'best'),
    'merge_output_format': 'mp4',
    'quiet': False,
    'noplaylist': False,
    'postprocessors': [{
        'key': 'FFmpegVideoConvertor',
        'preferedformat': 'mp4',
    }],
}

# === RUN DOWNLOAD ===
print("\n⬇️ Starting download...\n")
try:
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([video_url])
    print("\n✅ Download completed.")
except Exception as e:
    print(f"\n❌ Error occurred: {e}")
