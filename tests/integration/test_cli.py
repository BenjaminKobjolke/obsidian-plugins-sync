from pathlib import Path

from helpers import (
    MANIFEST_FILE,
    add_plugin,
    community_file,
    enabled_ids,
    hotkey,
    hotkeys_file,
    make_vault,
    plugin_folder,
    read_hotkeys,
    write_hotkeys,
)

from obsidian_plugins_sync.cli import main


def _main(root: Path, *extra: str) -> int:
    return main(["--root", str(root), "--prefix", "Notes", *extra])


def test_dry_run_writes_nothing(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_B")
    add_plugin(src, "p", "1.0.0")

    assert _main(tmp_path, "--dry-run") == 0

    assert not plugin_folder(dst, "p").exists()
    assert not community_file(dst).exists()


def test_full_run_syncs_all_vaults_and_honours_exclude(tmp_path: Path) -> None:
    a = make_vault(tmp_path, "Notes")
    b = make_vault(tmp_path, "notes_b")
    unrelated = make_vault(tmp_path, "Unrelated")
    add_plugin(a, "keep", "1.0.0")
    add_plugin(b, "other", "2.0.0")
    add_plugin(b, "skip", "1.0.0")

    assert _main(tmp_path, "--exclude", "skip") == 0

    assert (plugin_folder(b, "keep") / MANIFEST_FILE).is_file()
    assert (plugin_folder(a, "other") / MANIFEST_FILE).is_file()
    assert not plugin_folder(a, "skip").exists()
    assert enabled_ids(a) == ["other"]
    assert not plugin_folder(unrelated, "keep").exists()


def test_hotkeys_merged_on_run_but_not_on_dry_run(tmp_path: Path) -> None:
    src = make_vault(tmp_path, "Notes")
    dst = make_vault(tmp_path, "Notes_B")
    write_hotkeys(src, {"app:go-back": hotkey("ArrowLeft", "Mod")})

    assert _main(tmp_path, "--dry-run") == 0
    assert not hotkeys_file(dst).exists()

    assert _main(tmp_path) == 0
    assert read_hotkeys(dst) == {"app:go-back": hotkey("ArrowLeft", "Mod")}


def test_missing_root_returns_error(tmp_path: Path) -> None:
    assert _main(tmp_path / "nope") == 1
