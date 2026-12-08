"""Builders for fake vaults used by unit and integration tests."""

import json
from pathlib import Path

from obsidian_plugins_sync.constants import (
    COMMUNITY_PLUGINS_FILE,
    DATA_FILE,
    MANIFEST_FILE,
    OBSIDIAN_DIR,
)
from obsidian_plugins_sync.hotkeys import hotkeys_path
from obsidian_plugins_sync.vaults import plugins_dir


def make_vault(root: Path, name: str) -> Path:
    vault = root / name
    plugins_dir(vault).mkdir(parents=True)
    return vault


def plugin_folder(vault: Path, plugin_id: str) -> Path:
    return plugins_dir(vault) / plugin_id


def community_file(vault: Path) -> Path:
    return vault / OBSIDIAN_DIR / COMMUNITY_PLUGINS_FILE


def add_plugin(vault: Path, plugin_id: str, version: str, data: str | None = None) -> Path:
    folder = plugin_folder(vault, plugin_id)
    folder.mkdir(parents=True)
    manifest = {"id": plugin_id, "version": version}
    (folder / MANIFEST_FILE).write_text(json.dumps(manifest), encoding="utf-8")
    (folder / "main.js").write_text(f"// {plugin_id} {version}", encoding="utf-8")
    if data is not None:
        (folder / DATA_FILE).write_text(data, encoding="utf-8")
    return folder


def enabled_ids(vault: Path) -> list[str]:
    result: list[str] = json.loads(community_file(vault).read_text(encoding="utf-8"))
    return result


def hotkeys_file(vault: Path) -> Path:
    return hotkeys_path(vault)


def hotkey(key: str, *modifiers: str) -> list[dict[str, object]]:
    return [{"modifiers": list(modifiers), "key": key}]


def write_hotkeys(vault: Path, hotkeys: dict[str, object]) -> None:
    hotkeys_file(vault).write_text(json.dumps(hotkeys), encoding="utf-8")


def read_hotkeys(vault: Path) -> dict[str, object]:
    result: dict[str, object] = json.loads(hotkeys_file(vault).read_text(encoding="utf-8"))
    return result
