# obsidian-plugins-sync

Obsidian installs community plugins per vault. This CLI copies every plugin found in any vault
to all vaults under one folder (e.g. `D:\Sync\Notes*`), so a plugin has to be installed only once.

- **Union, newest wins:** per plugin, the copy with the highest `manifest.json` version is the source.
- **Settings stay per vault:** `data.json` is never copied or overwritten.
- **New plugins are enabled:** a plugin newly added to a vault is appended to that vault's
  `.obsidian/community-plugins.json`. Updated plugins keep their enabled/disabled state.
- **Hotkeys are merged:** custom hotkeys (`.obsidian/hotkeys.json`) a vault lacks are added
  from the other vaults. A vault's own bindings are never replaced; a hotkey whose key
  combination is already used by another command in that vault is skipped with a warning.
- Nothing is deleted. Vaults without a `.obsidian` folder are ignored.

## Requirements

- Windows, [uv](https://docs.astral.sh/uv/), Python 3.11+ (uv installs it). No runtime dependencies.

## Setup

```bat
install.bat
copy config.example.ini config.ini
```

`config.ini`:

```ini
[sync]
sync_root = D:\Sync
vault_prefix = Notes
```

## Usage

```bat
start.bat --dry-run            :: show what would change
start.bat                      :: apply
start.bat --exclude copilot    :: skip a plugin id (repeatable)
start.bat --root E:\Vaults --prefix Work
```

Restart or reload Obsidian in a vault afterwards so it loads the new plugin code.

Note: syncing is additive. A plugin you removed from one vault comes back on the next run while
another vault still has it; use `--exclude` for it.

Details: [docs/PLUGIN_SYNC.md](docs/PLUGIN_SYNC.md), [docs/HOTKEY_SYNC.md](docs/HOTKEY_SYNC.md).

## Development

```bat
tools\run_tests.bat               :: unit tests
tools\run_integration_tests.bat   :: CLI tests on temporary vaults
update.bat                        :: upgrade deps, lint, type-check, test
tools\graphify_update.bat         :: refresh the code graph
```
