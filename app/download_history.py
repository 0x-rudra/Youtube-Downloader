"""Read and write the existing download-history file."""

import json


def load_history(path):
    try:
        with open(path, encoding="utf-8") as file:
            history = json.load(file)
    except (OSError, ValueError):
        return []

    if not isinstance(history, list):
        return []

    return [entry for entry in history if isinstance(entry, dict)]


def save_history(path, history):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)
