"""Plan and apply plugin copies between vaults."""

import shutil
from dataclasses import dataclass
from pathlib import Path

from obsidian_plugins_sync.app_logger import AppLogger
from obsidian_plugins_sync.constants import COMMUNITY_PLUGINS_FILE, EXCLUDED_FILES, OBSIDIAN_DIR
from obsidian_plugins_sync.json_file import UnreadableJsonError, read_json, write_json
from obsidian_plugins_sync.plugins import PluginInfo, pick_sources, read_plugins
from obsidian_plugins_sync.vaults import plugins_dir


@dataclass(frozen=True)
class Action:
    target_vault: Path
    source: PluginInfo
    old_version: str | None

    @property
    def is_new(self) -> bool:
        return self.old_version is None

    def describe(self) -> str:
        change = "add" if self.is_new else f"update {self.old_version} ->"
        return f"{self.target_vault.name}: {change} {self.source.plugin_id} {self.source.version}"


def plan_sync(vaults: list[Path], excluded_ids: frozenset[str]) -> list[Action]:
    sources = pick_sources(vaults)
    actions: list[Action] = []
    for vault in vaults:
        installed = read_plugins(vault)
        for plugin_id, source in sorted(sources.items()):
            if plugin_id in excluded_ids:
                continue
            current = installed.get(plugin_id)
            if current is None or current.version_key < source.version_key:
                actions.append(Action(vault, source, current.version if current else None))
    return actions


def apply_action(action: Action) -> None:
    target = plugins_dir(action.target_vault) / action.source.plugin_id
    _copy_tree(action.source.path, target)
    if action.is_new:
        _enable(action.target_vault, action.source.plugin_id)


def _copy_tree(source: Path, target: Path) -> None:
    """Copy files over the target; never delete target files, never copy settings."""
    for file in source.rglob("*"):
        if not file.is_file() or file.relative_to(source).as_posix() in EXCLUDED_FILES:
            continue
        dest = target / file.relative_to(source)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file, dest)


def _enable(vault: Path, plugin_id: str) -> None:
    path = vault / OBSIDIAN_DIR / COMMUNITY_PLUGINS_FILE
    try:
        loaded = read_json(path)
    except UnreadableJsonError:
        AppLogger.warning(f"not enabling {plugin_id} in {vault.name}")
        return
    enabled = [] if loaded is None else loaded
    if not isinstance(enabled, list):
        AppLogger.warning(f"{path} is not a list; not enabling {plugin_id}")
        return
    if plugin_id not in enabled:
        enabled.append(plugin_id)
        write_json(path, enabled)
