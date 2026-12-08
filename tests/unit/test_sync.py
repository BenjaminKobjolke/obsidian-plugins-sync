from pathlib import Path

from helpers import (
    DATA_FILE,
    MANIFEST_FILE,
    add_plugin,
    community_file,
    enabled_ids,
    make_vault,
    plugin_folder,
)

from obsidian_plugins_sync.sync import apply_action, plan_sync


def _run(vaults: list[Path], excluded: frozenset[str] = frozenset()) -> None:
    for action in plan_sync(vaults, excluded):
        apply_action(action)


def test_copies_missing_plugin_without_data_json_and_enables_it(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_Audio")
    add_plugin(src, "omnisearch", "1.0.0", data='{"apiKey": "secret"}')

    _run([src, dst])

    copied = plugin_folder(dst, "omnisearch")
    assert (copied / MANIFEST_FILE).is_file()
    assert not (copied / DATA_FILE).exists()
    assert enabled_ids(dst) == ["omnisearch"]


def test_upgrade_keeps_target_settings_and_does_not_enable(tmp_path: Path) -> None:
    new = make_vault(tmp_path, "Notes")
    old = make_vault(tmp_path, "Notes_Old")
    add_plugin(new, "p", "2.0.0", data="new-settings")
    add_plugin(old, "p", "1.0.0", data="old-settings")

    _run([new, old])

    folder = plugin_folder(old, "p")
    assert (folder / "main.js").read_text(encoding="utf-8") == "// p 2.0.0"
    assert (folder / DATA_FILE).read_text(encoding="utf-8") == "old-settings"
    assert not community_file(old).exists()


def test_equal_or_newer_target_is_left_alone(tmp_path: Path) -> None:
    a = make_vault(tmp_path, "Notes_A")
    b = make_vault(tmp_path, "Notes_B")
    add_plugin(a, "p", "1.0.0")
    add_plugin(b, "p", "1.0.0")

    assert plan_sync([a, b], frozenset()) == []


def test_enable_appends_and_keeps_existing_order(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_B")
    add_plugin(src, "new", "1.0.0")
    community_file(dst).write_text('["z", "a"]', encoding="utf-8")

    _run([src, dst])

    assert enabled_ids(dst) == ["z", "a", "new"]


def test_broken_community_plugins_file_is_not_overwritten(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_B")
    add_plugin(src, "p", "1.0.0")
    community_file(dst).write_text("{broken", encoding="utf-8")

    _run([src, dst])

    assert community_file(dst).read_text(encoding="utf-8") == "{broken"
    assert (plugin_folder(dst, "p") / MANIFEST_FILE).is_file()


def test_excluded_plugin_is_not_planned(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_B")
    add_plugin(src, "skip-me", "1.0.0")

    assert plan_sync([src, dst], frozenset({"skip-me"})) == []
