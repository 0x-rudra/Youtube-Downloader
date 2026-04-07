import customtkinter as ctk
from tkinter import messagebox, filedialog
import tkinter as tk
import os
import threading
from yt_dlp import YoutubeDL
import re

# Set theme and appearance
ctk.set_appearance_mode("System")  # Modes: system (default), light, dark
ctk.set_default_color_theme("blue")  # Themes: blue (default), dark-blue, green

class VideoDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("▶️ YouTube Video Downloader")
        self.root.geometry("1100x850")
        self.root.minsize(900, 600)

        self.stop_download_flag = threading.Event()
        self.pause_download_flag = threading.Event()
        self.download_thread = None
        self.log_window = None
        self.about_window = None

        self.url_placeholder = "🔗 Paste YouTube URL here..."

        self.create_widgets()

    def create_widgets(self):
        # Create a scrollable frame for the main content to ensure it fits on smaller screens
        main = ctk.CTkScrollableFrame(self.root, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # Header
        header_font = ctk.CTkFont(family="Segoe UI", size=32, weight="bold")
        ctk.CTkLabel(main, text="YouTube Downloader", font=header_font).pack(pady=(0, 20))

        # --- 1. SOURCE SECTION ---
        source_frame = ctk.CTkFrame(main)
        source_frame.pack(fill="x", pady=(0, 15), padx=10)

        ctk.CTkLabel(source_frame, text="1. Source & File Details", font=ctk.CTkFont(weight="bold", size=16)).pack(anchor="w", padx=15, pady=(10, 5))

        # URL Input
        url_container = ctk.CTkFrame(source_frame, fg_color="transparent")
        url_container.pack(fill="x", padx=15, pady=5)

        self.url_var = ctk.StringVar(value=self.url_placeholder)
        self.url_entry = ctk.CTkEntry(url_container, textvariable=self.url_var, font=ctk.CTkFont(size=14), height=40)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.url_entry.bind("<FocusIn>", self.on_url_focus_in)
        self.url_entry.bind("<FocusOut>", self.on_url_focus_out)

        ctk.CTkButton(url_container, text="📋 Paste", width=80, height=40, command=self.paste_url).pack(side="left", padx=(0, 5))
        ctk.CTkButton(url_container, text="🗑️ Clear", width=80, height=40, fg_color="#E74C3C", hover_color="#C0392B", command=self.clear_url).pack(side="left")

        # File details
        file_container = ctk.CTkFrame(source_frame, fg_color="transparent")
        file_container.pack(fill="x", padx=15, pady=(5, 15))

        ctk.CTkLabel(file_container, text="Custom Filename (Optional):").pack(side="left", padx=(0, 10))
        self.file_name_var = ctk.StringVar()
        ctk.CTkEntry(file_container, textvariable=self.file_name_var, width=200).pack(side="left", padx=(0, 20))

        ctk.CTkLabel(file_container, text="Download Type:").pack(side="left", padx=(0, 10))
        self.download_type = ctk.StringVar(value="Video")
        ctk.CTkOptionMenu(file_container, variable=self.download_type, values=["Video", "Playlist"], width=120).pack(side="left", padx=(0, 20))

        ctk.CTkButton(file_container, text="🔍 Fetch Details", command=self.fetch_video_details).pack(side="right")

        # --- 2. VIDEO INFO SECTION ---
        info_frame = ctk.CTkFrame(main)
        info_frame.pack(fill="x", pady=(0, 15), padx=10)

        ctk.CTkLabel(info_frame, text="2. Video Information", font=ctk.CTkFont(weight="bold", size=16)).pack(anchor="w", padx=15, pady=(10, 5))

        self.info_text = ctk.CTkTextbox(info_frame, height=100, font=ctk.CTkFont(size=13), state="disabled")
        self.info_text.pack(fill="x", padx=15, pady=(0, 15))

        # --- 3. SETTINGS SECTION ---
        settings_frame = ctk.CTkFrame(main)
        settings_frame.pack(fill="x", pady=(0, 15), padx=10)

        ctk.CTkLabel(settings_frame, text="3. Download Settings", font=ctk.CTkFont(weight="bold", size=16)).pack(anchor="w", padx=15, pady=(10, 5))

        settings_grid = ctk.CTkFrame(settings_frame, fg_color="transparent")
        settings_grid.pack(fill="x", padx=15, pady=(0, 15))

        # Column 1: Format
        col1 = ctk.CTkFrame(settings_grid, fg_color="transparent")
        col1.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(col1, text="Format Type:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(0, 5))

        self.format_type_var = ctk.StringVar(value="Video")
        ctk.CTkOptionMenu(col1, variable=self.format_type_var, values=["Video", "Audio"], command=self.update_format_radios).pack(anchor="w", pady=(0, 10))

        self.format_var = ctk.StringVar(value="mp4")
        self.format_radio_frame = ctk.CTkFrame(col1, fg_color="transparent")
        self.format_radio_frame.pack(anchor="w")
        self.update_format_radios(self.format_type_var.get())

        # Column 2: Quality
        col2 = ctk.CTkFrame(settings_grid, fg_color="transparent")
        col2.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(col2, text="Video Quality:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(0, 5))

        self.quality_var = ctk.StringVar(value="720p")
        qualities = [("360p", "360p"), ("480p", "480p"), ("720p", "720p"),
                     ("1080p", "1080p"), ("2K", "2k"), ("Best Overall", "best")]

        q_frame1 = ctk.CTkFrame(col2, fg_color="transparent")
        q_frame1.pack(anchor="w")
        q_frame2 = ctk.CTkFrame(col2, fg_color="transparent")
        q_frame2.pack(anchor="w")

        for i, (text, val) in enumerate(qualities):
            parent = q_frame1 if i < 3 else q_frame2
            ctk.CTkRadioButton(parent, text=text, variable=self.quality_var, value=val).pack(side="left", padx=(0, 15), pady=5)

        # Column 3: Location & Subtitles
        col3 = ctk.CTkFrame(settings_grid, fg_color="transparent")
        col3.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(col3, text="Save Location:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(0, 5))

        loc_frame = ctk.CTkFrame(col3, fg_color="transparent")
        loc_frame.pack(fill="x", pady=(0, 10))

        self.path_var = ctk.StringVar(value=os.path.expanduser("~/Downloads/"))
        ctk.CTkEntry(loc_frame, textvariable=self.path_var).pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkButton(loc_frame, text="Browse", width=60, command=self.browse_path).pack(side="left")

        self.sub_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(col3, text="Download Subtitles", variable=self.sub_var).pack(anchor="w", pady=5)

        # --- 4. PROGRESS & ACTIONS ---
        progress_frame = ctk.CTkFrame(main)
        progress_frame.pack(fill="x", pady=(0, 10), padx=10)

        self.progress = ctk.CTkProgressBar(progress_frame, mode="indeterminate")
        self.progress.pack(fill="x", padx=15, pady=(15, 5))
        self.progress.set(0)

        self.status = ctk.StringVar(value="Idle")
        ctk.CTkLabel(progress_frame, textvariable=self.status, font=ctk.CTkFont(slant="italic")).pack(padx=15, pady=(0, 10))

        actions_frame = ctk.CTkFrame(main, fg_color="transparent")
        actions_frame.pack(fill="x", padx=10, pady=10)

        self.download_btn = ctk.CTkButton(actions_frame, text="▶️ Start Download", font=ctk.CTkFont(weight="bold", size=15), height=45, fg_color="#2ECC71", hover_color="#27AE60", command=self.start_download)
        self.download_btn.pack(side="left", padx=(0, 10), expand=True, fill="x")

        self.pause_btn = ctk.CTkButton(actions_frame, text="⏸️ Pause", height=45, state="disabled", command=self.toggle_pause)
        self.pause_btn.pack(side="left", padx=(0, 10), expand=True, fill="x")

        self.stop_btn = ctk.CTkButton(actions_frame, text="⏹️ Stop", height=45, fg_color="#E74C3C", hover_color="#C0392B", state="disabled", command=self.stop_download)
        self.stop_btn.pack(side="left", padx=(0, 10), expand=True, fill="x")

        ctk.CTkButton(actions_frame, text="📜 Logs", height=45, fg_color="#34495E", hover_color="#2C3E50", command=self.open_log_window).pack(side="left", padx=(0, 10), expand=True, fill="x")
        ctk.CTkButton(actions_frame, text="ℹ️ About", height=45, fg_color="#34495E", hover_color="#2C3E50", command=self.open_about_window).pack(side="left", expand=True, fill="x")

    def update_format_radios(self, selected_type):
        for widget in self.format_radio_frame.winfo_children():
            widget.destroy()

        if selected_type == "Audio":
            self.format_var.set("mp3")
            formats = ["mp3", "m4a", "wav"]
        else:
            self.format_var.set("mp4")
            formats = ["mp4", "webm", "mkv"]

        for i, fmt in enumerate(formats):
            ctk.CTkRadioButton(self.format_radio_frame, text=fmt.upper(), variable=self.format_var, value=fmt).pack(side="left", padx=(0, 15), pady=5)

    def on_url_focus_in(self, event):
        if self.url_var.get() == self.url_placeholder:
            self.url_var.set("")

    def on_url_focus_out(self, event):
        if not self.url_var.get():
            self.url_var.set(self.url_placeholder)

    def paste_url(self):
        try:
            url = self.root.clipboard_get().strip()
            if url:
                self.url_var.set(url)
                self.status.set("✅ URL pasted from clipboard")
        except:
            messagebox.showwarning("Clipboard Empty", "Nothing found in clipboard")

    def clear_url(self):
        self.url_var.set("")
        self.url_entry.focus()

    def browse_path(self):
        folder = filedialog.askdirectory(initialdir=self.path_var.get())
        if folder:
            self.path_var.set(folder + os.sep)

    def fetch_video_details(self):
        url = self.url_var.get().strip()
        if not url or url == self.url_placeholder:
            messagebox.showwarning("Missing URL", "Please enter a valid YouTube URL first")
            return

        self.status.set("🔍 Fetching video info...")

        def fetch():
            try:
                ydl_opts = {'quiet': True, 'no_warnings': True, 'skip_download': True, 'extract_flat': False}
                with YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)

                    if 'entries' in info:
                        title = info.get('title', 'Unknown Playlist')
                        count = len([e for e in info.get('entries', []) if e])
                        details = f"📁 PLAYLIST: {title}\n"
                        details += f"🎥 Total Videos: {count}\n"
                    else:
                        title = info.get('title', 'Unknown Title')
                        duration = info.get('duration', 0)
                        uploader = info.get('uploader', 'Unknown')
                        view_count = info.get('view_count', 'Unknown')

                        mins, secs = divmod(duration or 0, 60)

                        details = f"🎥 TITLE: {title}\n"
                        details += f"⏱️ DURATION: {mins}:{secs:02d}\n"
                        details += f"👤 UPLOADER: {uploader}\n"
                        if isinstance(view_count, int):
                            details += f"👁️ VIEWS: {view_count:,}"
                        else:
                            details += f"👁️ VIEWS: {view_count}"

                    self.root.after(0, lambda: self._update_info_text(details))
                    self.root.after(0, lambda: self.status.set("✅ Details loaded"))
            except Exception as e:
                self.root.after(0, lambda: self.status.set("❌ Failed to fetch info"))
                self.root.after(0, lambda: self._update_info_text(f"Error fetching info: {str(e)}"))

        threading.Thread(target=fetch, daemon=True).start()

    def _update_info_text(self, text):
        self.info_text.configure(state="normal")
        self.info_text.delete("1.0", "end")
        self.info_text.insert("end", text)
        self.info_text.configure(state="disabled")

    def open_log_window(self):
        if self.log_window and self.log_window.winfo_exists():
            self.log_window.lift()
            return

        self.log_window = ctk.CTkToplevel(self.root)
        self.log_window.title("📜 Download Logs")
        self.log_window.geometry("800x400")
        self.log_window.transient(self.root)

        self.log_text = ctk.CTkTextbox(self.log_window, font=ctk.CTkFont(family="Consolas", size=12))
        self.log_text.pack(fill="both", expand=True, padx=10, pady=(10, 5))
        self.log_text.configure(state="disabled")

        ctk.CTkButton(self.log_window, text="Clear Logs", command=lambda: self._act_on_log("clear")).pack(pady=10)

    def _act_on_log(self, action, msg=""):
        if hasattr(self, 'log_text') and self.log_text.winfo_exists():
            self.log_text.configure(state="normal")
            if action == "clear":
                self.log_text.delete("1.0", "end")
            elif action == "append":
                self.log_text.insert("end", f"{msg}\n")
                self.log_text.see("end")
            self.log_text.configure(state="disabled")

    def log(self, msg):
        print(msg)
        self._act_on_log("append", msg)

    def open_about_window(self):
        if self.about_window and self.about_window.winfo_exists():
            self.about_window.lift()
            return

        self.about_window = ctk.CTkToplevel(self.root)
        self.about_window.title("ℹ️ About")
        self.about_window.geometry("500x350")
        self.about_window.transient(self.root)
        self.about_window.resizable(False, False)

        text = """
▶️ YouTube Video Downloader (Modern UI)
Version: 3.0.0

Created by: Rudransha Gupta
GitHub: github.com/0x-rudra
LinkedIn: linkedin.com/in/rudransha-gupta-6b8051296
Twitter/X: @0x_rudra3000

Powered by:
• yt-dlp for reliable downloads
• CustomTkinter for modern interfaces
        """

        textbox = ctk.CTkTextbox(self.about_window, font=ctk.CTkFont(size=14))
        textbox.pack(fill="both", expand=True, padx=20, pady=20)
        textbox.insert("1.0", text)
        textbox.configure(state="disabled")

    def start_download(self):
        url = self.url_var.get().strip()
        if not url or url == self.url_placeholder:
            messagebox.showwarning("Missing URL", "Please enter a valid YouTube URL")
            return

        self.progress.start()
        self.status.set("⬇️ Downloading...")
        self.stop_download_flag.clear()
        self.pause_download_flag.clear()

        self.download_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.pause_btn.configure(state="normal", text="⏸️ Pause")

        self.log("=" * 60)
        self.log("🚀 Starting download...")

        self.download_thread = threading.Thread(target=self.download, args=(url,), daemon=True)
        self.download_thread.start()

    def stop_download(self):
        self.stop_download_flag.set()
        self.status.set("🛑 Stopping...")
        self.log("🛑 Download stopping request sent...")

    def toggle_pause(self):
        if not self.pause_download_flag.is_set():
            self.pause_download_flag.set()
            self.status.set("⏸️ Paused")
            self.pause_btn.configure(text="▶️ Resume")
            self.log("⏸️ Download paused")
        else:
            self.pause_download_flag.clear()
            self.status.set("⬇️ Downloading...")
            self.pause_btn.configure(text="⏸️ Pause")
            self.log("▶️ Download resumed")

    def download(self, url):
        try:
            path = self.path_var.get().rstrip(os.sep) + os.sep
            os.makedirs(path, exist_ok=True)

            file_name = self.file_name_var.get().strip()
            outtmpl = f'{path}{file_name}.%(ext)s' if file_name else f'{path}%(title)s.%(ext)s'

            opts = {
                'outtmpl': outtmpl,
                'progress_hooks': [self.progress_hook],
                'noplaylist': self.download_type.get() != "Playlist",
                'extract_flat': False,
                'quiet': False
            }

            if self.sub_var.get():
                opts.update({
                    'writesubtitles': True,
                    'writeautomaticsub': True,
                    'subtitleslangs': ['en', 'en-US'],
                    'subtitlesformat': 'srt/best'
                })
                self.log("📝 Subtitles enabled")

            format_type = self.format_type_var.get()
            if format_type == "Audio":
                opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': self.format_var.get(),
                        'preferredquality': '320',
                    }]
                })
                self.log(f"🎵 Audio mode: {self.format_var.get().upper()}")
            else:
                quality = self.quality_var.get()
                video_format = self.format_var.get()

                if quality == 'best':
                    format_selector = 'bestvideo+bestaudio/best'
                else:
                    height = quality.replace('p', '').replace('k', '1440')
                    format_selector = f'bestvideo[height<={height}]+bestaudio/best[height<={height}]'

                opts['format'] = format_selector
                opts['merge_output_format'] = video_format

                if video_format != 'mp4':
                    opts['postprocessors'] = [{
                        'key': 'FFmpegVideoConvertor',
                        'preferedformat': video_format
                    }]
                self.log(f"🎥 Video mode: {quality} @ {video_format.upper()}")

            self.log(f"📁 Saving to: {path}")

            with YoutubeDL(opts) as ydl:
                if self.stop_download_flag.is_set():
                    self.root.after(0, self._on_download_stopped)
                    return
                ydl.download([url])

            if self.stop_download_flag.is_set():
                self.root.after(0, self._on_download_stopped)
            else:
                self.root.after(0, self._on_download_complete)

        except Exception as e:
            error_msg = str(e)
            self.log(f"❌ Error: {error_msg}")
            self.root.after(0, lambda: self._on_download_error(error_msg))

    def _reset_buttons(self):
        self.progress.stop()
        self.download_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.pause_btn.configure(state="disabled", text="⏸️ Pause")

    def _on_download_stopped(self):
        self._reset_buttons()
        self.status.set("🛑 Download Stopped")
        self.log("❌ Download stopped by user")

    def _on_download_complete(self):
        self._reset_buttons()
        self.status.set("✅ Download Complete!")
        self.log("✅ Download completed successfully!")
        messagebox.showinfo("Success", "Download finished successfully!")

    def _on_download_error(self, error):
        self._reset_buttons()
        self.status.set("❌ Download Failed")
        messagebox.showerror("Download Error", f"Failed:\n{error}")

    def progress_hook(self, d):
        import time
        try:
            if self.stop_download_flag.is_set():
                raise Exception("Stopped by user")

            while self.pause_download_flag.is_set():
                if self.stop_download_flag.is_set():
                    raise Exception("Stopped by user")
                time.sleep(0.1)

            def strip_ansi(text):
                return re.sub(r'\x1B\[[0-?]*[ -/]*[@-~]', '', text)

            if d['status'] == 'downloading':
                percent = d.get('_percent_str', 'N/A').strip()
                total = d.get('_total_bytes_str') or d.get('_total_bytes_estimate_str') or 'Unknown'
                speed = d.get('_speed_str', 'N/A').strip()

                log_line = f"[⬇️] {percent} of {total} @ {speed}"
                self.log(strip_ansi(log_line))
                self.root.after(0, lambda: self.status.set(f"Downloading... {percent}"))

            elif d['status'] == 'finished':
                filename = os.path.basename(d.get('filename', 'file'))
                self.log(f"✅ Downloaded: {filename}")
                self.root.after(0, lambda: self.status.set("🔄 Processing file..."))

        except Exception as e:
            self.log(f"⚠️ Progress update error: {e}")
            raise

if __name__ == "__main__":
    app_root = ctk.CTk()
    app = VideoDownloader(app_root)
    app_root.mainloop()
