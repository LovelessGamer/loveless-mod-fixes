# Copyright (C) 2026 Loveless Gaming
# SPDX-License-Identifier: GPL-3.0-or-later
"""Tests for kcd2_merge_builder.py. Each builds a small fake game in a temp folder; nothing touches a real install.

    python -m pytest -p no:cacheprovider tests

Covers the 2026-12-31 audit findings: P0-1 (XML element merge resolved clashes silently), P0-2 (binary and UTF-16
files merged as text) and N-1 (a wrong --game fell through to the auto-detected install).
"""
import argparse, os, sys, zipfile
import xml.etree.ElementTree as ET

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kcd2_merge_builder as mb  # noqa: E402


@pytest.fixture(autouse=True)
def no_real_install(monkeypatch, tmp_path):
    """Never let find_game reach a Steam library or the script's own folder."""
    monkeypatch.setattr(mb, "steam_libraries", lambda: [])
    monkeypatch.setattr(mb, "app_dir", lambda: str(tmp_path / "app"))


def make_game(root, vanilla: dict[str, bytes], mods: list[tuple[str, dict[str, bytes]]], order=None):
    game = root / "KingdomComeDeliverance2"
    (game / "Bin").mkdir(parents=True)
    (game / "Data").mkdir()
    with zipfile.ZipFile(game / "Data" / "Tables.pak", "w") as z:
        for k, v in vanilla.items(): z.writestr(k, v)
    for name, files in mods:
        d = game / "Mods" / name
        (d / "Data").mkdir(parents=True)
        (d / "mod.manifest").write_text(f"<kcd_mod><info><modid>{name}</modid></info></kcd_mod>", encoding="utf-8")
        with zipfile.ZipFile(d / "Data" / f"{name}.pak", "w") as z:
            for k, v in files.items(): z.writestr(k, v)
    (game / "Mods").mkdir(exist_ok=True)
    if order is not None:
        (game / "Mods" / "mod_order.txt").write_text("\n".join(order) + "\n", encoding="utf-8")
    return game


def run_build(game, out):
    rc = mb.build(argparse.Namespace(game=str(game), out=str(out), exclude=None, install=False))
    mod = out / mb.OUT_MODID
    report = (mod / "MERGE-REPORT.txt").read_text(encoding="utf-8")
    with zipfile.ZipFile(mod / "Data" / f"{mb.OUT_MODID}.pak") as z:
        pak = {n: z.read(n) for n in z.namelist()}
    return rc, report, pak


def block(report, path):
    """The report block for one file."""
    lines = report.splitlines()
    for i, l in enumerate(lines):
        if l.endswith(" " + path):
            out = [l]
            for m in lines[i + 1:]:
                if not m.startswith("    "): break
                out.append(m)
            return "\n".join(out)
    raise AssertionError(f"{path} not in report:\n{report}")


# ---------------------------------------------------------------- P0-1: xml_merge3 reports clashes

def X(s):
    return ET.fromstring(s)


def merge(base, a, b):
    conf = []
    r = mb.xml_merge3(X(base), X(a), X(b), conf, "B")
    return r, conf


def test_t21_attribute_changed_by_both_is_a_conflict():
    base = '<t><row id="a10" v="1"/><row id="a11" v="1"/></t>'
    r, conf = merge(base, '<t><row id="a10" v="2"/><row id="a11" v="1"/></t>', '<t><row id="a10" v="3"/><row id="a11" v="1"/></t>')
    assert r.find("row[@id='a10']").get("v") == "3"  # later mod wins ...
    assert len(conf) == 1 and "a10" in conf[0][1] and conf[0][0] == "B"  # ... and it is listed


def test_attribute_deleted_by_one_changed_by_other_is_a_conflict():
    base = '<t><row id="a" v="1"/></t>'
    r, conf = merge(base, '<t><row id="a" v="2"/></t>', '<t><row id="a"/></t>')
    assert r.find("row").get("v") is None
    assert len(conf) == 1


def test_text_changed_by_both_is_a_conflict():
    r, conf = merge("<t><x name='n'>1</x></t>", "<t><x name='n'>2</x></t>", "<t><x name='n'>3</x></t>")
    assert r.find("x").text == "3" and len(conf) == 1


