"""Merge custom hotkeys (.obsidian/hotkeys.json) across vaults: add missing, never replace."""

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from obsidian_plugins_sync.app_logger import AppLogger
from obsidian_plugins_sync.constants import HOTKEYS_FILE, OBSIDIAN_DIR
from obsidian_plugins_sync.json_file import UnreadableJsonError, read_json, write_json

Hotkeys = dict[str, object]
Combo = tuple[tuple[str, ...], str]


@dataclass(frozen=True)
class HotkeyAction:
    target_vault: Path
    command_id: str
    bindings: object

    def describe(self) -> str:
        return f"{self.target_vault.name}: hotkey {self.command_id}"


def hotkeys_path(vault: Path) -> Path:
    return vault / OBSIDIAN_DIR / HOTKEYS_FILE


def _read(vault: Path) -> Hotkeys | None:
    """Vault hotkeys ({} when absent); None when the file must be left alone."""
    try:
        loaded = read_json(hotkeys_path(vault))
    except UnreadableJsonError:
        return None
    if loaded is None:
        return {}
    if not isinstance(loaded, dict):
        AppLogger.warning(f"{hotkeys_path(vault)} is not an object; left untouched")
        return None
    return loaded


def _combos(bindings: object) -> set[Combo]:
    # shortcut: "Mod" and "Ctrl" count as different keys; Obsidian maps Mod per OS.
    if not isinstance(bindings, list):
        return set()
    return {
        (tuple(sorted(b.get("modifiers", []))), str(b.get("key", "")))
        for b in bindings
        if isinstance(b, dict)
    }


def _plugin_id(command_id: str) -> str:
    return command_id.split(":", 1)[0]


def plan_hotkeys(vaults: list[Path], excluded_ids: frozenset[str]) -> list[HotkeyAction]:
    per_vault = {vault: _read(vault) for vault in vaults}
    sources: Hotkeys = {}
    for vault, hotkeys in per_vault.items():
        for command_id, bindings in (hotkeys or {}).items():
            if command_id not in sources:
                sources[command_id] = bindings
            elif _combos(sources[command_id]) != _combos(bindings):
                AppLogger.warning(f"{vault.name}: own binding for {command_id} kept")

    actions: list[HotkeyAction] = []
    for vault, hotkeys in per_vault.items():
        if hotkeys is None:
            continue
        used = set().union(*(_combos(b) for b in hotkeys.values()))
        for command_id, bindings in sorted(sources.items()):
            if command_id in hotkeys or _plugin_id(command_id) in excluded_ids:
                continue
            if _combos(bindings) & used:
                AppLogger.warning(f"{vault.name}: {command_id} skipped, key already in use")
                continue
            used |= _combos(bindings)
            actions.append(HotkeyAction(vault, command_id, bindings))
    return actions


def apply_hotkeys(actions: list[HotkeyAction]) -> None:
    by_vault: dict[Path, list[HotkeyAction]] = defaultdict(list)
    for action in actions:
        by_vault[action.target_vault].append(action)
    for vault, vault_actions in by_vault.items():
        hotkeys = _read(vault)
        if hotkeys is None:
            continue
        for action in vault_actions:
            hotkeys.setdefault(action.command_id, action.bindings)
        write_json(hotkeys_path(vault), hotkeys)
