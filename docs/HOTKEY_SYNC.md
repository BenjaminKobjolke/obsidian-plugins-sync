# Hotkey Sync

Obsidian stores custom hotkeys per vault in `<vault>/.obsidian/hotkeys.json`: only bindings
changed from the defaults, keyed by command id.

```json
{
  "omnisearch:show-modal": [{ "modifiers": ["Mod", "Shift"], "key": "P" }]
}
```

This feature merges them across all synced vaults. It runs on every `start.bat` run, after the
plugin sync; `--dry-run` only logs. No extra flag.

## Rules (merge, add missing)

| Rule | Behavior |
|---|---|
| Source | Per command id, the first vault (sorted order) that binds it. |
| Missing command | Added to the target vault. |
| Command already in target | Kept as is, never replaced. Differing bindings across vaults log `<vault>: own binding for <command> kept`. |
| Key clash | A command whose key combination is already used by another command in the target is skipped: `<vault>: <command> skipped, key already in use`. Commands added in the same run count as used. |
| Excluded plugins | Command ids whose prefix before the first `:` is in `--exclude` are skipped. |
| Missing `hotkeys.json` | Created. |
| Broken / non-object `hotkeys.json` | Vault skipped, file left untouched, warning logged. |
| Writes | One read and one write per vault, `indent=2`. |

Log line: `Notes_Audio: hotkey omnisearch:show-modal`.

## Known limit

Key combinations are compared literally (sorted modifiers + key). `Mod` and `Ctrl` count as
different, although `Mod` means `Ctrl` on Windows, so a `Mod+P` vs `Ctrl+P` clash is not detected.

## Code

- `src/obsidian_plugins_sync/hotkeys.py` — `HotkeyAction`, `hotkeys_path()`, `plan_hotkeys()`,
  `apply_hotkeys()`.
- Uses `json_file.read_json()` / `write_json()` (shared with `community-plugins.json` handling).

## Tests

- `tests/unit/test_hotkeys.py` — add missing, keep own binding, source order, key clash,
  exclusion, broken / non-object file.
- `tests/integration/test_cli.py::test_hotkeys_merged_on_run_but_not_on_dry_run`.

See also: [PLUGIN_SYNC.md](PLUGIN_SYNC.md).
