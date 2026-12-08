"""Read and write the small JSON files inside a vault's .obsidian folder."""

import json
from pathlib import Path

from obsidian_plugins_sync.app_logger import AppLogger


class UnreadableJsonError(Exception):
    """The file exists but is not valid JSON; callers must leave it untouched."""


def read_json(path: Path) -> object | None:
    """Parsed content, or None when the file does not exist."""
    if not path.exists():
        return None
    try:
        result: object = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        AppLogger.warning(f"{path} unreadable ({exc}); left untouched")
        raise UnreadableJsonError(str(path)) from exc
    return result


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")
