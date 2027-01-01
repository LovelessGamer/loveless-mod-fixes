# Copyright (C) 2026 Loveless Gaming
# SPDX-License-Identifier: GPL-3.0-or-later
"""Release check: run the compiled KCD2MergeBuilder.exe from an unzipped release against small fake games (P0-1, P0-2, N-1).

    py -I check_release_exe.py EXE WORKDIR

Not a pytest file (it needs a built exe). 1.0.2 passes 13/13; the 1.0.1 exe fails 9 of the first 12, and given a wrong --game it builds from the installed game instead.
WORKDIR must not exist yet."""
import os, subprocess, sys, zipfile, shutil

EXE, W = sys.argv[1], sys.argv[2]
os.makedirs(W)  # refuses an existing folder, so nothing of yours is overwritten
ok = []


def make_game(root, vanilla, mods):
    game = os.path.join(root, "KingdomComeDeliverance2")
    os.makedirs(os.path.join(game, "Bin")); os.makedirs(os.path.join(game, "Data"))
    with zipfile.ZipFile(os.path.join(game, "Data", "Tables.pak"), "w") as z:
        for k, v in vanilla.items(): z.writestr(k, v)
    for name, files in mods:
        d = os.path.join(game, "Mods", name); os.makedirs(os.path.join(d, "Data"))
        open(os.path.join(d, "mod.manifest"), "w", encoding="utf-8").write(f"<kcd_mod><info><modid>{name}</modid></info></kcd_mod>")
        with zipfile.ZipFile(os.path.join(d, "Data", name + ".pak"), "w") as z:
            for k, v in files.items(): z.writestr(k, v)
    return game


def run(case, game, expect_rc=0):
    out = os.path.join(W, case, "out")
    p = subprocess.run([EXE, "--game", game, "--out", out], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)
    if p.returncode != expect_rc:
        raise AssertionError(f"{case}: rc {p.returncode}\n{p.stdout}\n{p.stderr}")
    mod = os.path.join(out, "zzz_loveless_merge")
    if expect_rc:
        return p, None, None
    rep = open(os.path.join(mod, "MERGE-REPORT.txt"), encoding="utf-8").read()
    with zipfile.ZipFile(os.path.join(mod, "Data", "zzz_loveless_merge.pak")) as z:
        pak = {n: z.read(n) for n in z.namelist()}
    return p, rep, pak


def block(rep, path):
    L = rep.splitlines()
    for i, l in enumerate(L):
        if l.endswith(" " + path):
            o = [l]
            for m in L[i + 1:]:
                if not m.startswith("    "): break
                o.append(m)
            return "\n".join(o)
    raise AssertionError(path + " not in report")


def check(name, cond, info=""):
    ok.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "\n" + str(info)))


def blob(seed):
    bad = {0x00, 0x81, 0x8D, 0x8F, 0x90, 0x9D}
    vals = [b for b in range(256) if b not in bad]
    return bytes(vals[(i * 7 + seed) % len(vals)] for i in range(4000))


# 1 element merge clash reaches the report (P0-1)
base = '<?xml version="1.0" encoding="utf-8"?>\n<actionmap>\n\t<action name="a" key="1"/>\n\t<action name="b" key="2"/>\n</actionmap>\n'
a = base.replace('\t<action name="b"', '\t<action name="new" key="x"/>\n\t<action name="b"')
b = base.replace('\t<action name="b"', '\t<action name="new" key="y"/>\n\t<action name="b"')
P = "libs/config/keys.xml"
p, rep, pak = run("elem", make_game(os.path.join(W, "elem"), {P: base.encode()}, [("aaa", {P: a.encode()}), ("bbb", {P: b.encode()})]))
blk = block(rep, P)
check("banner says 1.0.2", "KCD2 merge builder 1.0.2" in p.stdout and "builder 1.0.2 - report" in rep, p.stdout[:200])
check("P0-1 element merge lists the clash", "how: element merge" in blk and "[name=new]" in blk and "bbb" in blk, blk)
out = pak[P].decode()
check("P0-1 output one 'new', later mod's key", out.count('name="new"') == 1 and 'key="y"' in out, out)

