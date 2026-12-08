"""File names and defaults shared across the tool."""

OBSIDIAN_DIR = ".obsidian"
PLUGINS_DIR = "plugins"
MANIFEST_FILE = "manifest.json"
COMMUNITY_PLUGINS_FILE = "community-plugins.json"
HOTKEYS_FILE = "hotkeys.json"

# Per-vault plugin settings (may hold API keys): never copied between vaults.
DATA_FILE = "data.json"
EXCLUDED_FILES = frozenset({DATA_FILE})

CONFIG_FILE = "config.ini"
CONFIG_SECTION = "sync"
DEFAULT_VAULT_PREFIX = "Notes"
