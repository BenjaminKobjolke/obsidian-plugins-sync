"""Find Obsidian vaults below a sync root."""

from pathlib import Path

from obsidian_plugins_sync.constants import OBSIDIAN_DIR, PLUGINS_DIR


def find_vaults(root: Path, prefix: str) -> list[Path]:
    """Folders directly under root whose name starts with prefix (any case) and hold .obsidian."""
    wanted = prefix.casefold()
    return sorted(
        (
            p
            for p in root.iterdir()
            if p.name.casefold().startswith(wanted) and (p / OBSIDIAN_DIR).is_dir()
        ),
        key=lambda p: p.name.casefold(),
    )


def plugins_dir(vault: Path) -> Path:
    return vault / OBSIDIAN_DIR / PLUGINS_DIR
