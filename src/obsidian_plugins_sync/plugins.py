"""Read installed plugins and pick the newest copy of each."""

import json
import re
from dataclasses import dataclass
from pathlib import Path

from obsidian_plugins_sync.app_logger import AppLogger
from obsidian_plugins_sync.constants import MANIFEST_FILE
from obsidian_plugins_sync.vaults import plugins_dir


@dataclass(frozen=True)
class PluginInfo:
    plugin_id: str
    path: Path
    version: str

    @property
    def version_key(self) -> tuple[int, ...]:
        return parse_version(self.version)


def parse_version(version: str) -> tuple[int, ...]:
    """'1.10.0-beta' -> (1, 10, 0); pre-release suffixes are ignored."""
    core = version.strip().split("-", 1)[0].split("+", 1)[0]
    parts = [int(m.group()) if (m := re.match(r"\d+", p)) else 0 for p in core.split(".")]
    return tuple(parts) or (0,)


def read_plugins(vault: Path) -> dict[str, PluginInfo]:
    """Plugins of one vault keyed by folder name (Obsidian loads plugins by folder)."""
    result: dict[str, PluginInfo] = {}
    root = plugins_dir(vault)
    if not root.is_dir():
        return result
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        try:
            manifest = json.loads((folder / MANIFEST_FILE).read_text(encoding="utf-8"))
            version = str(manifest["version"])
        except (OSError, ValueError, KeyError, TypeError) as exc:
            AppLogger.warning(f"skip {folder}: unreadable {MANIFEST_FILE} ({exc})")
            continue
        result[folder.name] = PluginInfo(folder.name, folder, version)
    return result


def pick_sources(vaults: list[Path]) -> dict[str, PluginInfo]:
    """Newest copy of every plugin across all vaults; first vault wins a tie."""
    best: dict[str, PluginInfo] = {}
    for vault in vaults:
        for plugin_id, info in read_plugins(vault).items():
            current = best.get(plugin_id)
            if current is None or info.version_key > current.version_key:
                best[plugin_id] = info
    return best
