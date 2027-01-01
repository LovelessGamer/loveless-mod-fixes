# Changelog

## 1.1.2 and KCD2 merge builder 1.0.2 (2026-12-31)

- Merge builder: where two mods change the same entry in an XML file merged entry by entry (keybinds, for example), the report now lists it. Before, the later mod won there without a word, and where an earlier mod deleted an entry that a later mod changed, the change could be lost.
- Merge builder: binary tables (`.tbl`, `.xls`) and files with NUL bytes or a UTF-16/32 byte-order mark are no longer merged as text, which could write a broken file. The later mod wins, as without the tool, and the report lists the file.
- Merge builder: `--game` pointing at the wrong folder now stops with a message instead of quietly using the game Steam finds.
- Merge builder: tests in `kcd2/merge-builder/tests` (pytest, plus a check for the built program).
- Both zips carry the GNU GPL 3.0 text, and the launcher's download link uses the current GitHub address. 1.1.2 is 1.1.1 with merge builder 1.0.2 inside; the configs, key scheme, small fixes and console scripts are unchanged.

## Open source (2026-12-28)

- The source is public, and the license is the GNU GPL 3.0 instead of the Loveless Gaming Free-Use License. The programs themselves haven't changed.

## 1.1.1 (2026-12-26)

- The full KCD2 zip is back, repacked with merge builder 1.0.1. Everything else in it is the same as in 1.1.

## KCD2 merge builder 1.0.1 (2026-12-26)

- The merge builder is now an ordinary program folder instead of a single self-unpacking exe. 18 of 67 VirusTotal scanners flagged the old zip, mostly with generic names; the new one shows 0 of 68. What it does hasn't changed.
- The two 1.1 zips were taken down, because both held the old exe.

## 1.1 (2026-12-20)

- KCD2 merge builder now ships as a Windows program (`KCD2MergeBuilder.exe`). Python is no longer needed. `Build-Merge.bat` still works and runs it.
- The merge builder's output is now identical from run to run. Before, the order of XML attributes in merged files could change between runs; the merged content was the same.
- New licence: the Loveless Gaming Free-Use License (free to use; no re-uploads or modified copies without asking). Version 1.0 stays MIT.

## 1.0 (2026-11-17)

- First release, Kingdom Come: Deliverance II: the merge builder, a tuned `user.cfg`, the key scheme, small fixes and experimental console scripts.
