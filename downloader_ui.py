"""CustomTkinter widgets and UI-thread coordination."""

import os
import platform
import subprocess
import threading
import time
from functools import partial
from queue import Empty, SimpleQueue
from tkinter import filedialog, messagebox

import customtkinter as ctk

from download_engine import DownloadStopped, build_download_options, describe_download_error, download, is_youtube_url
from download_history import load_history, save_history
from download_quality import VIDEO_QUALITIES
from downloader_theme import THEMES
from video_metadata import fetch_details


class VideoDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("▶️ YouTube Video Downloader")
        self.root.geometry("1100x850")
        self.root.minsize(900, 600)

        self.stop_download_flag = threading.Event()
        self.pause_download_flag = threading.Event()
        self.is_downloading = False
        self.log_window = None
        self.about_window = None
        self.max_retries = 3

        # Theme management
        self.current_theme = "aqua_black"
        self.themes = THEMES

        # Download history management
        self.history_file = os.path.join(os.path.expanduser("~"), ".youtube_downloader_history.json")
        self.download_history = load_history(self.history_file)
        self.history_window = None

        self.url_placeholder = "🔗 Paste YouTube URL here..."

        self.url_var = ctk.StringVar(master=root, value=self.url_placeholder)
        self.download_type = ctk.StringVar(master=root, value="Video")
        self.format_type_var = ctk.StringVar(master=root, value="Video")
        self.format_var = ctk.StringVar(master=root, value="auto")
        self.quality_var = ctk.StringVar(master=root, value="Best")
        self.file_name_var = ctk.StringVar(master=root)
        self.sub_var = ctk.BooleanVar(master=root, value=False)
        self.path_var = ctk.StringVar(master=root, value=os.path.expanduser("~/Downloads/"))
        self.status = ctk.StringVar(master=root, value="Ready to Download")
        self.ui_queue = SimpleQueue()
        self.details_request = 0
        self.create_widgets()
        self.root.after(40, self.process_ui_queue)

    def post_ui(self, callback, *args, **kwargs):
        self.ui_queue.put(partial(callback, *args, **kwargs))

    def process_ui_queue(self):
        self.root.after(40, self.process_ui_queue)
        for _ in range(100):
            try:
                callback = self.ui_queue.get_nowait()
            except Empty:
                break
            callback()

    def create_widgets(self):
        # Get current theme colors
        theme = self.themes[self.current_theme]

        # 7. Modern Font Stack & 8. Minimalist Logo and Accent Color
        main_font = ("Roboto", 14)
        title_font = ("Helvetica", 32, "bold")
        accent_color = theme["primary_accent"]
        card_bg = theme["card_bg"]
        text_color = theme["text_primary"]
        surface_bg = theme["surface_bg"]

        # Update root config with theme colors
        self.root.configure(fg_color=theme["background"])

        # Main viewport - 3. Dynamic Viewport / Clean Interface
        # Header (Minimalist Logo)
        header_frame = ctk.CTkFrame(self.root, fg_color="transparent", height=80)
        header_frame.pack(fill="x", padx=20, pady=(15, 15))

        logo_label = ctk.CTkLabel(header_frame, text="🎬  YouTube Downloader", font=title_font, text_color=accent_color)
        logo_label.pack(side="left", padx=10)

        theme_btn = ctk.CTkButton(header_frame, text="🎨 Switch Theme", width=150, height=40, font=("Roboto", 12, "bold"),
                                  fg_color=theme["button_bg"], text_color=theme["text_primary"],
                                  hover_color=theme["button_hover"], command=self.toggle_theme,
                                  border_width=2, border_color=accent_color)
        theme_btn.pack(side="right", padx=10)

        self.viewport = ctk.CTkScrollableFrame(self.root, fg_color="transparent")
        self.viewport.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # --- Card 1: URL & Source (Iconic URL Bar) ---
        # 2. Card-based Sections (corner_radius=15, themed background)
        url_card = ctk.CTkFrame(self.viewport, fg_color=card_bg, corner_radius=15, border_width=2, border_color=accent_color)
        url_card.pack(fill="x", padx=10, pady=(0, 15))


        # Iconic URL bar
        url_input_frame = ctk.CTkFrame(url_card, fg_color=card_bg)
        url_input_frame.pack(fill="x", padx=20, pady=20)

        url_icon = ctk.CTkLabel(url_input_frame, text="🔗", font=("Roboto", 20), text_color=accent_color)
        url_icon.pack(side="left", padx=(0, 10))

        self.url_entry = ctk.CTkEntry(url_input_frame, textvariable=self.url_var, font=main_font, height=45,
                                      fg_color=theme["entry_bg"], text_color=text_color,
                                      border_width=2, border_color=accent_color, corner_radius=10)
        self.url_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.url_entry.bind("<FocusIn>", self.on_url_focus_in)
        self.url_entry.bind("<FocusOut>", self.on_url_focus_out)

        btn_paste = ctk.CTkButton(url_input_frame, text="Paste", width=70, height=40,
                                 fg_color=theme["button_bg"], text_color=text_color,
                                 hover_color=theme["button_hover"], font=main_font, command=self.paste_url)
        btn_paste.pack(side="left", padx=(0, 5))
        btn_clear = ctk.CTkButton(url_input_frame, text="✕", width=40, height=40,
                                 fg_color="#E74C3C", text_color="#FFFFFF",
                                 hover_color="#C0392B", font=main_font, command=self.clear_url)
        btn_clear.pack(side="left")

        # --- Card 2: Video Ghost Info (Improved) ---
        # 6. Ghost UI (Placeholder for Video Info) - Enhanced Layout
        info_card = ctk.CTkFrame(self.viewport, fg_color=card_bg, corner_radius=15, border_width=2, border_color=accent_color)
        info_card.pack(fill="x", padx=10, pady=(0, 15))

        # Header with title and buttons
        info_header = ctk.CTkFrame(info_card, fg_color=card_bg)
        info_header.pack(fill="x", padx=20, pady=(15, 10))

        ctk.CTkLabel(info_header, text="🎥 Video Information", font=("Roboto", 16, "bold"), text_color=accent_color).pack(side="left")

        btn_frame = ctk.CTkFrame(info_header, fg_color="transparent")
        btn_frame.pack(side="right")

        ctk.CTkButton(btn_frame, text="🔗 Copy URL", width=100, height=30,
                     fg_color=theme["button_bg"], text_color=text_color,
                     hover_color=theme["button_hover"], font=("Roboto", 11),
                     command=self.copy_url_to_clipboard).pack(side="left", padx=5)

        ctk.CTkButton(btn_frame, text="🔍 Fetch Details", width=100, height=30,
                     fg_color=accent_color, text_color=text_color,
                     hover_color=theme["secondary_accent"], font=("Roboto", 11),
                     command=self.fetch_video_details).pack(side="left")

        # Info content frame with grid layout
        info_content = ctk.CTkFrame(info_card, fg_color="transparent")
        info_content.pack(fill="both", padx=20, pady=(0, 12))

        # Initialize info display variables
        self.info_title_label = ctk.CTkLabel(info_content, text="🔹 No video URL provided",
                                            font=("Roboto", 15, "bold"), text_color=text_color, wraplength=400, justify="left")
        self.info_title_label.pack(fill="x", pady=(3, 8))

        # Create grid for info details
        info_details_frame = ctk.CTkFrame(info_content, fg_color=theme["entry_bg"], corner_radius=8)
        info_details_frame.pack(fill="x", pady=3)

        # Duration
        duration_frame = ctk.CTkFrame(info_details_frame, fg_color="transparent")
        duration_frame.pack(fill="x", padx=12, pady=4, anchor="w")
        ctk.CTkLabel(duration_frame, text="⏱️ Duration:", font=("Roboto", 12, "bold"), text_color=accent_color, width=120, anchor="w").pack(side="left")
        self.info_duration_label = ctk.CTkLabel(duration_frame, text="N/A", font=("Roboto", 12), text_color=text_color)
        self.info_duration_label.pack(side="left", padx=12)

        # Uploader
        uploader_frame = ctk.CTkFrame(info_details_frame, fg_color="transparent")
        uploader_frame.pack(fill="x", padx=12, pady=4, anchor="w")
        ctk.CTkLabel(uploader_frame, text="👤 Uploader:", font=("Roboto", 12, "bold"), text_color=accent_color, width=120, anchor="w").pack(side="left")
        self.info_uploader_label = ctk.CTkLabel(uploader_frame, text="N/A", font=("Roboto", 12), text_color=text_color, anchor="w")
        self.info_uploader_label.pack(side="left", padx=12, fill="x", expand=True)

        # Views
        views_frame = ctk.CTkFrame(info_details_frame, fg_color="transparent")
        views_frame.pack(fill="x", padx=12, pady=4, anchor="w")
        ctk.CTkLabel(views_frame, text="👁️ Views:", font=("Roboto", 12, "bold"), text_color=accent_color, width=120, anchor="w").pack(side="left")
        self.info_views_label = ctk.CTkLabel(views_frame, text="N/A", font=("Roboto", 12), text_color=text_color)
        self.info_views_label.pack(side="left", padx=12)

        # Likes
        likes_frame = ctk.CTkFrame(info_details_frame, fg_color="transparent")
        likes_frame.pack(fill="x", padx=12, pady=4, anchor="w")
        ctk.CTkLabel(likes_frame, text="👍 Likes:", font=("Roboto", 12, "bold"), text_color=accent_color, width=120, anchor="w").pack(side="left")
        self.info_likes_label = ctk.CTkLabel(likes_frame, text="N/A", font=("Roboto", 12), text_color=text_color)
        self.info_likes_label.pack(side="left", padx=12)

        # Published Date
        date_frame = ctk.CTkFrame(info_details_frame, fg_color="transparent")
        date_frame.pack(fill="x", padx=12, pady=(4, 8), anchor="w")
        ctk.CTkLabel(date_frame, text="📅 Published:", font=("Roboto", 12, "bold"), text_color=accent_color, width=120, anchor="w").pack(side="left")
        self.info_date_label = ctk.CTkLabel(date_frame, text="N/A", font=("Roboto", 12), text_color=text_color)
        self.info_date_label.pack(side="left", padx=12)

        # --- Card 3: Download Settings ---
        settings_card = ctk.CTkFrame(self.viewport, fg_color=card_bg, corner_radius=15, border_width=2, border_color=accent_color)
        settings_card.pack(fill="x", padx=10, pady=(0, 15))

        ctk.CTkLabel(settings_card, text="Download Settings", font=("Roboto", 16, "bold"), text_color=text_color).pack(anchor="w", padx=20, pady=(15, 10))

        settings_grid = ctk.CTkFrame(settings_card, fg_color=card_bg)
        settings_grid.pack(fill="x", padx=20, pady=(0, 20))

        # Row 1: Type & Format
        r1 = ctk.CTkFrame(settings_grid, fg_color=card_bg)
        r1.pack(fill="x", pady=5)

        ctk.CTkLabel(r1, text="Download Type:", width=120, anchor="w", font=main_font, text_color=text_color).pack(side="left")
        ctk.CTkOptionMenu(r1, variable=self.download_type, values=["Video", "Playlist"], width=120,
                         fg_color=theme["button_bg"], button_color=accent_color, text_color=text_color).pack(side="left", padx=(0, 20))

        ctk.CTkLabel(r1, text="Media Format:", width=100, anchor="w", font=main_font, text_color=text_color).pack(side="left")
        ctk.CTkOptionMenu(r1, variable=self.format_type_var, values=["Video", "Audio"], width=120,
                         fg_color=theme["button_bg"], button_color=accent_color, text_color=text_color, command=self.update_format_radios).pack(side="left", padx=(0, 10))

        self.format_radio_frame = ctk.CTkFrame(r1, fg_color=card_bg)
        self.format_radio_frame.pack(side="left", fill="x", expand=True)
        self.update_format_radios(self.format_type_var.get())

        # Row 2: Quality
        r2 = ctk.CTkFrame(settings_grid, fg_color=card_bg)
        r2.pack(fill="x", pady=15)

        ctk.CTkLabel(r2, text="Video Quality:", width=120, anchor="w", font=main_font, text_color=text_color).pack(side="left")
        self.quality_menu = ctk.CTkOptionMenu(
            r2, variable=self.quality_var, values=list(VIDEO_QUALITIES), font=main_font,
            fg_color=theme["button_bg"], button_color=accent_color, text_color=text_color,
            state="normal" if self.format_type_var.get() == "Video" else "disabled",
        )
        self.quality_menu.pack(side="left")

        # Row 3: Name & Subtitles
        r3 = ctk.CTkFrame(settings_grid, fg_color=card_bg)
        r3.pack(fill="x", pady=5)

        ctk.CTkLabel(r3, text="Custom Name:", width=120, anchor="w", font=main_font, text_color=text_color).pack(side="left")
        ctk.CTkEntry(r3, textvariable=self.file_name_var, height=35, fg_color=theme["entry_bg"],
                    text_color=text_color, border_width=1, border_color=accent_color).pack(side="left", fill="x", expand=True, padx=(0, 20))

        ctk.CTkSwitch(r3, text="Download Subtitles", variable=self.sub_var, progress_color=accent_color,
                     text_color=text_color, font=main_font).pack(side="left")

        # Row 4: Path
        r4 = ctk.CTkFrame(settings_grid, fg_color=card_bg)
        r4.pack(fill="x", pady=15)

        ctk.CTkLabel(r4, text="Save Location:", width=120, anchor="w", font=main_font, text_color=text_color).pack(side="left")

        # Path display with breadcrumb
        self.path_display_frame = ctk.CTkFrame(r4, fg_color="transparent")
        self.path_display_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.path_label = ctk.CTkLabel(self.path_display_frame, text="📁 Downloads", font=("Roboto", 12), text_color=accent_color)
        self.path_label.pack(side="left", fill="x", expand=True)
        self.update_path_label()

        ctk.CTkButton(r4, text="📂 Browse", width=80, height=35, fg_color=theme["button_bg"],
                     text_color=text_color, hover_color=theme["button_hover"],
                     font=main_font, command=self.browse_path).pack(side="left", padx=(0, 5))

        ctk.CTkButton(r4, text="📁 Open", width=80, height=35, fg_color=theme["button_bg"],
                     text_color=text_color, hover_color=theme["button_hover"],
                     font=main_font, command=self.open_save_folder).pack(side="left")
        # --- Progress Bar Card (Integrated Progress Bar (thick)) ---
        # 9. Integrated Progress Bar (thick)
        prog_card = ctk.CTkFrame(self.viewport, fg_color=card_bg, corner_radius=15, border_width=2, border_color=accent_color)
        prog_card.pack(fill="x", padx=10, pady=(0, 15))

        ctk.CTkLabel(prog_card, textvariable=self.status, font=("Roboto", 14), text_color=theme["text_secondary"]).pack(pady=(15, 5))

        self.progress = ctk.CTkProgressBar(prog_card, height=12, mode="determinate", progress_color=accent_color)
        self.progress.pack(fill="x", padx=20, pady=(5, 20))
        self.progress.set(0)

        # Add some padding at the bottom of the viewport to prevent the floating bar from covering content
        ctk.CTkFrame(self.viewport, height=100, fg_color="transparent").pack()

        # --- Floating Bottom Navigation Bar ---
        # 1. Floating Bottom Navigation Bar (Logs, Settings, Start Download, History, About)
        bottom_bar_container = ctk.CTkFrame(self.root, fg_color="transparent")
        bottom_bar_container.place(relx=0.5, rely=0.98, anchor="s", relwidth=0.9)

        bottom_bar = ctk.CTkFrame(bottom_bar_container, fg_color=surface_bg, corner_radius=20, border_width=2, border_color=accent_color)
        bottom_bar.pack(fill="x", pady=10)

        nav_font = ("Roboto", 14, "bold")

        ctk.CTkButton(bottom_bar, text="📜 Logs", width=80, height=45, fg_color=card_bg,
                     text_color=text_color, hover_color=theme["hover_color"], font=nav_font, command=self.open_log_window).pack(side="left", expand=True, padx=5, pady=5)

        ctk.CTkButton(bottom_bar, text="📥 History", width=80, height=45, fg_color=card_bg,
                     text_color=text_color, hover_color=theme["hover_color"], font=nav_font, command=self.open_history_window).pack(side="left", expand=True, padx=5, pady=5)

        self.pause_btn = ctk.CTkButton(bottom_bar, text="⏸ Pause", width=80, height=45, fg_color=card_bg,
                                       text_color="#F39C12", hover_color=theme["hover_color"], font=nav_font, state="disabled", command=self.toggle_pause)
        self.pause_btn.pack(side="left", expand=True, padx=5, pady=5)

        self.download_btn = ctk.CTkButton(bottom_bar, text="⬇ Start Download", height=50, fg_color=accent_color,
                                         text_color=text_color, hover_color=theme["secondary_accent"],
                                         font=("Roboto", 16, "bold"), corner_radius=15, command=self.start_download)
        self.download_btn.pack(side="left", expand=True, fill="x", padx=10, pady=5)

        self.stop_btn = ctk.CTkButton(bottom_bar, text="⏹ Stop", width=80, height=45, fg_color=card_bg,
                                     text_color="#E74C3C", hover_color=theme["hover_color"], font=nav_font, state="disabled", command=self.stop_download)
        self.stop_btn.pack(side="left", expand=True, padx=5, pady=5)

        ctk.CTkButton(bottom_bar, text="ℹ️ About", width=80, height=45, fg_color=card_bg,
                     text_color=text_color, hover_color=theme["hover_color"], font=nav_font, command=self.open_about_window).pack(side="left", expand=True, padx=5, pady=5)

    def toggle_theme(self):
        """Switch between Aqua Black and Orange White themes with smooth transition."""
        if self.is_downloading:
            messagebox.showwarning("Download in Progress", "Cannot change theme while downloading. Please wait for the download to complete.")
            return

        if self.current_theme == "aqua_black":
            self.current_theme = "orange_white"
        else:
            self.current_theme = "aqua_black"

        detail_names = ("title", "duration", "uploader", "views", "likes", "date")
        detail_text = [getattr(self, f"info_{name}_label").cget("text") for name in detail_names]
        progress = self.progress.get()

        # Clear all widgets and recreate with new theme
        for widget in self.root.winfo_children():
            widget.destroy()

        self.create_widgets()
        self.progress.set(progress)
        for name, value in zip(detail_names, detail_text):
            getattr(self, f"info_{name}_label").configure(text=value)

    def save_download_history(self):
        try:
            save_history(self.history_file, self.download_history)
        except OSError as error:
            self.log(f"⚠️ Failed to save history: {error}")

    def add_to_history(self, filename, file_path):
        """Add a downloaded file to history."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        history_entry = {
            "filename": filename,
            "path": file_path,
            "timestamp": timestamp
        }
        self.download_history.insert(0, history_entry)
        # Keep only last 50 downloads
        self.download_history = self.download_history[:50]
        self.save_download_history()

    def update_path_label(self):
        """Update the path label with breadcrumb display."""
        path = self.path_var.get().rstrip(os.sep)
        if path == os.path.expanduser("~"):
            display_text = "📁 Home"
        elif "Downloads" in path:
            display_text = "📁 Downloads"
        else:
            folder_name = os.path.basename(path) or os.path.basename(os.path.dirname(path))
            display_text = f"📁 {folder_name}"
        self.path_label.configure(text=display_text)

    def open_save_folder(self):
        """Open the save location folder in file explorer."""
        path = self.path_var.get().rstrip(os.sep)
        if not os.path.exists(path):
            messagebox.showwarning("Folder Not Found", f"The folder {path} does not exist.")
            return

        try:
            if platform.system() == 'Windows':
                os.startfile(path)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.Popen(['open', path])
            else:  # Linux
                subprocess.Popen(['xdg-open', path])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open folder: {str(e)}")

    def open_history_window(self):
        """Open a window showing download history."""
        if self.history_window and self.history_window.winfo_exists():
            self.history_window.lift()
            return

        self.history_window = ctk.CTkToplevel(self.root)
        self.history_window.title("📥 Download History")
        self.history_window.geometry("600x450")
        self.history_window.transient(self.root)

        theme = self.themes[self.current_theme]
        self.history_window.configure(fg_color=theme["background"])

        # Title
        title = ctk.CTkLabel(self.history_window, text="📥 Recent Downloads",
                           font=("Roboto", 18, "bold"), text_color=theme["primary_accent"])
        title.pack(pady=15)

        # History list
        history_frame = ctk.CTkScrollableFrame(self.history_window, fg_color="transparent")
        history_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        if not self.download_history:
            no_history = ctk.CTkLabel(history_frame, text="No downloads yet",
                                     font=("Roboto", 14), text_color=theme["text_secondary"])
            no_history.pack(pady=20)
        else:
            for i, entry in enumerate(self.download_history):
                # Create item frame
                item_frame = ctk.CTkFrame(history_frame, fg_color=theme["card_bg"], corner_radius=10)
                item_frame.pack(fill="x", pady=5)

                # Filename and timestamp
                info_text = f"📄 {entry['filename']}\n🕐 {entry['timestamp']}"
                info = ctk.CTkLabel(item_frame, text=info_text, font=("Roboto", 11),
                                   text_color=theme["text_primary"], justify="left")
                info.pack(side="left", fill="x", expand=True, padx=10, pady=8, anchor="w")

                # Open button
                def open_file(path=entry['path']):
                    try:
                        if platform.system() == 'Windows':
                            os.startfile(path)
                        elif platform.system() == 'Darwin':
                            subprocess.Popen(['open', path])
                        else:
                            subprocess.Popen(['xdg-open', path])
                    except Exception as e:
                        messagebox.showerror("Error", f"Failed to open file: {str(e)}")

                ctk.CTkButton(item_frame, text="📂 Open", width=70, height=35,
                            fg_color=theme["button_bg"], text_color=theme["text_primary"],
                            hover_color=theme["button_hover"], font=("Roboto", 10),
                            command=open_file).pack(side="right", padx=10, pady=8)

        # Clear history button
        ctk.CTkButton(self.history_window, text="🗑️ Clear History", width=150, height=40,
                     fg_color="#E74C3C", text_color="white", hover_color="#C0392B",
                     font=("Roboto", 12, "bold"),
                     command=self.clear_download_history).pack(pady=10)

    def clear_download_history(self):
        """Clear all download history."""
        if messagebox.askyesno("Clear History", "Are you sure you want to clear all download history?"):
            self.download_history = []
            self.save_download_history()
            # Refresh the history window
            if self.history_window and self.history_window.winfo_exists():
                self.history_window.destroy()
            self.open_history_window()

    def update_format_radios(self, selected_type):
        for widget in self.format_radio_frame.winfo_children():
            widget.destroy()

        if selected_type == "Audio":
            formats = ["original", "mp3", "m4a", "wav"]
        else:
            formats = ["auto", "mp4", "webm", "mkv"]

        if hasattr(self, "quality_menu") and self.quality_menu.winfo_exists():
            self.quality_menu.configure(state="disabled" if selected_type == "Audio" else "normal")

        if self.format_var.get() not in formats:
            self.format_var.set(formats[0])

        theme = self.themes[self.current_theme]
        text_color = theme["text_primary"]

        for i, fmt in enumerate(formats):
            ctk.CTkRadioButton(self.format_radio_frame, text=fmt.upper(), variable=self.format_var, value=fmt,
                             text_color=text_color, border_color=theme["primary_accent"]).pack(side="left", padx=(0, 15), pady=5)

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
                if not self.is_downloading:
                    self.status.set("✅ URL pasted from clipboard")
        except Exception:
            messagebox.showwarning("Clipboard Empty", "Nothing found in clipboard")

    def clear_url(self):
        self.url_var.set("")
        self.url_entry.focus()
        self.details_request += 1
        self._update_video_info("No video URL provided", "N/A", "N/A", "N/A", "N/A", "N/A")

    def browse_path(self):
        folder = filedialog.askdirectory(initialdir=self.path_var.get())
        if folder:
            self.path_var.set(folder + os.sep)
            self.update_path_label()

    def fetch_video_details(self):
        url = self.url_var.get().strip()
        if not url or url == self.url_placeholder:
            messagebox.showwarning("Missing URL", "Please enter a valid YouTube URL first")
            return

        # Validate URL format
        if not is_youtube_url(url):
            messagebox.showwarning("Invalid URL", "Please enter a valid YouTube URL")
            return

        self.details_request += 1
        request = self.details_request
        self.info_title_label.configure(text="🔍 Fetching video info...")
        self.log(f"📍 Fetching details for: {url[:50]}...")

        def fetch():
            try:
                details = fetch_details(url)
                self.post_ui(apply_result, self._update_video_info, **details)
                self.post_ui(self.log, "✅ Video details fetched successfully")
            except Exception as error:
                self.post_ui(self.log, f"❌ Could not fetch details: {error}")
                self.post_ui(apply_result, self._show_info_error, describe_download_error(error))

        def apply_result(callback, *args, **kwargs):
            if request == self.details_request and url == self.url_var.get().strip():
                callback(*args, **kwargs)

        threading.Thread(target=fetch, daemon=True).start()

    def _update_video_info(self, title, duration, uploader, views, likes, date):
        """Update the video information labels with fetched data."""
        self.info_title_label.configure(text=f"🎬 {title}")
        self.info_duration_label.configure(text=duration)
        self.info_uploader_label.configure(text=uploader)
        self.info_views_label.configure(text=views)
        self.info_likes_label.configure(text=likes)
        self.info_date_label.configure(text=date)

    def _show_info_error(self, error_msg):
        """Display error message in the video information section."""
        self.info_title_label.configure(text=f"❌ {error_msg}")
        self.info_duration_label.configure(text="N/A")
        self.info_uploader_label.configure(text="N/A")
        self.info_views_label.configure(text="N/A")
        self.info_likes_label.configure(text="N/A")
        self.info_date_label.configure(text="N/A")

    def copy_url_to_clipboard(self):
        """Copy the current video URL to clipboard."""
        url = self.url_var.get().strip()
        if url == self.url_placeholder or not url:
            messagebox.showwarning("No URL", "Please enter a YouTube URL first")
            return

        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(url)
            if not self.is_downloading:
                self.status.set("✅ URL copied to clipboard!")
            self.log("📋 URL copied to clipboard")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy to clipboard: {str(e)}")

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
        if self.is_downloading:
            return
        url = self.url_var.get().strip()
        if not is_youtube_url(url):
            messagebox.showwarning("Invalid URL", "Please enter a valid YouTube URL.")
            return

        path = os.path.abspath(os.path.expanduser(self.path_var.get()))
        try:
            options = build_download_options(
                path, self.file_name_var.get().strip(), self.download_type.get() == "Playlist",
                self.format_type_var.get(), self.format_var.get(), self.quality_var.get(),
                self.sub_var.get(),
            )
        except ValueError as error:
            messagebox.showwarning("Invalid filename", str(error))
            return

        self.is_downloading = True
        self.stop_download_flag.clear()
        self.pause_download_flag.clear()
        self.download_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.pause_btn.configure(state="normal", text="⏸️ Pause")
        self._show_progress("Connecting…")
        self.log(f"Starting download: {url}")
        threading.Thread(target=self.download, args=(url, path, options), daemon=True).start()

    def stop_download(self):
        self.stop_download_flag.set()
        self.pause_btn.configure(state="disabled")
        self.stop_btn.configure(state="disabled")
        self.progress.stop()
        self.status.set("🛑 Stopping…")

    def toggle_pause(self):
        if self.pause_download_flag.is_set():
            self.pause_download_flag.clear()
            self.pause_btn.configure(text="⏸️ Pause")
            self._show_progress("Resuming…")
        else:
            self.pause_download_flag.set()
            self.progress.stop()
            self.status.set("⏸️ Paused")
            self.pause_btn.configure(text="▶️ Resume")

    def download(self, url, path, options):
        def report_progress(status, fraction=None):
            self.post_ui(self._show_progress, status, fraction)

        def report_file(saved_path):
            self.post_ui(self.add_to_history, os.path.basename(saved_path), saved_path)
            self.post_ui(self.log, f"✅ Saved: {saved_path}")

        try:
            download(url, path, options, stop=self.stop_download_flag, pause=self.pause_download_flag,
                     report_progress=report_progress, report_file=report_file, max_retries=self.max_retries)
        except DownloadStopped:
            self.post_ui(self._finish_download, "stopped")
        except Exception as error:
            self.post_ui(self.log, f"❌ Download error: {error}")
            message = str(error) if isinstance(error, ValueError) else describe_download_error(error)
            self.post_ui(self._finish_download, "failed", message)
        else:
            self.post_ui(self._finish_download, "complete")

    def _show_progress(self, status, fraction=None):
        if self.stop_download_flag.is_set() or self.pause_download_flag.is_set():
            return
        self.status.set(status)
        if fraction is None:
            self.progress.configure(mode="indeterminate")
            self.progress.start()
        else:
            self.progress.stop()
            self.progress.configure(mode="determinate")
            self.progress.set(fraction)

    def _finish_download(self, outcome, error=None):
        if self.stop_download_flag.is_set():
            outcome = "stopped"
        self.is_downloading = False
        self.progress.stop()
        self.progress.configure(mode="determinate")
        self.progress.set(1 if outcome == "complete" else 0)
        self.download_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.pause_btn.configure(state="disabled", text="⏸️ Pause")

        if outcome == "complete":
            self.status.set("✅ Download Complete!")
            messagebox.showinfo("Success", "Download finished successfully!")
        elif outcome == "stopped":
            self.status.set("🛑 Download Stopped")
        else:
            self.status.set("❌ Download Failed")
            messagebox.showerror("Download Error", error)
