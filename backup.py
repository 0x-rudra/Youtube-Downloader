import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import threading
import traceback
from yt_dlp import YoutubeDL
import re


class VideoDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("▶️ YouTube Video Downloader")
        self.root.geometry("1200x1000")
        self.root.minsize(1200, 500)
        self.formats = {
            "360p": "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360]",
            "480p": "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480]",
            "720p": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]",
            "1080p": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]",
            "2k": "bestvideo[height<=1440][ext=mp4]+bestaudio[ext=m4a]/best[height<=1440]",
            "best": "bestvideo+bestaudio/best",
            "audio": "bestaudio/best",
        }
        self.stop_download_flag = threading.Event()
        self.pause_download_flag = threading.Event()
        self.download_thread = None
        self.log_window = None
        self.about_window = None
        self.create_widgets()

    def create_widgets(self):
        default_font = ("Times New Roman", 16)
        self.root.option_add("*Font", default_font)
        style = ttk.Style()
        style.configure("TButton", font=default_font)
        style.configure("TLabel", font=default_font)
        style.configure("TCheckbutton", font=default_font)
        style.configure("TRadiobutton", font=default_font)
        style.configure("TLabelFrame", font=("Times New Roman", 16, "bold"))

        main = ttk.Frame(self.root, padding="10")
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text="YouTube Video/playlist Downloader",
            font=("Copperplate Gothic Light", 40, "bold"),
        ).pack(pady=(5, 10))

        url_frame = ttk.Frame(main)
        url_frame.pack(fill="x", expand=True, pady=(0, 10))

        ttk.Label(url_frame, text="📁File Name:").pack(side="left", padx=(10, 4))
        self.file_name_var = tk.StringVar()
        ttk.Entry(
            url_frame, textvariable=self.file_name_var, font=default_font, width=18
        ).pack(side="left", padx=(0, 20), ipady=3)

        self.url_var = tk.StringVar()
        url_entry = ttk.Entry(
            url_frame,
            textvariable=self.url_var,
            font=("Times New Roman", 15),
            width=50,
            justify="left",
        )
        url_entry.pack(side="left", ipady=6, padx=(0, 20))
        url_entry.insert(0, "🔗 YouTube Link ")

        url_entry.bind(
            "<FocusIn>",
            lambda e: self.url_var.set("")
            if self.url_var.get() == "🔗 YouTube Link "
            else None,
        )
        url_entry.bind(
            "<FocusOut>",
            lambda e: self.url_var.set("🔗 YouTube Link: Paste your URL here ")
            if not self.url_var.get()
            else None,
        )

        btns_frame = ttk.Frame(url_frame)
        btns_frame.pack(side="right", padx=(10, 10))
        ttk.Button(btns_frame, text="📝Paste", command=self.paste_url).pack(
            side="left", ipadx=14, ipady=8, padx=(0, 8)
        )
        ttk.Button(
            btns_frame, text="🗑️Clear", command=lambda: self.url_var.set("")
        ).pack(side="left", ipadx=10, ipady=8)

        self.info_frame = ttk.LabelFrame(main, text="🧠Video Details", padding="10")
        self.info_frame.pack(fill="x", pady=(0, 10))
        self.info_text = tk.Text(
            self.info_frame, height=6, state="disabled", font=("Times New Roman", 13)
        )
        self.info_text.pack(fill="x", expand=True)
        ttk.Button(
            self.info_frame, text="📥 Fetch Info", command=self.fetch_video_details
        ).pack(anchor="e", pady=4)

        action_frame = ttk.Frame(main)
        action_frame.pack(fill="x", pady=10)

        ttk.Label(action_frame, text="Type:", font=("Times New Roman", 15)).pack(
            side="left", padx=(0, 10)
        )
        self.download_type = tk.StringVar(value="Video🎥")
        type_combo = ttk.Combobox(
            action_frame,
            textvariable=self.download_type,
            values=["Video🎥", "Playlist📁🎬"],
            font=("Times New Roman", 15),
            state="readonly",
            width=10,
        )
        type_combo.pack(side="left", padx=(0, 30), ipadx=8, ipady=6)

        download_btn_frame = ttk.Frame(action_frame)
        download_btn_frame.pack(side="left", padx=20)
        ttk.Button(
            download_btn_frame, text="Download 💾", command=self.start_download
        ).pack(side="left", ipadx=10, ipady=8, padx=(0, 10))

        self.pause_btn = ttk.Button(
            download_btn_frame,
            text="⏸ Pause",
            command=self.toggle_pause,
            state="disabled",
        )
        self.pause_btn.pack(side="left", ipadx=10, ipady=8, padx=(0, 10))

        self.stop_btn = ttk.Button(
            download_btn_frame,
            text="⏹ Stop",
            command=self.stop_download,
            state="disabled",
        )
        self.stop_btn.pack(side="left", ipadx=10, ipady=8)

        options = ttk.Frame(main)
        options.pack(fill="x", pady=4)

        format_frame = ttk.LabelFrame(options, text="📼Format", padding="5")
        format_frame.pack(side="left", padx=20, fill="y")
        format_inner = ttk.Frame(format_frame)
        format_inner.pack()

        self.format_type_var = tk.StringVar(value="Video🎥")
        type_combo = ttk.Combobox(
            format_inner,
            textvariable=self.format_type_var,
            values=["Video🎥", "Audio🎵"],
            font=("Times New Roman", 16),
            state="readonly",
            width=10,
        )
        type_combo.pack(anchor="w", pady=(0, 10))

        self.format_var = tk.StringVar()
        self.format_radio_frame = ttk.Frame(format_inner)
        self.format_radio_frame.pack(anchor="w")

        def update_format_radios(*args):
            for widget in self.format_radio_frame.winfo_children():
                widget.destroy()
            if self.format_type_var.get() == "Audio":
                self.format_var.set("mp3")
                for fmt in ["mp3", "m4a", "wav"]:
                    ttk.Radiobutton(
                        self.format_radio_frame,
                        text=fmt.upper(),
                        variable=self.format_var,
                        value=fmt,
                    ).pack(anchor="w", pady=4)
            else:
                self.format_var.set("mp4")
                for fmt in ["mp4", "webm", "mkv"]:
                    ttk.Radiobutton(
                        self.format_radio_frame,
                        text=fmt.upper(),
                        variable=self.format_var,
                        value=fmt,
                    ).pack(anchor="w", pady=4)

        self.format_type_var.trace_add("write", update_format_radios)
        update_format_radios()

        quality_frame = ttk.LabelFrame(options, text="🎚️Quality", padding=8)
        quality_frame.pack(side="left", padx=20, fill="y")

        self.quality_var = tk.StringVar(value="720p")
        quality_options = [
            ("360p", 0, 0),
            ("480p", 1, 0),
            ("720p", 2, 0),
            ("1080p", 0, 1),
            ("2k", 1, 1),
            ("best", 2, 1),
        ]

        for text, row, col in quality_options:
            label = text.upper() if text != "best" else "BEST"
            ttk.Radiobutton(
                quality_frame, text=label, variable=self.quality_var, value=text
            ).grid(row=row, column=col, sticky="w", padx=20, pady=10)

        self.settings_frame = ttk.LabelFrame(options, text="Settings ⚙️", padding="16")
        self.settings_frame.pack(side="right", padx=20, fill="y")
        self.path_var = tk.StringVar(value=os.path.expanduser("~/Downloads/"))
        ttk.Entry(
            self.settings_frame,
            textvariable=self.path_var,
            font=("Times New Roman", 16),
        ).pack(fill="x", pady=6, ipady=6)
        ttk.Button(self.settings_frame, text="🔎Browse", command=self.browse_path).pack(
            fill="x", pady=6, ipadx=14, ipady=8
        )
        self.sub_var = tk.BooleanVar()
        ttk.Checkbutton(
            self.settings_frame, text="Subtitles 🗣️", variable=self.sub_var
        ).pack(anchor="w", pady=6)

        self.progress = ttk.Progressbar(main, mode="indeterminate")
        self.progress.pack(fill="x", pady=16)

        logs_btn_frame = ttk.Frame(main)
        logs_btn_frame.pack(pady=12)
        self.show_logs = ttk.Button(
            logs_btn_frame, text="📜Show Logs", command=self.open_log_window
        )
        self.show_logs.pack(side="left", ipadx=20, ipady=10, padx=(0, 10))
        self.about_btn = ttk.Button(
            logs_btn_frame, text="ℹ   About", command=self.open_about_window
        )
        self.about_btn.pack(side="left", ipadx=20, ipady=10)

        self.status = tk.StringVar(value="Idle")
        ttk.Label(
            main, textvariable=self.status, font=("Times New Roman", 12, "italic")
        ).pack(anchor="w", pady=(5, 0))

    def paste_url(self):
        try:
            self.url_var.set(self.root.clipboard_get().strip())
        except:
            messagebox.showwarning("Error", "Clipboard empty")

    def browse_path(self):
        folder = filedialog.askdirectory(initialdir=self.path_var.get())
        if folder:
            self.path_var.set(folder + "/")

    def open_log_window(self):
        if self.log_window and self.log_window.winfo_exists():
            self.log_window.lift()
            return
        self.log_window = tk.Toplevel(self.root)
        self.log_window.title("Download Log")
        self.log_window.geometry("700x300")
        self.log_window.protocol("WM_DELETE_WINDOW", self.close_log_window)
        log_frame = ttk.Frame(self.log_window, padding="10")
        log_frame.pack(fill="both", expand=True)
        self.log_text = tk.Text(
            log_frame, height=10, state="disabled", font=("Times New Roman", 14)
        )
        self.log_text.pack(fill="both", expand=True)
        clear_btn = ttk.Button(log_frame, text="Clear Log", command=self.clear_log)
        clear_btn.pack(pady=6)

    def close_log_window(self):
        if self.log_window:
            self.log_window.destroy()
            self.log_window = None

    def log(self, msg):
        if hasattr(self, "log_text") and self.log_text.winfo_exists():
            self.log_text.config(state="normal")
            self.log_text.insert("end", f"{msg}\n")
            self.log_text.see("end")
            self.log_text.config(state="disabled")

    def clear_log(self):
        if hasattr(self, "log_text") and self.log_text.winfo_exists():
            self.log_text.config(state="normal")
            self.log_text.delete(1.0, "end")
            self.log_text.config(state="disabled")

    def start_download(self):
        url = self.url_var.get().strip()
        if not url or url == "Paste YouTube URL here...":
            self.log("⚠️ Please enter a valid YouTube URL before downloading.")
            messagebox.showwarning("Warning", "Please enter a valid YouTube URL")
            return

        self.progress.start()
        self.status.set("Downloading...")
        self.stop_download_flag.clear()
        self.pause_download_flag.clear()
        self.stop_btn.config(state="normal")
        self.pause_btn.config(state="normal", text="Pause")
        self.download_thread = threading.Thread(
            target=self.download, args=(url,), daemon=True
        )
        self.download_thread.start()

    def stop_download(self):
        self.stop_download_flag.set()
        self.status.set("Stopping download...")
        self.log("⏹️ Stopping download...")

    def toggle_pause(self):
        if not self.pause_download_flag.is_set():
            self.pause_download_flag.set()
            self.status.set("Paused")
            self.pause_btn.config(text="Resume")
            self.log("⏸️ Paused")
        else:
            self.pause_download_flag.clear()
            self.status.set("Downloading...")
            self.pause_btn.config(text="Pause")
            self.log("▶️ Resumed")

    def download(self, url):
        try:
            path = self.path_var.get().rstrip("/") + "/"
            os.makedirs(path, exist_ok=True)
            file_name = self.file_name_var.get().strip()

            # Set output template
            if file_name:
                outtmpl = f"{path}{file_name}.%(ext)s"
            else:
                outtmpl = f"{path}%(title)s.%(ext)s"

            opts = {
                "outtmpl": outtmpl,
                "progress_hooks": [self.progress_hook],
                "noplaylist": self.download_type.get().lower() != "playlist",
                "extract_flat": False,
            }

            # Add subtitle options
            if self.sub_var.get():
                opts.update(
                    {
                        "writesubtitles": True,
                        "writeautomaticsub": True,
                        "subtitleslangs": ["en", "en-US", "en-GB"],
                        "subtitlesformat": "srt/best",
                    }
                )

            # Configure format based on type
            if self.format_type_var.get().lower() == "audio":
                opts.update(
                    {
                        "format": "bestaudio/best",
                        "postprocessors": [
                            {
                                "key": "FFmpegExtractAudio",
                                "preferredcodec": self.format_var.get(),
                                "preferredquality": "320",
                            }
                        ],
                    }
                )
            else:
                # Video download
                quality = self.quality_var.get()
                video_format = self.format_var.get()

                # Create more specific format selectors based on quality and format
                if quality == "best":
                    format_selector = f"bestvideo[ext={video_format}]+bestaudio/bestvideo+bestaudio/best"
                elif quality in ["360p", "480p", "720p", "1080p", "2k"]:
                    height = quality.replace("p", "").replace(
                        "k", "440" if quality == "2k" else ""
                    )
                    if video_format == "webm":
                        format_selector = f"bestvideo[height<={height}][ext=webm]+bestaudio[ext=webm]/bestvideo[height<={height}]+bestaudio/best[height<={height}]"
                    elif video_format == "mkv":
                        format_selector = f"bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<={height}]+bestaudio/best[height<={height}]"
                    else:  # mp4
                        format_selector = f"bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<={height}]+bestaudio/best[height<={height}]"
                else:
                    format_selector = "bestvideo+bestaudio/best"

                opts["format"] = format_selector

                # Add post-processor for format conversion if needed
                if video_format != "mp4":
                    opts["postprocessors"] = [
                        {"key": "FFmpegVideoConvertor", "preferedformat": video_format}
                    ]

                # Add merge output format
                opts["merge_output_format"] = video_format

            self.log(f"Starting download with format: {opts.get('format', 'default')}")
            self.log(
                f"Selected quality: {self.quality_var.get()}, Format: {self.format_var.get()}"
            )
            self.log(f"Output template: {outtmpl}")

            with YoutubeDL(opts) as ydl:
                # Check if download was stopped before starting
                if self.stop_download_flag.is_set():
                    self.root.after(0, self.download_stopped)
                    return

                # Log available formats for debugging
                try:
                    info = ydl.extract_info(url, download=False)
                    if "formats" in info:
                        self.log("Available formats:")
                        for fmt in info["formats"][:5]:  # Show first 5 formats
                            height = fmt.get("height", "N/A")
                            ext = fmt.get("ext", "N/A")
                            filesize = fmt.get("filesize", "N/A")
                            if filesize != "N/A" and filesize:
                                filesize_mb = round(filesize / (1024 * 1024), 1)
                                self.log(f"  {height}p {ext} - ~{filesize_mb}MB")
                            else:
                                self.log(f"  {height}p {ext} - Size unknown")
                except Exception as e:
                    self.log(f"Could not fetch format info: {e}")

                # Download the video/playlist
                ydl.download([url])

            # Check final status
            if self.stop_download_flag.is_set():
                self.root.after(0, self.download_stopped)
            else:
                self.root.after(0, self.download_complete)

        except Exception as e:
            error_msg = str(e)
            full_error = traceback.format_exc()
            self.log(f"❌ Error: {error_msg}")
            self.log(f"Full traceback:\n{full_error}")
            self.root.after(0, lambda: self.download_error(error_msg))

    def download_stopped(self):
        self.progress.stop()
        self.status.set("Download Stopped")
        self.stop_btn.config(state="disabled")
        self.pause_btn.config(state="disabled", text="Pause")
        self.log("⏹️ Download stopped by user.")

    def download_complete(self):
        self.progress.stop()
        self.status.set("Download Complete")
        self.stop_btn.config(state="disabled")
        self.pause_btn.config(state="disabled", text="Pause")
        self.log("✅ Download completed successfully!")
        messagebox.showinfo("Success", "Download finished successfully!")

    def download_error(self, error):
        self.progress.stop()
        self.status.set("Download Failed")
        self.stop_btn.config(state="disabled")
        self.pause_btn.config(state="disabled", text="Pause")
        self.log(f"❌ Download failed: {error}")
        messagebox.showerror("Download Error", f"Download failed:\n{error}")

    def progress_hook(self, d):
        import time

        try:
            # Check if download should be stopped
            if self.stop_download_flag.is_set():
                raise Exception("Download stopped by user.")

            # Handle pause functionality
            while self.pause_download_flag.is_set():
                if self.stop_download_flag.is_set():
                    raise Exception("Download stopped by user.")
                time.sleep(0.1)

            # Remove ANSI escape codes utility
            def strip_ansi(text):
                ansi_escape = re.compile(r"\x1B\[[0-?]*[ -/]*[@-~]")
                return ansi_escape.sub("", text)

            # Show destination if available
            if (
                d.get("filename")
                and d["status"] == "downloading"
                and not hasattr(self, "_dest_logged")
            ):
                dest_line = f"[download] Destination: {d['filename']}"
                self.log(strip_ansi(dest_line))
                self._dest_logged = True

            # Update progress information
            if d["status"] == "downloading":
                percent = d.get("_percent_str", "N/A").strip()
                # Prefer total_bytes_str, then total_bytes_estimate_str, else show 'Unknown'
                total = d.get("_total_bytes_str")
                if not total:
                    total = d.get("_total_bytes_estimate_str")
                if not total:
                    total = "Unknown"
                speed = d.get("_speed_str", "N/A").strip()
                eta = d.get("_eta_str", "N/A").strip()
                frag = ""
                if (
                    d.get("fragments")
                    and d.get("fragment_index")
                    and d.get("fragment_count")
                ):
                    frag = f" (frag {d['fragment_index']}/{d['fragment_count']})"
                log_line = f"[download] {percent} of {total} at {speed} ETA {eta}{frag}"
                self.log(strip_ansi(log_line))
            elif d["status"] == "finished":
                filename = os.path.basename(d.get("filename", "file"))
                self.log(f"✅ Finished downloading: {filename}")
                self.log("🔄 Post-processing...")
                if hasattr(self, "_dest_logged"):
                    del self._dest_logged

        except Exception as e:
            self.log(f"⚠️ Progress error: {e}")
            raise

    def open_about_window(self):
        if (
            hasattr(self, "about_window")
            and self.about_window
            and self.about_window.winfo_exists()
        ):
            self.about_window.lift()
            return
        self.about_window = tk.Toplevel(self.root)
        self.about_window.title("About")
        self.about_window.geometry("675x425")
        self.about_window.resizable(False, False)
        about_frame = ttk.Frame(self.about_window, padding="20")
        about_frame.pack(fill="both", expand=True)
        about_text = (
            "YouTube Video Downloader\n"
            "Version: 1.0.0.1\n\n\n"
            "Created by: Rudransha Gupta\n"
            "LinkedIn: www.linkedin.com/in/rudransha-gupta-6b8051296\n"
            "X: https://x.com/0x_rudra3000\n"
            "GitHub: https://github.com/0x-rudra\n\n\n"
            "This tool allows you to download YouTube videos and playlists\n"
            "in various formats and qualities with ease.\n\n"
            "Updates for this tool will be available on GitHub.\n"
        )
        text_widget = tk.Text(about_frame, wrap="word", font=("MV Boli", 15), height=15)
        text_widget.insert("1.0", about_text)
        text_widget.config(
            state="disabled"
        )  # prevent editing but still allow selection
        text_widget.pack(fill="both", expand=True)
        ttk.Button(about_frame, text="Close", command=self.about_window.destroy).pack(
            pady=20
        )

    def fetch_video_details(self):
        url = self.url_var.get().strip()
        if not url or url == "Paste YouTube URL here...":
            messagebox.showwarning("Warning", "Please enter a valid YouTube URL")
            return

        self.status.set("🔎 Fetching video info...")
        self.log("🔍 Fetching video information...")

        def fetch_info():
            try:
                ydl_opts = {
                    "quiet": True,
                    "no_warnings": True,
                    "skip_download": True,
                    "extract_flat": False,
                }

                with YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)

                    # Handle playlists
                    if "entries" in info:
                        playlist_title = info.get("title", "Unknown Playlist")
                        entry_count = len(info["entries"])
                        first_video = info["entries"][0] if info["entries"] else None

                        if first_video:
                            details = f"Playlist: {playlist_title}\n"
                            details += f"Videos: {entry_count}\n"
                            details += (
                                f"First video: {first_video.get('title', 'Unknown')}\n"
                            )
                            details += f"Duration: {first_video.get('duration', 'Unknown')} seconds\n"
                            details += (
                                f"Uploader: {first_video.get('uploader', 'Unknown')}"
                            )
                        else:
                            details = f"Playlist: {playlist_title}\nNo videos found"
                    else:
                        # Single video
                        title = info.get("title", "Unknown Title")
                        duration = info.get("duration", "Unknown")
                        uploader = info.get("uploader", "Unknown")
                        view_count = info.get("view_count", "Unknown")
                        upload_date = info.get("upload_date", "Unknown")

                        details = f"Title: {title}\n"
                        details += f"Duration: {duration} seconds\n"
                        details += f"Uploader: {uploader}\n"
                        details += f"Views: {view_count}\n"
                        details += f"Upload Date: {upload_date}"

                    # Update UI in main thread
                    def update_ui():
                        self.info_text.config(state="normal")
                        self.info_text.delete(1.0, "end")
                        self.info_text.insert("end", details)
                        self.info_text.config(state="disabled")
                        self.status.set("✅ Video info loaded")
                        self.log("✅ Video information loaded successfully")

                    self.root.after(0, update_ui)

            except Exception as e:
                error_msg = str(e)
                self.log(f"❌ Error fetching video info: {error_msg}")

                def show_error():
                    self.status.set("❌ Error fetching info")
                    messagebox.showerror(
                        "Error", f"Failed to fetch video info:\n{error_msg}"
                    )

                self.root.after(0, show_error)

        # Run in separate thread to avoid blocking UI
        info_thread = threading.Thread(target=fetch_info, daemon=True)
        info_thread.start()


if __name__ == "__main__":
    root = tk.Tk()
    app = VideoDownloader(root)
    root.mainloop()
