#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)

if ! command -v python3 >/dev/null || ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' ||
   ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
    if ! command -v brew >/dev/null; then
        echo "Install Homebrew from https://brew.sh/ and add it to PATH, or install Python 3.10+, FFmpeg and FFprobe manually." >&2
        exit 1
    fi
    if ! command -v python3 >/dev/null || ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
        brew install python
        export PATH="$(brew --prefix python)/bin:$PATH"
    fi
    if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
        brew install ffmpeg
        export PATH="$(brew --prefix ffmpeg)/bin:$PATH"
    fi
fi

if [[ ! -x "$root/.venv/bin/python" ]]; then
    python3 -m venv "$root/.venv"
fi
"$root/.venv/bin/python" -m pip install -r "$root/app/requirements.txt"
echo "Setup complete. Run mac/run.sh to open the app."
