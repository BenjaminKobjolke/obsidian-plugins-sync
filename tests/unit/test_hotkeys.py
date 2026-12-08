from pathlib import Path

from helpers import hotkey, hotkeys_file, make_vault, read_hotkeys, write_hotkeys

from obsidian_plugins_sync.hotkeys import apply_hotkeys, plan_hotkeys

SEARCH = hotkey("P", "Mod", "Shift")


def _run(vaults: list[Path], excluded: frozenset[str] = frozenset()) -> None:
    apply_hotkeys(plan_hotkeys(vaults, excluded))


def test_missing_command_is_added_and_file_created(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_B")
    write_hotkeys(src, {"omnisearch:show-modal": SEARCH})

    _run([src, dst])

    assert read_hotkeys(dst) == {"omnisearch:show-modal": SEARCH}


def test_existing_entries_kept_and_differing_binding_not_overwritten(tmp_path: Path) -> None:
    a = make_vault(tmp_path, "Notes_A")
    b = make_vault(tmp_path, "Notes_B")
    own = hotkey("O", "Alt")
    write_hotkeys(a, {"omnisearch:show-modal": SEARCH, "app:go-back": hotkey("ArrowLeft", "Mod")})
    write_hotkeys(b, {"omnisearch:show-modal": own})

    _run([a, b])

    assert read_hotkeys(b) == {
        "omnisearch:show-modal": own,
        "app:go-back": hotkey("ArrowLeft", "Mod"),
    }


def test_first_vault_in_order_is_source(tmp_path: Path) -> None:
    a = make_vault(tmp_path, "Notes_A")
    b = make_vault(tmp_path, "Notes_B")
    c = make_vault(tmp_path, "Notes_C")
    write_hotkeys(a, {"x:cmd": hotkey("1", "Mod")})
    write_hotkeys(b, {"x:cmd": hotkey("2", "Mod")})

    _run([a, b, c])

    assert read_hotkeys(c) == {"x:cmd": hotkey("1", "Mod")}


def test_key_combo_already_used_in_target_is_skipped(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_B")
    write_hotkeys(src, {"omnisearch:show-modal": SEARCH})
    write_hotkeys(dst, {"other:cmd": hotkey("P", "Shift", "Mod")})

    assert plan_hotkeys([src, dst], frozenset()) == []


def test_excluded_plugin_command_is_skipped(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_B")
    write_hotkeys(src, {"omnisearch:show-modal": SEARCH})

    assert plan_hotkeys([src, dst], frozenset({"omnisearch"})) == []


def test_broken_or_non_object_file_is_untouched(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    broken = make_vault(tmp_path, "Notes_B")
    listy = make_vault(tmp_path, "Notes_C")
    write_hotkeys(src, {"omnisearch:show-modal": SEARCH})
    hotkeys_file(broken).write_text("{broken", encoding="utf-8")
    hotkeys_file(listy).write_text("[]", encoding="utf-8")

    _run([src, broken, listy])

    assert hotkeys_file(broken).read_text(encoding="utf-8") == "{broken"
    assert hotkeys_file(listy).read_text(encoding="utf-8") == "[]"
