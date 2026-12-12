"""Desktop launcher. Run with: python Main.py."""

import sys


def main():
    try:
        import tkinter
    except ImportError as error:
        print(f"Cannot start the GUI: Tk is unavailable ({error}).\n"
              "Install tk on Arch/CachyOS (sudo pacman -S tk), python3-tk on "
              "Ubuntu/Debian, or reinstall Windows Python with Tcl/Tk support.",
              file=sys.stderr)
        return 1

    try:
        import customtkinter as ctk
        from downloader_ui import VideoDownloader
    except ModuleNotFoundError as error:
        print(f"Cannot start the GUI: {error}.\n"
              "Install dependencies with: python -m pip install -r requirements.txt",
              file=sys.stderr)
        return 1

    ctk.set_appearance_mode("Light")
    try:
        root = ctk.CTk()
    except tkinter.TclError as error:
        print(f"Cannot open the desktop window: {error}", file=sys.stderr)
        return 1
    VideoDownloader(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
