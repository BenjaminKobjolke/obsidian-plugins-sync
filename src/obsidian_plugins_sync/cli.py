"""Command-line entry point."""

import argparse
from collections.abc import Sequence
from pathlib import Path

from obsidian_plugins_sync.app_logger import AppLogger
from obsidian_plugins_sync.config.settings import load_settings
from obsidian_plugins_sync.hotkeys import apply_hotkeys, plan_hotkeys
from obsidian_plugins_sync.sync import apply_action, plan_sync
from obsidian_plugins_sync.vaults import find_vaults


def _parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="obsidian-plugins-sync",
        description="Copy every community plugin to every vault; the newest version wins.",
    )
    parser.add_argument("--root", type=Path, help="folder holding the vaults (overrides config)")
    parser.add_argument("--prefix", help="vault folder name prefix (overrides config)")
    parser.add_argument("--dry-run", action="store_true", help="show the plan, write nothing")
    parser.add_argument(
        "--exclude", action="append", default=[], metavar="ID", help="plugin id to skip"
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    AppLogger.configure()
    args = _parse_args(argv)
    settings = load_settings()
    root: Path | None = args.root or settings.sync_root
    prefix: str = args.prefix or settings.vault_prefix
    if root is None or not root.is_dir():
        AppLogger.error(f"sync root not found: {root} (set --root or sync_root in config.ini)")
        return 1

    vaults = find_vaults(root, prefix)
    AppLogger.info(f"{len(vaults)} vaults: {', '.join(v.name for v in vaults)}")
    excluded = frozenset(args.exclude)
    prefix_log = "[dry-run] " if args.dry_run else ""
    actions = plan_sync(vaults, excluded)
    for action in actions:
        AppLogger.info(prefix_log + action.describe())
        if not args.dry_run:
            apply_action(action)
    hotkey_actions = plan_hotkeys(vaults, excluded)
    for hotkey_action in hotkey_actions:
        AppLogger.info(prefix_log + hotkey_action.describe())
    if not args.dry_run:
        apply_hotkeys(hotkey_actions)
    AppLogger.info(
        f"{len(actions)} plugin and {len(hotkey_actions)} hotkey change(s)"
        + (" planned" if args.dry_run else " applied")
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
