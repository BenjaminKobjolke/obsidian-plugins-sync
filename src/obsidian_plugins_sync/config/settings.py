"""Settings loaded from the project's config.ini (see config.example.ini)."""

import configparser
from dataclasses import dataclass
from pathlib import Path

from obsidian_plugins_sync.constants import CONFIG_FILE, CONFIG_SECTION, DEFAULT_VAULT_PREFIX

PROJECT_ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class Settings:
    sync_root: Path | None
    vault_prefix: str


def load_settings(config_path: Path = PROJECT_ROOT / CONFIG_FILE) -> Settings:
    parser = configparser.ConfigParser()
    parser.read(config_path, encoding="utf-8")
    section = parser[CONFIG_SECTION] if parser.has_section(CONFIG_SECTION) else {}
    root = section.get("sync_root", "").strip()
    return Settings(
        sync_root=Path(root) if root else None,
        vault_prefix=section.get("vault_prefix", DEFAULT_VAULT_PREFIX).strip(),
    )
