@echo off
title 🎬 YouTube Downloader - Launching...
setlocal enabledelayedexpansion

:: Change to script directory
cd /d "%~dp0"

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ❌ ERROR: Python is not installed or not in PATH
    echo.
    echo 📥 Please install Python 3.10 or higher from: https://www.python.org/downloads/
    echo 🔧 During installation, make sure to check "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

:: Display Python version
echo 🐍 Found Python:
python --version
echo.

:: Check if virtual environment exists, if not create it
if not exist ".venv\" (
    echo 📦 Creating virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo ❌ Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo ✅ Virtual environment created.
)

:: Activate virtual environment
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ Failed to activate virtual environment.
    pause
    exit /b 1
)

:: Upgrade pip silently
python -m pip install --upgrade pip -q >nul 2>&1

:: Check and install yt-dlp
python -c "import yt_dlp" >nul 2>&1
if errorlevel 1 (
    echo 📥 Installing yt-dlp...
    pip install yt-dlp -q
)

:: Check and install customtkinter
python -c "import customtkinter" >nul 2>&1
if errorlevel 1 (
    echo 📥 Installing customtkinter...
    pip install customtkinter -q
)

:: Check and install Pillow
python -c "import PIL" >nul 2>&1
if errorlevel 1 (
    echo 📥 Installing Pillow...
    pip install Pillow -q
)

:: Check and install FFmpeg
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo 📥 Installing FFmpeg (required for audio/video conversion)...

    :: Try winget first (Windows 10/11)
    winget install ffmpeg -q >nul 2>&1
    if errorlevel 1 (
        :: If winget fails, try chocolatey
        choco install ffmpeg -y -q >nul 2>&1
        if errorlevel 1 (
            echo.
            echo ⚠️  FFmpeg could not be installed automatically.
            echo.
            echo 📥 Please install FFmpeg manually:
            echo 🌐 Option 1: https://ffmpeg.org/download.html
            echo 🌐 Option 2: winget install ffmpeg
            echo 🌐 Option 3: choco install ffmpeg
            echo.
            echo After installation, please restart this script.
            pause
            exit /b 1
        )
    )
    echo ✅ FFmpeg installed successfully.
) else (
    echo ✅ FFmpeg already installed.
)

echo.
echo ✅ All dependencies ready!
echo 🚀 Launching YouTube Downloader...
echo.

:: Keep startup errors visible when launched by double-clicking.
".venv\Scripts\python.exe" Main.py
if errorlevel 1 (
    pause
    exit /b 1
)

exit /b 0
