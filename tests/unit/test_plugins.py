from pathlib import Path

from helpers import MANIFEST_FILE, add_plugin, make_vault, plugin_folder

from obsidian_plugins_sync.plugins import parse_version, pick_sources, read_plugins
from obsidian_plugins_sync.vaults import find_vaults


def test_parse_version_orders_numerically() -> None:
    assert parse_version("1.10.0") > parse_version("1.9.5")
    assert parse_version("1.0.0-beta") == (1, 0, 0)
    assert parse_version("garbage") == (0,)


def test_find_vaults_matches_prefix_case_insensitive(tmp_path: Path) -> None:
    make_vault(tmp_path, "Notes")
    make_vault(tmp_path, "NOTES_Work")
    make_vault(tmp_path, "Other")
    (tmp_path / "Notes_no_obsidian").mkdir()

    names = [v.name for v in find_vaults(tmp_path, "notes")]

    assert names == ["Notes", "NOTES_Work"]


def test_read_plugins_skips_broken_manifest(tmp_path: Path) -> None:
    vault = make_vault(tmp_path, "Notes")
    add_plugin(vault, "good", "1.0.0")
    broken = plugin_folder(vault, "broken")
    broken.mkdir()
    (broken / MANIFEST_FILE).write_text("{not json", encoding="utf-8")

    assert list(read_plugins(vault)) == ["good"]


def test_pick_sources_takes_highest_version(tmp_path: Path) -> None:
    a = make_vault(tmp_path, "Notes_A")
    b = make_vault(tmp_path, "Notes_B")
    c = make_vault(tmp_path, "Notes_C")
    add_plugin(a, "omnisearch", "1.9.0")
    add_plugin(b, "omnisearch", "1.10.0")
    add_plugin(c, "omnisearch", "1.2.0")
    add_plugin(c, "only-c", "0.1.0")

    sources = pick_sources([a, b, c])

    assert sources["omnisearch"].path.parent.parent.parent.name == "Notes_B"
    assert sources["only-c"].version == "0.1.0"
