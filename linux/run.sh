#!/usr/bin/env bash
set -euo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(dirname -- "$script_dir")
python="$root/.venv/bin/python"

if [[ ! -x "$python" ]]; then
    echo "Run ${script_dir##*/}/install.sh first." >&2
    exit 1
fi

exec "$python" "$root/app/Main.py" "$@"
