#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)

if ! command -v python3 >/dev/null || ! python3 -c 'import ensurepip' >/dev/null 2>&1 ||
   ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
    if command -v apt-get >/dev/null; then
        sudo apt-get update
        sudo apt-get install python3 python3-venv ffmpeg libxcb-cursor0
    elif command -v pacman >/dev/null; then
        sudo pacman -S --needed python ffmpeg
    elif command -v dnf >/dev/null; then
        sudo dnf install python3 ffmpeg-free
    else
        echo "Install Python 3.10+, venv support, FFmpeg and FFprobe with your package manager, then retry." >&2
        exit 1
    fi
fi

if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
    echo "Python 3.10 or later is required." >&2
    exit 1
fi
if [[ ! -x "$root/.venv/bin/python" ]]; then
    if ! python3 -m venv "$root/.venv"; then
        echo "Could not create the virtual environment. On Debian/Ubuntu, install python3-venv and retry." >&2
        exit 1
    fi
fi
"$root/.venv/bin/python" -m pip install -r "$root/app/requirements.txt"
echo "Setup complete. Run linux/run.sh to open the app."
