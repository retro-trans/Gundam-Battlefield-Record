# Mobile Suit Gundam Battlefield Record U.C. 0081 — translation project

An English fan translation and localization toolchain for the original Japanese PlayStation 3 release, `BLJS-10050` at application version `01.00`.

## Contribute

Help check dialogue against the Japanese, play through both campaigns, or report text that overlaps or runs offscreen. Include your build number, campaign, mission or menu, and output mode when reporting an issue. [Retro Translation Discord](https://discord.gg/nZBZfTDfCP) · [GitHub Issues](https://github.com/retro-trans/Gundam-Battlefield-Record/issues)

## Play it

The `v0.8.1` English release packages local build `0.1.54`. It keeps the English campaign text, menus, field radio, and timed movie subtitles. Restoring the original G24 font texture resolution fixes the Odessa Defense cutscene crashes reproduced in RPCS3. [Release and downloads](https://github.com/retro-trans/Gundam-Battlefield-Record/releases/tag/v0.8.1)

### Apply

In Retro Trans Tools, open **Automatic** and scan a decrypted ISO from your own original Japanese `BLJS-10050` disc at application version `01.00` or the patched `v0.8.0` ISO for your edition. Select your edition and `v0.8.1`. The supported original ISO has SHA-1 `b42e5ea09ab2e98d602a47e6303a260d8c48847a`. For manual xdelta instructions, asset names, and checksums, see the [release notes](https://github.com/retro-trans/Gundam-Battlefield-Record/releases/tag/v0.8.1).

Use the RPCS3 edition for emulation. The PS3 fSELF edition is provided for compatible loader testing and awaits physical hardware verification. On PS3, remove any existing installation for this title from **Game Data Utility** before starting the patched game. Keep your saves in **Saved Data Utility (PS3)**.

The [local text-build guide](TRANSLATING.md) shows how to test script changes with a matching extracted disc.

## Check the translation

Use the game's archive to extract Japanese locally, then compare a row by its archive path and node number against the [English translation files](work/translation/en). The [field radio review](docs/field-radio-review.md) records the scene context, editorial decisions, and cues that still need playback checks.

## Translate it

Start with [TRANSLATING.md](TRANSLATING.md) for the extract, edit, build, and verify workflow. Follow [BASE_RULES.md](BASE_RULES.md) for the accuracy review, editorial pass, and final proofreading. Check names and terminology against the [glossary](work/glossary/gundam-0081.json).

## What is here

| Path | Contents |
| --- | --- |
| [work/translation/en](work/translation/en) | English XMB rows and timed movie subtitle data |
| [work/glossary](work/glossary) | Names, places, and terminology with their sources |
| [tools](tools) | Disc and archive inspection, text reinsertion, font and subtitle tooling, and emulator diagnostics |
| [docs/translation.md](docs/translation.md) | Asset formats, translation decisions, and build verification |
| [docs/debug_tools.md](docs/debug_tools.md) | RPCS3 diagnostics, captures, and runtime research |
| [CHANGELOG.md](CHANGELOG.md) | Release history, local builds, and test results |

## Using these tools

The core archive and XMB tools use Python 3. On Windows, the RPCS3 helper uses PowerShell and a separate local emulator installation. The [debug guide](docs/debug_tools.md) lists the requirements for optional graphics, movie, and runtime tools.

```powershell
python tools/ps3_disc.py "path/to/your-disc.iso" --expect BLJS10050
python tools/arb.py "path/to/BLJS10050/PS3_GAME/USRDIR/game.arb" --include "game/language/*.xmb"
```

## Do not sell this

Build from a copy of the game you own. This is an unofficial fan project. The original game and its assets belong to their respective rights holders.

## Credits

- Original game by BEC, published by Bandai Namco Games. The translation uses the game's G24 bitmap font. [Original Japanese edition](https://vgcollect.com/item/104837)
- Codex assisted with translation tooling, localization, and emulator verification.
- The [glossary](work/glossary/gundam-0081.json) and [technical notes](docs/translation.md) record the sources used for terminology, credits, and asset research.

## Status

The latest archive audit counted 26,936 localized XMB references across three in-game locale tables. The build also includes 701 English movie dialogue cues and 12 location and date cards. Coverage counts track archive records. Proofreading and playthroughs are tracked in the [review notes](docs/field-radio-review.md) and [changelog](CHANGELOG.md).

RPCS3 checks for `0.1.54` covered the Odessa Defense opening and boss cutscenes, English subtitles, and the return to combat. The boss retest used diagnostic phase timers. The tests ran at 720p with audio muted. Thirteen staff name readings and physical PS3 validation remain open.