def test_t10_earlier_deletes_later_changes_keeps_later_change():
    base = '<m><action name="jump" key="space"/><action name="crouch" key="c"/></m>'
    a = '<m><action name="crouch" key="c"/></m>'
    b = '<m><action name="jump" key="j"/><action name="crouch" key="c"/></m>'
    r, conf = merge(base, a, b)
    jump = r.find("action[@name='jump']")
    assert jump is not None and jump.get("key") == "j"
    assert [e.get("name") for e in r] == ["jump", "crouch"]
    assert len(conf) == 1 and "jump" in conf[0][1]


def test_earlier_changes_later_deletes_is_a_conflict_later_wins():
    base = '<m><action name="jump" key="space"/><action name="crouch" key="c"/></m>'
    a = '<m><action name="jump" key="j"/><action name="crouch" key="c"/></m>'
    b = '<m><action name="crouch" key="c"/></m>'
    r, conf = merge(base, a, b)
    assert r.find("action[@name='jump']") is None
    assert len(conf) == 1 and "jump" in conf[0][1]


def test_same_new_entry_added_differently_is_a_conflict():
    base = '<m><action name="a" key="1"/></m>'
    r, conf = merge(base, '<m><action name="a" key="1"/><action name="new" key="x"/></m>',
                    '<m><action name="a" key="1"/><action name="new" key="y"/></m>')
    assert r.find("action[@name='new']").get("key") == "y"
    assert len(conf) == 1 and "new" in conf[0][1]


def test_changes_in_different_places_are_no_conflict():
    base = '<m><action name="a" key="1"/><action name="b" key="2"/></m>'
    r, conf = merge(base, '<m><action name="a" key="9"/><action name="b" key="2"/></m>',
                    '<m><action name="a" key="1"/><action name="b" key="8"/></m>')
    assert (r.find("action[@name='a']").get("key"), r.find("action[@name='b']").get("key")) == ("9", "8")
    assert conf == []


def test_same_change_by_both_is_no_conflict():
    base = '<m><action name="a" key="1"/></m>'
    r, conf = merge(base, '<m><action name="a" key="2"/></m>', '<m><action name="a" key="2"/></m>')
    assert conf == []


def test_element_merge_end_to_end_reports_conflict(tmp_path):
    """Both mods add an overlapping block with a same-name entry: the line merge duplicates it, so the builder
    switches to the element merge. The clash on "new" must reach MERGE-REPORT.txt."""
    base = '<?xml version="1.0" encoding="utf-8"?>\n<actionmap>\n\t<action name="a" key="1"/>\n\t<action name="b" key="2"/>\n</actionmap>\n'
    a = base.replace('\t<action name="b"', '\t<action name="new" key="x"/>\n\t<action name="b"')
    b = base.replace('\t<action name="b"', '\t<action name="new" key="y"/>\n\t<action name="b"')
    path = "libs/config/keys.xml"
    game = make_game(tmp_path, {path: base.encode()}, [("aaa", {path: a.encode()}), ("bbb", {path: b.encode()})])
    rc, report, pak = run_build(game, tmp_path / "out")
    blk = block(report, path)
    assert "how: element merge" in blk
    assert "new" in blk and "bbb" in blk, blk
    assert "with same-line conflicts: 1" in report or "conflicts: 1" in report
    out = pak[path].decode("utf-8")
    assert out.count('name="new"') == 1 and 'key="y"' in out


# ---------------------------------------------------------------- P0-2: binary and UTF-16 are not merged as text

def binary_blob(seed):
    # cp1252 decodes every byte except 0x81 0x8D 0x8F 0x90 0x9D; leave those (and NUL) out so the old code "decodes" it
    bad = {0x00, 0x81, 0x8D, 0x8F, 0x90, 0x9D}
    vals = [b for b in range(256) if b not in bad]
    return bytes(vals[(i * 7 + seed) % len(vals)] for i in range(4000))