# 1b/1c the audit's T21 and T10 through the whole program: both mods insert a different "new" entry at the same spot,
# so the line merge duplicates it and the element merge takes over; then the real clash has to reach the report.
# (An identical insert is deduplicated by the line merge, which then reports the clash itself.)
base3 = '<?xml version="1.0" encoding="utf-8"?>\n<actionmap>\n\t<action name="a" key="1"/>\n\t<action name="b" key="2"/>\n\t<action name="c" key="3"/>\n</actionmap>\n'
ins = lambda t, k: t.replace('\t<action name="c"', f'\t<action name="new" key="{k}"/>\n\t<action name="c"')
a = ins(base3.replace('name="a" key="1"', 'name="a" key="X"'), "n1"); b = ins(base3.replace('name="a" key="1"', 'name="a" key="Y"'), "n2")
p, rep, pak = run("t21", make_game(os.path.join(W, "t21"), {P: base3.encode()}, [("aaa", {P: a.encode()}), ("bbb", {P: b.encode()})]))
blk = block(rep, P); out = pak[P].decode()
check("T21 attribute changed by both: element merge lists [name=a]", "how: element merge" in blk and "[name=a]" in blk and "bbb" in blk, blk)
check("T21 output: later key, one 'new'", 'name="a" key="Y"' in out and out.count('name="new"') == 1, out)
base5 = base3.replace('\t<action name="c" key="3"/>\n', '\t<action name="c" key="3"/>\n\t<action name="d" key="4"/>\n\t<action name="e" key="5"/>\n')
ins5 = lambda t, k: t.replace('\t<action name="e"', f'\t<action name="new" key="{k}"/>\n\t<action name="e"')  # away from b
a = ins5(base5.replace('\t<action name="b" key="2"/>\n', ''), "n1"); b = ins5(base5.replace('name="b" key="2"', 'name="b" key="Z"'), "n2")
p, rep, pak = run("t10", make_game(os.path.join(W, "t10"), {P: base5.encode()}, [("aaa", {P: a.encode()}), ("bbb", {P: b.encode()})]))
blk = block(rep, P); out = pak[P].decode()
check("T10 earlier deletes, later changes: element merge lists [name=b]", "how: element merge" in blk and "[name=b]" in blk and "bbb" in blk, blk)
check("T10 output keeps the later change", 'name="b" key="Z"' in out and out.count('name="new"') == 1, out)

# 2 binary tables, NUL, UTF-16 (P0-2)
for n in ("libs/x.tbl", "libs/x.xls"):
    p, rep, pak = run("bin" + n[-3:], make_game(os.path.join(W, "bin" + n[-3:]), {n: blob(0)}, [("aaa", {n: blob(1)}), ("bbb", {n: blob(2)})]))
    blk = block(rep, n)
    check(f"P0-2 {n} later mod wins, not in pak", blk.startswith("[later mod wins]") and "bbb wins" in blk and n not in pak, blk)
n = "libs/strings.txt"; bom = b"\xff\xfe"; enc = lambda s: bom + s.encode("utf-16-le"); t = "one\r\ntwo\r\nthree\r\n"
p, rep, pak = run("u16", make_game(os.path.join(W, "u16"), {n: enc(t)}, [("aaa", {n: enc(t.replace("one", "ONE"))}), ("bbb", {n: enc(t.replace("three", "THREE"))})]))
check("P0-2 UTF-16 later mod wins", block(rep, n).startswith("[later mod wins]") and n not in pak, block(rep, n))
n = "libs/x.txt"; v = b"line1\nline2\x00\nline3\n"
p, rep, pak = run("nulbytes", make_game(os.path.join(W, "nulbytes"), {n: v}, [("aaa", {n: v + b"a\n"}), ("bbb", {n: b"b\n" + v})]))
check("P0-2 NUL text later mod wins", block(rep, n).startswith("[later mod wins]") and n not in pak, block(rep, n))

# 3 plain text still merges
n = "libs/x.txt"
p, rep, pak = run("txt", make_game(os.path.join(W, "txt"), {n: b"one\ntwo\nthree\n"}, [("aaa", {n: b"ONE\ntwo\nthree\n"}), ("bbb", {n: b"one\ntwo\nTHREE\n"})]))
check("plain text merges both changes", block(rep, n).startswith("[merged]") and pak[n].replace(b"\r\n", b"\n") == b"ONE\ntwo\nTHREE\n", rep)

# 4 wrong --game exits, builds nothing (N-1)
wrong = os.path.join(W, "typo"); os.makedirs(os.path.join(wrong, "Data"))
p, _, _ = run("wrong", wrong, expect_rc=1)
check("N-1 wrong --game exits 1 with message, no output", "isn't the game folder" in (p.stderr + p.stdout) and not os.path.exists(os.path.join(W, "wrong", "out")), p.stderr)

print(f"{sum(c for _, c in ok)}/{len(ok)} passed")
sys.exit(0 if all(c for _, c in ok) else 1)
