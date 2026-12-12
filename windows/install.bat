@echo off
setlocal
set "ROOT=%~dp0.."
set "PYTHON=%ROOT%\.venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
    if errorlevel 1 (
        echo Install Python 3.10 or later from https://www.python.org/downloads/ and add it to PATH.
        goto failed
    )
    python -m venv "%ROOT%\.venv" || goto failed
)
"%PYTHON%" -m pip install -r "%ROOT%\app\requirements.txt" || goto failed

where ffmpeg >nul 2>&1
if errorlevel 1 goto install_ffmpeg
where ffprobe >nul 2>&1
if not errorlevel 1 goto ready

:install_ffmpeg
where winget >nul 2>&1
if errorlevel 1 (
    echo Install FFmpeg and FFprobe from https://ffmpeg.org/download.html and add them to PATH.
    goto failed
)
winget install --id Gyan.FFmpeg --exact || goto failed
echo If FFmpeg is not found when downloading, reopen your terminal or sign out and back in to refresh PATH.

:ready
echo Setup complete. Run windows\run.bat to open the app.
pause
exit /b 0

:failed
echo Setup did not complete. See the message above.
pause
exit /b 1
