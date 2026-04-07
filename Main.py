import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import threading
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError, ExtractorError
import re
import time
import json
import subprocess
import platform
from datetime import datetime

# Set theme and appearance
ctk.set_appearance_mode("Light")  # Use Light mode for clean start

# Define custom theme configurations
THEMES = {
    "aqua_black": {
        "primary_accent": "#00BCD4",      # Bright Aqua
        "secondary_accent": "#0097A7",    # Dark Aqua
        "background": "#0A0E27",          # Very Dark Blue-Black
        "card_bg": "#111B2E",              # Dark Blue-Black Card
        "surface_bg": "#1A2A3F",           # Dark Blue Surface
        "text_primary": "#E0F7FA",         # Light Cyan White
        "text_secondary": "#80DEEA",      # Lighter Aqua Gray
        "hover_color": "#26C6DA",          # Medium Aqua Hover
        "entry_bg": "#0F1D2D",             # Dark Entry
        "entry_border": "#00BCD4",         # Aqua Border
        "button_bg": "#00BCD4",            # Aqua Button
        "button_hover": "#26C6DA"          # Lighter Aqua Hover
    },
    "orange_white": {
        "primary_accent": "#FF9100",      # Orange
        "secondary_accent": "#F57C00",    # Dark Orange
        "background": "#FFFFFF",          # White
        "card_bg": "#FFF3E0",              # Light Orange
        "surface_bg": "#F5F5F5",           # Light Gray
        "text_primary": "#000000",         # Black
        "text_secondary": "#424242",      # Dark Gray
        "hover_color": "#FFB74D",          # Light Orange Hover
        "entry_bg": "#FFFFFF",             # White Entry
        "entry_border": "#FF9100",         # Orange Border
        "button_bg": "#FF9100",            # Orange Button
        "button_hover": "#F57C00"          # Dark Orange Hover
    }
}

class VideoDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("▶️ YouTube Video Downloader")
        self.root.geometry("1100x850")
        self.root.minsize(900, 600)

        self.stop_download_flag = threading.Event()
        self.pause_download_flag = threading.Event()
        self.download_thread = None
        self.is_downloading = False
        self.log_window = None
        self.about_window = None
        self.retry_count = 0
        self.max_retries = 3

        # Theme management
        self.current_theme = "aqua_black"
        self.themes = THEMES

        # Download history management
        self.history_file = os.path.join(os.path.expanduser("~"), ".youtube_downloader_history.json")
        self.download_history = self.load_download_history()
        self.history_window = None

        # Store current URL for clipboard
        self.current_url = ""

        self.url_placeholder = "🔗 Paste YouTube URL here..."

        self.create_widgets()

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

        self.url_var = ctk.StringVar(value=self.url_placeholder)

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
        self.download_type = ctk.StringVar(value="Video")
        ctk.CTkOptionMenu(r1, variable=self.download_type, values=["Video", "Playlist"], width=120,
                         fg_color=theme["button_bg"], button_color=accent_color, text_color=text_color).pack(side="left", padx=(0, 20))

        ctk.CTkLabel(r1, text="Media Format:", width=100, anchor="w", font=main_font, text_color=text_color).pack(side="left")
        self.format_type_var = ctk.StringVar(value="Video")
        ctk.CTkOptionMenu(r1, variable=self.format_type_var, values=["Video", "Audio"], width=120,
                         fg_color=theme["button_bg"], button_color=accent_color, text_color=text_color, command=self.update_format_radios).pack(side="left", padx=(0, 10))

        self.format_var = ctk.StringVar(value="mp4")
        self.format_radio_frame = ctk.CTkFrame(r1, fg_color=card_bg)
        self.format_radio_frame.pack(side="left", fill="x", expand=True)
        self.update_format_radios(self.format_type_var.get())

        # Row 2: Quality
        # 4. Segmented Quality Selector (CTkSegmentedButton)
        r2 = ctk.CTkFrame(settings_grid, fg_color=card_bg)
        r2.pack(fill="x", pady=15)

        ctk.CTkLabel(r2, text="Video Quality:", width=120, anchor="w", font=main_font, text_color=text_color).pack(side="left")
        self.quality_var = ctk.StringVar(value="720p")
        segmented_qualities = ["360p", "480p", "720p", "1080p", "2k", "best"]
        quality_seg = ctk.CTkSegmentedButton(r2, variable=self.quality_var, values=segmented_qualities, font=main_font,
                                            selected_color=accent_color, selected_hover_color=theme["secondary_accent"],
                                            text_color=text_color, unselected_color=surface_bg, unselected_hover_color=card_bg)
        quality_seg.pack(side="left", fill="x", expand=True)

        # Row 3: Name & Subtitles
        r3 = ctk.CTkFrame(settings_grid, fg_color=card_bg)
        r3.pack(fill="x", pady=5)

        ctk.CTkLabel(r3, text="Custom Name:", width=120, anchor="w", font=main_font, text_color=text_color).pack(side="left")
        self.file_name_var = ctk.StringVar()
        ctk.CTkEntry(r3, textvariable=self.file_name_var, height=35, fg_color=theme["entry_bg"],
                    text_color=text_color, border_width=1, border_color=accent_color).pack(side="left", fill="x", expand=True, padx=(0, 20))

        self.sub_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(r3, text="Download Subtitles", variable=self.sub_var, progress_color=accent_color,
                     text_color=text_color, font=main_font).pack(side="left")

        # Row 4: Path
        r4 = ctk.CTkFrame(settings_grid, fg_color=card_bg)
        r4.pack(fill="x", pady=15)

        ctk.CTkLabel(r4, text="Save Location:", width=120, anchor="w", font=main_font, text_color=text_color).pack(side="left")
        self.path_var = ctk.StringVar(value=os.path.expanduser("~/Downloads/"))

        # Path display with breadcrumb
        self.path_display_frame = ctk.CTkFrame(r4, fg_color="transparent")
        self.path_display_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.path_label = ctk.CTkLabel(self.path_display_frame, text="📁 Downloads", font=("Roboto", 12), text_color=accent_color)
        self.path_label.pack(side="left", fill="x", expand=True)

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

        self.status = ctk.StringVar(value="Ready to Download")
        ctk.CTkLabel(prog_card, textvariable=self.status, font=("Roboto", 14), text_color=theme["text_secondary"]).pack(pady=(15, 5))

        self.progress = ctk.CTkProgressBar(prog_card, height=12, mode="indeterminate", progress_color=accent_color)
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

        # Clear all widgets and recreate with new theme
        for widget in self.root.winfo_children():
            widget.destroy()

        self.create_widgets()

    def load_download_history(self):
        """Load download history from JSON file."""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def save_download_history(self):
        """Save download history to JSON file."""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.download_history, f, indent=2)
        except Exception as e:
            self.log(f"⚠️ Failed to save history: {str(e)}")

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
            self.format_var.set("mp3")
            formats = ["mp3", "m4a", "wav"]
        else:
            self.format_var.set("mp4")
            formats = ["mp4", "webm", "mkv"]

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
                self.status.set("✅ URL pasted from clipboard")
        except Exception:
            messagebox.showwarning("Clipboard Empty", "Nothing found in clipboard")

    def clear_url(self):
        self.url_var.set("")
        self.url_entry.focus()

    def browse_path(self):
        folder = filedialog.askdirectory(initialdir=self.path_var.get())
        if folder:
            self.path_var.set(folder + os.sep)
            self.update_path_label()

    def _handle_ytdlp_error(self, error):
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

    def fetch_video_details(self):
        url = self.url_var.get().strip()
        if not url or url == self.url_placeholder:
            messagebox.showwarning("Missing URL", "Please enter a valid YouTube URL first")
            return

        # Validate URL format
        if "youtube.com" not in url and "youtu.be" not in url:
            messagebox.showwarning("Invalid URL", "Please enter a valid YouTube URL")
            return

        self.status.set("🔍 Fetching video info...")
        self.log(f"📍 Fetching details for: {url[:50]}...")

        def fetch():
            try:
                ydl_opts = {
                    'quiet': True,
                    'no_warnings': True,
                    'skip_download': True,
                    'extract_flat': False,
                    'socket_timeout': 30
                }

                with YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)

                    if 'entries' in info:
                        title = info.get('title', 'Unknown Playlist')
                        count = len([e for e in info.get('entries', []) if e])
                        self.root.after(0, lambda: self._update_video_info(
                            title=f"📁 Playlist: {title}",
                            duration=f"{count} videos",
                            uploader="Playlist",
                            views="",
                            likes="N/A",
                            date="N/A",
                            url=url,
                            is_playlist=True
                        ))
                    else:
                        title = info.get('title', 'Unknown Title')
                        duration = info.get('duration', 0)
                        uploader = info.get('uploader', 'Unknown')
                        view_count = info.get('view_count', 'Unknown')
                        like_count = info.get('like_count', 'N/A')
                        upload_date = info.get('upload_date', 'N/A')

                        mins, secs = divmod(duration or 0, 60)
                        duration_str = f"{mins}m {secs}s" if mins > 0 else f"{secs}s"

                        if isinstance(view_count, int):
                            views_str = f"{view_count:,} views"
                        else:
                            views_str = str(view_count)

                        # Format likes count
                        if isinstance(like_count, int):
                            likes_str = f"{like_count:,} likes"
                        else:
                            likes_str = "N/A"

                        # Format upload date from YYYYMMDD to readable format
                        if upload_date != 'N/A' and len(str(upload_date)) == 8:
                            try:
                                date_obj = datetime.strptime(str(upload_date), '%Y%m%d')
                                date_str = date_obj.strftime('%b %d, %Y')
                            except Exception:
                                date_str = "N/A"
                        else:
                            date_str = "N/A"

                        self.root.after(0, lambda: self._update_video_info(
                            title=title,
                            duration=duration_str,
                            uploader=uploader,
                            views=views_str,
                            likes=likes_str,
                            date=date_str,
                            url=url,
                            is_playlist=False
                        ))

                    self.root.after(0, lambda: self.status.set("✅ Details loaded"))
                    self.log("✅ Video details fetched successfully")
            except DownloadError as e:
                error_msg = self._handle_ytdlp_error(e)
                self.log(f"❌ Download Error: {str(e)}")
                self.root.after(0, lambda: self.status.set("❌ Failed to fetch info"))
                self.root.after(0, lambda msg=error_msg: self._show_info_error(msg))
            except ExtractorError as e:
                error_msg = self._handle_ytdlp_error(e)
                self.log(f"❌ Extractor Error: {str(e)}")
                self.root.after(0, lambda: self.status.set("❌ Extraction failed"))
                self.root.after(0, lambda msg=error_msg: self._show_info_error(msg))
            except Exception as e:
                error_msg = self._handle_ytdlp_error(e)
                self.log(f"❌ Unexpected Error: {str(e)}")
                self.root.after(0, lambda: self.status.set("❌ Failed to fetch info"))
                self.root.after(0, lambda msg=error_msg: self._show_info_error(msg))

        threading.Thread(target=fetch, daemon=True).start()

    def _update_video_info(self, title, duration, uploader, views, likes, date, url, is_playlist=False):
        """Update the video information labels with fetched data."""
        self.info_title_label.configure(text=f"🎬 {title}")
        self.info_duration_label.configure(text=duration)
        self.info_uploader_label.configure(text=uploader)
        self.info_views_label.configure(text=views)
        self.info_likes_label.configure(text=likes)
        self.info_date_label.configure(text=date)
        self.current_url = url  # Store for copy functionality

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
            self.root.update()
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
        url = self.url_var.get().strip()
        if not url or url == self.url_placeholder:
            messagebox.showwarning("Missing URL", "Please enter a valid YouTube URL")
            return

        self.is_downloading = True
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
        self.retry_count = 0
        self._download_with_retry(url)

    def _download_with_retry(self, url):
        try:
            # Validate path
            path = self.path_var.get().rstrip(os.sep) + os.sep

            # Check if path is writable
            try:
                os.makedirs(path, exist_ok=True)
                test_file = os.path.join(path, '.write_test')
                with open(test_file, 'w') as f:
                    f.write('test')
                os.remove(test_file)
            except PermissionError:
                self.log("❌ ERROR: No write permission for the selected path")
                self.root.after(0, lambda: self._on_download_error("No write permission for the selected download path."))
                return
            except Exception as e:
                error_str = str(e)
                self.log(f"❌ ERROR: Cannot write to path - {error_str}")
                self.root.after(0, lambda msg=error_str: self._on_download_error(f"Cannot write to path: {msg}"))
                return

            file_name = self.file_name_var.get().strip()
            outtmpl = f'{path}{file_name}.%(ext)s' if file_name else f'{path}%(title)s.%(ext)s'

            opts = {
                'outtmpl': outtmpl,
                'progress_hooks': [self.progress_hook],
                'noplaylist': self.download_type.get() != "Playlist",
                'extract_flat': False,
                'quiet': False,
                'socket_timeout': 30,
                'http_headers': {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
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
            self.log(f"🔗 URL: {url}")

            with YoutubeDL(opts) as ydl:
                if self.stop_download_flag.is_set():
                    self.root.after(0, self._on_download_stopped)
                    return
                ydl.download([url])

            if self.stop_download_flag.is_set():
                self.root.after(0, self._on_download_stopped)
            else:
                self.root.after(0, self._on_download_complete)

        except DownloadError as e:
            error_msg = self._handle_ytdlp_error(e)
            self.log(f"❌ Download Error: {str(e)}")

            # Retry logic for network errors
            if "timeout" in str(e).lower() or "connection" in str(e).lower():
                if self.retry_count < self.max_retries:
                    self.retry_count += 1
                    self.log(f"🔄 Retrying... (Attempt {self.retry_count}/{self.max_retries})")
                    self.root.after(0, lambda: self.status.set(f"🔄 Retrying... {self.retry_count}/{self.max_retries}"))
                    time.sleep(2)  # Wait before retry
                    self._download_with_retry(url)
                    return

            self.root.after(0, lambda: self._on_download_error(error_msg))
        except ExtractorError as e:
            error_msg = self._handle_ytdlp_error(e)
            self.log(f"❌ Extractor Error: {str(e)}")
            self.root.after(0, lambda: self._on_download_error(error_msg))
        except FileNotFoundError as e:
            error_msg = "❌ File or directory not found. Check your save path."
            self.log(f"❌ File Error: {str(e)}")
            self.root.after(0, lambda: self._on_download_error(error_msg))
        except Exception as e:
            error_msg = self._handle_ytdlp_error(e)
            self.log(f"❌ Unexpected Error: {str(e)}")
            self.root.after(0, lambda: self._on_download_error(error_msg))

    def _reset_buttons(self):
        self.is_downloading = False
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
                file_path = d.get('filename', '')
                self.log(f"✅ Downloaded: {filename}")

                # Add to download history
                if file_path and os.path.exists(file_path):
                    self.add_to_history(filename, file_path)

                self.root.after(0, lambda: self.status.set("🔄 Processing file..."))

        except Exception as e:
            self.log(f"⚠️ Progress update error: {e}")
            raise

if __name__ == "__main__":
    app_root = ctk.CTk()
    app = VideoDownloader(app_root)
    app_root.mainloop()