@pytest.mark.parametrize("name", ["libs/x.tbl", "libs/x.xls"])
def test_binary_table_later_mod_wins(tmp_path, name):
    v = binary_blob(0); a = binary_blob(1); b = binary_blob(2)
    game = make_game(tmp_path, {name: v}, [("aaa", {name: a}), ("bbb", {name: b})])
    rc, report, pak = run_build(game, tmp_path / "out")
    blk = block(report, name)
    assert blk.startswith("[later mod wins]") and "bbb wins" in blk
    assert name not in pak  # nothing of ours overrides the later mod's own bytes


def test_text_file_with_nul_bytes_is_binary(tmp_path):
    name = "libs/x.txt"
    v = b"line1\nline2\x00\nline3\n"
    game = make_game(tmp_path, {name: v}, [("aaa", {name: v + b"a\n"}), ("bbb", {name: b"b\n" + v})])
    rc, report, pak = run_build(game, tmp_path / "out")
    assert block(report, name).startswith("[later mod wins]") and name not in pak


@pytest.mark.parametrize("codec,bom", [("utf-16-le", b"\xff\xfe"), ("utf-16-be", b"\xfe\xff"), ("utf-32-le", b"\xff\xfe\x00\x00")])
def test_utf16_and_utf32_are_not_merged_as_text(tmp_path, codec, bom):
    name = "libs/strings.txt"
    enc = lambda s: bom + s.encode(codec)
    base = "one\r\ntwo\r\nthree\r\n"
    game = make_game(tmp_path, {name: enc(base)},
                     [("aaa", {name: enc(base.replace("one", "ONE"))}), ("bbb", {name: enc(base.replace("three", "THREE"))})])
    rc, report, pak = run_build(game, tmp_path / "out")
    assert block(report, name).startswith("[later mod wins]")
    assert name not in pak


def test_binary_game_original_is_not_reported_as_missing(tmp_path):
    """Mods ship text, the game's original is binary: later mod wins, not a merge on 'no original in the game'."""
    name = "libs/y.txt"
    game = make_game(tmp_path, {name: binary_blob(0) + b"\x00"}, [("aaa", {name: b"a\n"}), ("bbb", {name: b"b\n"})])
    rc, report, pak = run_build(game, tmp_path / "out")
    blk = block(report, name)
    assert blk.startswith("[later mod wins]") and "no original" not in blk and name not in pak


def test_decode_rejects_nul_and_wide_boms():
    assert mb.decode(b"abc\x00def") is None
    assert mb.decode(b"\xff\xfea\x00b\x00") is None
    assert mb.decode(b"\xfe\xff\x00a\x00b") is None
    assert mb.decode(b"\x00\x00\xfe\xff\x00\x00\x00a") is None
    assert mb.decode(b"\xef\xbb\xbfhello") == ("hello", True)
    assert mb.decode("caf\u00e9".encode("cp1252")) == ("caf\u00e9", False)


def test_plain_text_still_merges(tmp_path):
    name = "libs/x.txt"
    base = b"one\ntwo\nthree\n"
    game = make_game(tmp_path, {name: base}, [("aaa", {name: b"ONE\ntwo\nthree\n"}), ("bbb", {name: b"one\ntwo\nTHREE\n"})])
    rc, report, pak = run_build(game, tmp_path / "out")
    assert block(report, name).startswith("[merged]")
    assert pak[name].replace(b"\r\n", b"\n") == b"ONE\ntwo\nTHREE\n"


# ---------------------------------------------------------------- N-1: a wrong --game is an error

def test_wrong_game_folder_exits_instead_of_using_another_install(tmp_path, monkeypatch):
    real = make_game(tmp_path / "steam" / "steamapps" / "common", {}, [])
    monkeypatch.setattr(mb, "steam_libraries", lambda: [str(tmp_path / "steam")])
    assert mb.find_game(None) == os.path.abspath(real)  # auto-detect still works
    wrong = tmp_path / "typo"
    (wrong / "Data").mkdir(parents=True)  # Data but no Bin
    with pytest.raises(SystemExit) as e:
        mb.find_game(str(wrong))
    assert e.value.code not in (0, None) and str(wrong) in str(e.value.code)
