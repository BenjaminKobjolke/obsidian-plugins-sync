# Plugin Sync

Obsidian installs community plugins per vault (`<vault>/.obsidian/plugins/<id>/`). This feature
copies every plugin found in any vault to all vaults, so a plugin is installed only once.

## Rules

| Rule | Behavior |
|---|---|
| Vault discovery | Folders directly under `sync_root` whose name starts with `vault_prefix` (case-insensitive) **and** contain `.obsidian/`. Others are ignored. |
| Plugin identity | Folder name under `.obsidian/plugins/` (Obsidian loads plugins by folder). |
| Source selection | Highest `manifest.json` `version` across all vaults wins. Tie: first vault in sorted order. |
| Version compare | Numeric per part: `1.10.0 > 1.9.5`. Pre-release / build suffixes (`-beta`, `+x`) ignored. Non-numeric part counts as `0`. |
| When copied | Target lacks the plugin, or has a lower version. Equal or newer: untouched. |
| What is copied | Every file in the plugin folder, recursively, via `shutil.copy2`. |
| Never copied | Root-level `data.json` (plugin settings, may hold API keys). Nested `data.json` files (e.g. inside `node_modules`) are code and are copied. |
| Deletion | Never. Files only present in the target stay. |
| Enabling | A plugin **newly added** to a vault is appended to `.obsidian/community-plugins.json` (file created if missing, order kept, no duplicates). Updated plugins keep their enabled/disabled state. |
| Broken manifest | Plugin folder skipped with a warning. |
| Broken `community-plugins.json` | Not enabled, file left untouched, warning logged. |

Sync is **additive**: a plugin removed from one vault comes back on the next run while another
vault still has it. Use `--exclude <id>` for such plugins.

## Usage

```bat
start.bat --dry-run                 :: log planned changes, write nothing
start.bat                           :: apply
start.bat --exclude copilot         :: skip a plugin id (repeatable; also skips its hotkeys)
start.bat --root E:\Vaults --prefix Work
```

Log lines: `Notes_Audio: add omnisearch 1.28.2`, `Notes: update 3.0.13 -> smart-connections 4.1.7`,
then a summary `N plugin and M hotkey change(s) applied`.

Restart or reload Obsidian afterwards to load new plugin code.

## Configuration

`config.ini` (gitignored; template `config.example.ini`):

```ini
[sync]
sync_root = D:\Sync
vault_prefix = Notes
```

`--root` / `--prefix` override it. Missing root → error, exit code `1`.

## Code

| File | Role |
|---|---|
| `src/obsidian_plugins_sync/cli.py` | `main()`: args, settings, runs plugin then hotkey sync |
| `src/obsidian_plugins_sync/vaults.py` | `find_vaults()`, `plugins_dir()` |
| `src/obsidian_plugins_sync/plugins.py` | `PluginInfo`, `parse_version()`, `read_plugins()`, `pick_sources()` |
| `src/obsidian_plugins_sync/sync.py` | `Action`, `plan_sync()`, `apply_action()` (copy + enable) |
| `src/obsidian_plugins_sync/json_file.py` | `read_json()` / `write_json()`, `UnreadableJsonError` |
| `src/obsidian_plugins_sync/constants.py` | File names, `EXCLUDED_FILES` |
| `src/obsidian_plugins_sync/config/settings.py` | `load_settings()` from `config.ini` |

## Tests

- `tests/unit/test_plugins.py` — version parsing, vault discovery, source selection, broken manifest.
- `tests/unit/test_sync.py` — copy, upgrade, `data.json` protection, enabling, exclusion.
- `tests/integration/test_cli.py` — dry run, full run, missing root.

Run: `tools\run_tests.bat`, `tools\run_integration_tests.bat`.

See also: [HOTKEY_SYNC.md](HOTKEY_SYNC.md).
