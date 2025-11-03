@echo off
title Launching YouTube Downloader

:: Optional: Confirm Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.10+ first.
    pause
    exit /b
)

:: Optional: Confirm yt-dlp is installed
python -c "import yt_dlp" 2>nul
if errorlevel 1 (
    echo ❌ Missing dependency: yt-dlp
    echo Installing yt-dlp now...
    pip install yt-dlp
)

:: Run your GUI script silently (no console)
start "" pythonw Main.py
