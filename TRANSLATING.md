# Edit and test the translation

Start with an extracted copy of your Japanese `BLJS-10050` disc at version `01.00`. Keep the original disc filenames and directory structure. The commands below use `work/source/baseline-joliet` for that local disc folder, with `PS3_GAME` directly inside it. Use Python 3.10 or later.

## Extract

```powershell
python tools/text_xmb.py work/source/baseline-joliet/PS3_GAME/USRDIR/game.arb --output work/source/source-text.json --write
```

The catalog records the archive path, node number, hash, and Japanese text for each match. Keep it in the ignored `work/source` folder.

## Edit

Match a catalog entry to the same asset and node in [work/translation/en](work/translation/en). Edit the value in the English JSON. Preserve node IDs, runtime placeholders, and control characters. Follow the three review stages in [BASE_RULES.md](BASE_RULES.md).

If you maintain a working JSON with both source and English text, regenerate its shareable copy before committing.

```powershell
python tools/strip_jp.py work/translation/en/settings-controls-and-menu-labels.json --write
```

## Build and verify

The following example builds a test folder for the settings and control labels. Use a new version directory for each write. With `--link-stock`, keep the disc dump and test directory on the same drive.

```powershell
python tools/build_xmb.py work/source/baseline-joliet work/translation/en/settings-controls-and-menu-labels.en.json work/source/text-test/0.1.0 --link-stock --write
python tools/translation_coverage.py work/source/baseline-joliet/PS3_GAME/USRDIR/game.arb work/source/text-test/0.1.0/BLJS10050/PS3_GAME/USRDIR/game.arb
```

The builder checks source table keys and verifies the replacement archive. The coverage report shows which Japanese references remain. Open the test folder in an isolated copy of RPCS3 to check the edited menus and compare their layout with the original. See the [emulator guide](docs/debug_tools.md) for muted playtesting and screenshots, and the [technical notes](docs/translation.md) for the additional steps behind the full local build.
