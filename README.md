<h1 align="center"><a href="https://lovelessgaming.com/tools/loveless-mod-fixes/"><img src=".github/readme/banner.gif" width="100%" alt="Loveless Mod Fixes"></a></h1>

<p align="center">
  <a href="https://github.com/LovelessGamer/loveless-mod-fixes/releases"><img src=".github/readme/btn-downloads.png" height="40" alt="Downloads"></a>
  <a href="https://lovelessgaming.com/tools/loveless-mod-fixes/"><img src=".github/readme/btn-about.png" height="40" alt="About"></a>
  <a href="CHANGELOG.md"><img src=".github/readme/btn-changelog.png" height="40" alt="Changelog"></a>
  <a href="https://discord.gg/qcmgVa2Fx6"><img src=".github/readme/btn-discord.png" height="40" alt="Discord"></a>
</p>

Fixes, configs and tools from heavily modded setups, published so other players don't have to rediscover them. This page holds the downloads and, in [`kcd2/`](kcd2/), the source.

## <img src=".github/readme/ico-download.png" width="28" alt=""> Download

Each zip has its own README.

| Zip | Game | What's in it |
|---|---|---|
| [`loveless-mod-fixes-kcd2-all-1.1.2.zip`](https://github.com/LovelessGamer/loveless-mod-fixes/releases/tag/v1.1.2) | Kingdom Come: Deliverance II | The **merge builder**, a tuned `user.cfg`, a key scheme that ends the F-key clashes, small fixes, and experimental console scripts |
| [`loveless-kcd2-merge-builder-1.0.2.zip`](https://github.com/LovelessGamer/loveless-mod-fixes/releases/tag/merge-builder-v1.0.2) | Kingdom Come: Deliverance II | The merge builder on its own. It finds files that several of your installed mods ship and merges them into one last-loading mod, on your PC. Windows program, no install. |

More games are on the way. What changed in each version: [CHANGELOG.md](CHANGELOG.md).

## <img src=".github/readme/ico-folder.png" width="28" alt=""> Run or compile the merge builder yourself

You need Windows and Python 3. In `kcd2/merge-builder`, double-click `Build-Merge.bat`, or run `py kcd2_merge_builder.py`. It uses only what comes with Python.

To make a program from it, as in our download (this also needs the C++ tools from Visual Studio Build Tools):

```
py -m pip install nuitka
py -m nuitka --mode=standalone --output-filename=KCD2MergeBuilder.exe kcd2_merge_builder.py
```

## <img src=".github/readme/ico-shield.png" width="28" alt=""> How we handle other people's mods

Some of these fixes started as edits to other authors' mods. Their files are theirs, so we **don't re-upload them**. Instead you get our own configs, tools and guides; instructions for small changes you make to your own copy of a mod; and builder tools that work on the copies *you* already installed, on your PC.

If you're the author of a mod mentioned here and want something changed or credited differently, ask in the [Discord](https://discord.gg/qcmgVa2Fx6).

## <img src=".github/readme/ico-talk.png" width="28" alt=""> Help and more

- Questions and bug reports: the [Loveless Gaming Discord](https://discord.gg/qcmgVa2Fx6).
- Full setups, tools and guides: [lovelessgaming.com](https://lovelessgaming.com/mods/).

## <img src=".github/readme/ico-heart.png" width="28" alt=""> About

Made by Loveless Gaming. AI disclosure: the tools and configs were written with Claude (Anthropic), directed and tested by a human. The banner art was made in Google Gemini.

Not affiliated with Warhorse Studios or any game's publisher.

## License

© 2026 Loveless Gaming. Free software under the [GNU General Public License](LICENSE), version 3 or later, without any warranty. You may use, study, change and share it; a changed version you share has to stay under the GPL, with its source.

The license covers the code. The Loveless Gaming name, logo and artwork, and the pictures on this page, are not part of it: please give your own version its own name and look.

Version 1.0 (2026-11-17) was MIT, and copies of 1.0 keep that license. The zips of 1.1.1 and merge builder 1.0.1 still have the older license file inside; the GPL applies to them too. From 1.1.2 and merge builder 1.0.2 on, the zips carry the GPL text.

<p align="center"><a href="https://lovelessgaming.com"><img src=".github/readme/footer.png" width="100%" alt="lovelessgaming.com"></a></p>
