# Battlefield Record U.C. 0081 debug tools

These tools target `BLJS-10050` 01.00 in the project RPCS3 installation. The launcher sets the master volume to zero and binds the debugger to loopback. The extracted game uses the original Joliet filenames. The uppercase ISO 9660 names triggered a null access around a texture-load call. The builder restores the affected stock paths when it copies files from that extraction.

| Tool | Verified scope |
| --- | --- |
| `tools/emulator.ps1` | Starts and stops the project portable executable, and captures its game window through the native screenshot shortcut. Stores config and logs under a new run directory. |
| `tools/gdb_ps3.py` | Read PPU registers, thread list, and memory on the live game. Supports register and memory writes and explicit breakpoint removal. |
| `tools/debug_game.py` | Injected Start on pad 0 for four polls, released it, and captured both 720p display buffers. |
| `tools/savestate.py` | Listed offline virtual-memory mappings and extracted the original pad instruction and a complete 720p framebuffer from a saved state. |
| `tools/captions.py` | Offline inventory of scene groups, timings, cue labels, and candidate XMB string IDs. |
| `tools/caption_fit.py` | Estimates mission-caption width from the measured 720p radio layout. |
| `tools/review_intermission.py` | Resolves between-mission events to XMB rows in scene order and records the portrait and voice cues. |
| `tools/embedded_text.py` | Traverses FPK, BPK, and ARB members and reports Japanese text in embedded XMB tables and parameter CSVs. |
| `tools/caption_calls.py` | Matches mission event rows to caption groups and the text in each mission's locale tables. |

```powershell
pwsh -NoProfile -File tools/emulator.ps1 start -GraphicsReadback -Game work/output/0.1.51/BLJS10050 -Write
python tools/debug_game.py --interactive --capture work/ui/debug --apply
pwsh -NoProfile -File tools/emulator.ps1 stop -Write
```

Use the interpreter for software breakpoints. The renderer keeps framebuffer data available to the GDB memory reader when Write Color Buffers is enabled. `GUNDAM0081_GDB_PORT` overrides port `24881`. Use `--interactive --capture work/ui/debug` for repeated pad presses and captures on a single connection. A local RPCS3 run timed out on a second connection after a previous client disconnected during continue. Restarting only the project emulator recovered it.

Use a per-command poll count such as `down 1` for a single menu step. For Japanese system dialogs, start the emulator with `-Language Japanese`.

The game framebuffer captures omit the RPCS3 pilot-name keyboard overlay. When Free Mission appears to stay on faction selection after confirmation, inspect the game window for the keyboard before sending further pad inputs.

Use `-QtKeyboard` to open the pilot-name entry as a Qt dialog during a local test. This option starts the project RPCS3 with its frontend enabled. RPCS3 returns no Qt dialog with `--no-gui`, even when its Qt keyboard setting is enabled. [RPCS3 Qt dialog callback](https://github.com/RPCS3/rpcs3/blob/3707d20f/rpcs3/rpcs3qt/gui_application.cpp#L791)

On 0.1.23 the Qt keyboard accepted the default name and Free Mission opened the game's `Create a new save.` prompt. Confirming that prompt opened the separate RPCS3 save selector. That selector reads RPCS3 pad state, so the game's debugger pad hook cannot confirm it. A keyboard confirmation did not advance it in this run. Two attempts with native UI rendering disabled stopped during boot, so keep that setting enabled for this test build. [RPCS3 save selector input](https://github.com/RPCS3/rpcs3/blob/3707d20f/rpcs3/Emu/RSX/Overlays/overlay_save_dialog.cpp#L1038)

The local XInput QA profile confirmed the native keyboard and save prompts in 0.1.49. Press Start on the keyboard to accept the default pilot name, then press Cross for the game save prompt, native save slot and confirmation. Choose Offline Mode after saving. To resume the existing QA save in 0.1.50, choose Continue, select PlayData, confirm loading, and select Offline Mode. The 0.1.50 run used the isolated RPCS3 user `00000002`, `-InputConfig gundam-credits-qa`, and `-NoDebugger`.

Use `capture 618 64` to read rows 618 through 681 from both display buffers when checking 720p radio captions. Each image filename includes its first row and height, so coordinates in the crop can be mapped back to the full display. Enter `capture` for both full frames.

For the embedded text inventory, run `python tools/embedded_text.py work/output/0.1.51/BLJS10050/PS3_GAME/USRDIR/game.arb`. Add `--output work/source/embedded-text/review.json --write` to save matches by package path, record, and field. Use `tools/text_xmb.py` for the top-level language tables and `tools/text_lua.py` for the decrypted script archive.

Run `python tools/caption_calls.py work/output/0.1.51/BLJS10050/PS3_GAME/USRDIR/game.arb 0253 0256` to check the event references for the two missions with unused text slots. Add `--output work/source/caption-reachability/review.json` for the event row IDs, cue labels, and locale node IDs. The report covers opcode 25 in EVN0 and EVN2 event tables.

For the 480p comparison, use a temporary RPCS3 config with `Resolution: 720x480`, `Aspect ratio: 4:3`, and `Write Color Buffers: true` under `Video`. Keep `Audio` set to `Master Volume: 0`. The game registers a 720 × 480 buffer and RPCS3 presents a 640 × 480 screenshot. Use the existing VWF ELF as input to `python tools/vwf.py <elf> --adjust-sd-spacing --output <new-elf> --write` to reproduce the spacing change.

`python tools/caption_fit.py work/translation/en/federation-new-yark.en.json` reports estimated overlaps for translations linked to mission cues. It uses the 734 px width measured from the first mission's HUD and reports lines with controls or non-ASCII glyphs for manual measurement. Briefing text needs a separate layout check.

Add `--shared-radio` to apply the same width estimate to shared character captions in `caption0000.cap`. Use `python tools/review_intermission.py --first 0 --output work/source/review-intermission-0000.json` to export the first 80 between-mission text events with surrounding context. The export contains Japanese working text and belongs under `work/source`.

The 0.1.6 session reached the first playable Federation mission with `start 4` at the title screen and `cross 1` at each Scenario, New Game, difficulty, and faction selection. `start 1` skipped each of the two opening movies. Wait for the game to finish each transition before sending the next command. The first mission radio capture is documented in `work/ui/0.1.6-first-mission-radio.json`.

The debugger now checks for an already queued stop packet before issuing an interrupt. In a failed run, RPCS3 received an interrupt while waiting for the acknowledgment of its stop notification. A socket test covered both the queued packet and normal interrupt paths. The repacked HUD diagnostic then reached the first playable mission and captured both English names in the same session.

| Address or field | Meaning |
| --- | --- |
| `0x00B6C2B4` | `cellPadGetData` import stub. |
| `0x004142D8` | First game instruction following the call. The tool checks the original opcode before injecting. |
| `r30`, `r31 + 0x2AA8` | Pad port and returned `CellPadData` buffer at the hook. Digital words are at offsets `+8` and `+10`. |
| `0xC0A10000`, `0xC0DD0000` | Two observed ARGB 720p display buffers with a `0x1400`-byte pitch. Both are captured. |

## Savestates

`work/emulator/states/0.1.1-scenario-difficulty.SAVESTAT.zst` was captured with Ctrl+S in the project RPCS3 `0.0.43-20669-3707d20f` build. Its recovered framebuffer is `work/ui/0.1.1-savestate-difficulty.png`. The reader requires the `zstandard` Python package and supports the captured build's little-endian VM format. States captured without Inspection Mode may omit memory that can be restored from the executable. [RPCS3 save format](https://github.com/RPCS3/rpcs3/blob/3707d20f/rpcs3/Emu/System.cpp) · [Virtual memory serialization](https://github.com/RPCS3/rpcs3/blob/3707d20f/rpcs3/Emu/Memory/vm.cpp)

```powershell
python tools/savestate.py work/emulator/states/0.1.1-scenario-difficulty.SAVESTAT.zst --read 0x4142d8 4
python tools/savestate.py work/emulator/states/0.1.1-scenario-difficulty.SAVESTAT.zst --find 'The standard difficulty.'
```

The text search found the difficulty string at `0x335D3640` and `0x33662BE4`. The latter belongs to a live XMB image at `0x336522C0` with the same header and string offset as the built JP language table. Both addresses belong to this specific savestate. A reload needs to account for the second copy as well as the original XMB image.

`work/emulator/states/0.1.6-first-mission-retry.SAVESTAT.zst` captures the Federation mission retry menu. `tools/savestate.py` recovered its 720p framebuffer at `0xC0DD0000`, saved as `work/ui/0.1.6-first-mission-retry.png`. The state contains 0.1.6 memory and can serve as a reference for debugging that build. Restoring this snapshot and reloading newer XMB data still need testing.

## Stops and traces

In the interactive session, `trace 0x4142d8` reports the first occurrence of each PC and caller pair, with argument registers and a sample at `r3` when that address is readable. `check 0x875f00 0x876a00` samples PC, LR and 256 stack bytes for every PPU thread in one debugger stop. It reports incomplete checks when any thread or stack cannot be read. The tested session returned a short read for thread `0x01000001` near `0xD0104F90`. A scan of these ranges is an inspection aid. Live code rewriting, script interpreter state, hot reload, and event injection are still unverified.

## Caption runtime investigation

The executable identifies `CGmCaptionManager` at RTTI name address `0x00CC4BE0` and `CEvcCaption` at `0x00CC56C8`. The caption manager's virtual table starts at `0x00F88CC8`. At `0x002E5F04`, the PPU loads `caption%04d.cap` as an argument to the formatter. The code at `0x002E64BC` references the string `CAPTION_DATA`. These addresses come from the decrypted 01.00 executable. Their calling conventions and the active caption structure still need runtime traces.

`tools/translation_coverage.py` compares the original and rebuilt XMB tables by node ID. The 0.1.4 scan found 380 localized JP, 371 KR, and 371 US references and reported no newly introduced Japanese references.

## Movie subtitle layout

`python tools/movie_layout.py work/source/baseline-joliet work/translation/en/movies/s_evc_71_001.en.json` resolves the original opacity mask through `game/evc/movie_list.xmb`. It renders each timed cue with the same ASS style as the remuxer and checks the glyph rectangle and outline padding against the opaque panel. The check passed all 19 positioned cues in the three masked films prepared for 0.1.28. A bottom-center placement in the first film failed because the mask makes that part transparent.

For full-screen movie playback, the title script uses `movie/s_evc_98_008.pam` as the autoplay clip. A separate diagnostic repacked that entry with the verified Belfast PAMF and launched through the muted project emulator. It displayed the ending subtitle and returned to the title prompt. The packaged build uses each film's original slot. Use the film's event path to check scene masks, transitions and unlocks.

`tools/update_movies.py` can build a local version from an existing version and one or more verified PAMFs. Repeat `--texture TSB PAGE DDS` to replace compressed texture pages in the same build. It checks the DDS layout, keeps archive entry offsets and lengths, and verifies each replaced member on readback. Its `--preview` mode creates a separate title autoplay diagnostic and marks it in the manifest to prevent reuse as a production source.

`--save-icon SAVE_ARB PNG` replaces the icon inside one of the six save-data archives while preserving the archive size and background image. `--disc-image DISC_PATH PNG` replaces a supported PS3 disc or cache image. The builder verifies PNG dimensions and color mode and records edited paths in the build manifest.

Check GDB readiness with `Get-NetTCPConnection -State Listen -LocalPort 24881`. Opening and immediately closing a TCP connection without sending a GDB packet can terminate the RPCS3 debugger thread. Restart the project emulator if that happens.

`tools/emulator.ps1 start -LogDisplayBuffers` includes RSX display-buffer registrations in the run log. For operation `0x104`, the two halves of `a4` give width and height, and the two halves of `a5` give pitch and the local-memory offset. [RPCS3 display-buffer registration](https://raw.githubusercontent.com/RPCS3/rpcs3/3707d20f/rpcs3/Emu/Cell/lv2/sys_rsx.cpp)

## Texture payload checks

`tools/replace_tsb_pages.py` accepts a legacy DDS with matching dimensions, DXT format, and mip count. It changes the selected payload bytes and validates the original TSB descriptors. A title fixture verified 11 BC1 mip levels. A credits fixture verified 12 BC3 mip levels. Both decoded with the expected transparency, and the neighboring bytes matched the stock pages. The tests used the May 2026 DirectXTex converter. Retail PS3 validation remains open. [DirectXTex release](https://github.com/microsoft/DirectXTex/releases/tag/may2026)

The 0.1.33 run reached the muted RPCS3 game window. GDB reported that the first fixed framebuffer address was unreadable during the attempted captures. The capture command now tries both addresses and saves any readable buffer. A local fixture verified two-buffer capture, each single-buffer case, and the error when neither buffer can be read. The native credits roll remains to be captured.

## Opening intermission preview

`tools/preview_intermission.py` builds a separate RPCS3 diagnostic from a production version. Mission 100 and mission 150 use their opening events to activate their existing clear sequences. The Federation opening record also drops the temporary suppression of its clear event. The tool verifies the mission records before editing them. Full archive comparison of the 0.1.37 diagnostic found 20 changed bytes in the Federation mission package and seven in the Zeon mission package. The original turn events, dialogue, textures, movies, executable, and archive indexes are preserved.

```powershell
python tools/preview_intermission.py work/output/0.1.39 work/source/intermission-preview/0.1.39/build --write
pwsh -NoProfile -File tools/emulator.ps1 start -GraphicsReadback -UserId 00000002 -Game work/source/intermission-preview/0.1.39/build/BLJS10050 -Write
python tools/debug_game.py --interactive --capture work/source/intermission-preview/0.1.39/captures --apply
```

Select Scenario, New Game, and a faction. Let the game's mission result sequence run. Use single Confirm presses through the English intermission dialogue. Each screen uses the regular campaign renderer and the production assets. The mission-clear condition is diagnostic. The regional text and media update commands reject builds marked `intermission_diagnostic`.

Use `-UserId 00000002` with `tools/emulator.ps1` to run progress-changing diagnostics in the local `Gundam QA` profile. RPCS3 records the chosen profile and the muted audio setting in its startup log. The launcher requires the specified profile to exist in the project emulator.

Use `tools/emulator.ps1 stop -ProcessId <PID> -Write` to close the specific run printed by the launcher. The launcher matches the portable executable and its managed configuration, then archives the log with that configuration after matching the recorded command line.

Use `tools/emulator.ps1 screenshot -ProcessId <PID> -Write` while the Battlefield Record window is focused. It sends F12 only to that window and prints the path after RPCS3 finishes writing the PNG. The default shortcut works with the GDB listener disabled and captures the running game without a debugger stop. In the muted QA installation, a silent WAV at `work/emulator/rpcs3/sounds/snd_screenshot.wav` replaces the optional capture sound. [RPCS3 screenshot implementation](https://github.com/RPCS3/rpcs3/blob/3707d20f/rpcs3/rpcs3qt/gs_frame.cpp#L821)

The muted Federation test reached Mission Complete, played the post-mission debrief and subtitled campaign movie, and rendered tutorial images 02 and 03 in `Inter_mission_evt_sr001` and image 04 in `Inter_mission_evt_sr002`. The 720p text fits the terrain, roster, equipment, and dialogue panels in the captured pages. The test unlocked trophy 7 in the local RPCS3 profile. See `work/ui/0.1.37-federation-opening-tutorial-live.json` for capture paths and pixel bounds.

The muted Zeon test reached Mission Complete in the `Gundam QA` profile and displayed English subtitles in the opening movie and post-mission journal. The original intermission renderer displayed tutorial image 11 in `Inter_mission_evt_sz000b` and image 12 in `Inter_mission_evt_sz002`. See `work/ui/0.1.37-zeon-opening-tutorial-live.json` and the two adjacent Zeon subtitle records.

Add `--late-tutorials` when preparing the preview to play Federation scene `sr008` in the `sr001` slot and Zeon scene `sz007` in the `sz001` slot. The opening Zeon equipment scene `sz000b` still plays before `sz007`. The two redirects change one XMB string pointer each and leave the intermission command table and tutorial textures intact. The 0.1.38 archive comparison found two changed bytes in each turn table, plus the original diagnostic changes in the two opening mission packages. The comparison receipt is `work/source/intermission-preview/0.1.38/late-tutorials-audit.json`.

The 0.1.38 preview rendered Federation tutorial image 05 with Rob Hartley, Zeon image 10 with the highlighted SETTING command, and Zeon image 14 with Hilde Nietzsche and her Z'Gok. Their 720p captures and bounds are in `work/ui/0.1.38-late-tutorial-live.json`. Check both framebuffer captures during transitions. In both pilot-selection screens the tutorial art appeared in one buffer before the other.

## Campaign credits preview

Use `--credits` with `tools/preview_intermission.py` and a new diagnostic output directory. Clear the opening mission with the available preview trigger, then let the game start the ending roll. The diagnostic executable branches from `0x00064E24` to the stock faction-dependent result path at `0x00064E50`. Federation and Zeon still use their own credits models and artwork. The 0.1.39 full archive audit verified the two diagnostic mission edits and byte equality outside them. The executable and archive edits are detailed in `work/source/credits-preview/0.1.39/audit.json`.

```powershell
python tools/preview_intermission.py work/output/0.1.39 work/source/credits-preview/0.1.39/build --credits --write
pwsh -NoProfile -File tools/emulator.ps1 start -GraphicsReadback -UserId 00000002 -Game work/source/credits-preview/0.1.39/build/BLJS10050 -Write
python tools/debug_game.py --interactive --capture work/source/credits-preview/0.1.39/captures --apply
```

The game can take a minute to reach the title screen on a fresh emulator run. A timed-out pad command leaves the interactive debugger available for the next capture or input. Muted RPCS3 played the original Federation and Zeon credits models with the translated art. The Federation run captured producer and animation credits. The Zeon run captured the cast, environment, and production support credits. Both runs displayed Masanori Fujimoto in the debugging section. The 720p screenshots and label bounds are in `work/ui/0.1.39-campaign-credits-live.json`.

The LLVM playback check uses `-Ppu LLVM -NoDebugger -InputConfig gundam-credits-qa`. The launcher selects the named portable profile under `work/emulator/rpcs3/config/input_configs/global` and disables the GDB listener. Connect the local QA pad with `python work/source/controller-qa/pad.py` before booting. The helper reports its XInput slot and releases every button after 150 ms. The profile binds player 1 to that slot. The helper uses the existing Windows ViGEmBus driver and locally extracted Python library files. [RPCS3 pad profile loading](https://github.com/RPCS3/rpcs3/blob/3707d20f/rpcs3/Emu/Io/pad_config.cpp#L280)

### Campaign finale preview

```powershell
python tools/preview_intermission.py work/output/0.1.46 work/source/finale-qa/0.1.46/build --finales --write
./tools/emulator.ps1 start -Ppu LLVM -NoDebugger -InputConfig gundam-credits-qa -UserId 00000002 -Game work/source/finale-qa/0.1.46/build/BLJS10050 -Write
```

The Federation opening clear unlocks mission 116 and runs the move to area 16. The Zeon opening clear unlocks mission 166 and runs the move to area 17. The original turn events after those missions unlock 117 and 167. Each of the four late missions starts its clear sequence after its opening. Combat objectives and their scenes are skipped. The clear actions, result dispatcher, and following scenes use the original scripts.

The first 0.1.42 run reached the Federation mission list in the Libyan Desert. That showed the opening mission unlock alone leaves the campaign in its starting region. The revised diagnostic applies the original lunar move when the opening mission clears. Its archive audit verified seven event rows across six mission packages, two unlock pointers, and two move conditions. It also verified byte equality elsewhere in `game.arb` and 21 hardlinked disc files including `EBOOT.BIN`. See `work/source/finale-qa/0.1.42/audit-lunar.json` for the audit. Start a new campaign on the QA profile so the preview can apply the opening unlock.

The muted 0.1.44 run reached the Lunar Mountains, played the mission 116 briefing, and reached the standard Mission Complete screen using the diagnostic clear trigger. The original turn events then unlocked mission 117 and assigned the 7th Gundam. That mission played its opening movie with English subtitles, played its original closing movie, and started the English Federation credits. The roll completed and the game displayed the final mission result and the Federation Scenario Completion Bonus. Framebuffer capture worked with the LLVM decoder, `-GraphicsReadback`, GDB enabled, and the virtual pad. The cropped framebuffer evidence is in `work/ui/0.1.44-federation-lunar-layout.json`.

The 0.1.44 Zeon run reached Mass Driver Base, cleared mission 166 with the diagnostic trigger, and unlocked mission 167, “Operation Varuna's Tears II.” The original sortie applied the Gelgoog (Erik Custom) loadout. Vulkan reported `VK_TIMEOUT` during the sortie transition and the debugger could no longer connect. The evidence through the sortie prompt is in `work/ui/0.1.44-zeon-lunar-layout.json`.

The 0.1.46 retry reached the Zeon opening movie and Mass Driver Base. During the sortie confirmation, RPCS3 reported `VK_ERROR_DEVICE_LOST`. Both framebuffer images remained identical after cancel input, and the pad breakpoint timed out. An OpenGL retry on the same machine stopped during initialization with an invalid texture definition. The retry logs are in `work/emulator/runs/20261211-171614-851-18820` and `work/emulator/runs/20261211-171437-541-166984`.

`--zeon-final` moves the Zeon opening clear directly to mission 167 at Mass Driver Base. The preview applies the final mission's original Gelgoog loadout and bypasses four early intermission events. It retains the original opening equipment scene and final mission result dispatch. Use the separate QA profile for this preview.

The muted 0.1.47 direct Zeon run reached mission 167, displayed the Gelgoog (Erik Custom) with Ailos Bade and Fritz Bauer, and played the English tactical briefing. After the QA combat clear, the game played its closing movie and the English credits roll, then displayed Mission Complete and awarded the Efreet Nacht and two Nacht Blades. RPCS3 logged a successful unlock of trophy 3, “Story Mode : Zeon Completed,” with a corresponding change in the QA profile. The evidence is in `work/ui/0.1.47-zeon-finale-layout.json` and `work/emulator/runs/20261211-180920-748-201272`. The run used GDB on stable screens and the native screenshot command on the result screens.

The read-only host experiment in `work/source/finale-qa/0.1.47/capture-rpcs3-host-experiment.py` verified the game’s instruction signature while RPCS3 ran without GDB. Both display buffers read back black in the unprotected memory mirror, even with `-GraphicsReadback`. The native screenshot command captures Vulkan output directly from RPCS3. [RPCS3 guest address initialization](https://github.com/RPCS3/rpcs3/blob/3707d20f/rpcs3/Emu/Memory/vm.cpp)

## Original trailer caption experiment

The 0.1.33 diagnostic under `work/source/movie-playback-diagnostic/0.1.33-native-caption` uses the original `movie.arb` and `movie2.arb`. It redirects the title Lua chunk in the test executable, shortens the title idle wait, and submits the 30 existing trailer cues to the game's `L_text.SetText` title UI renderer. The script uses the game frame counter. It releases a caption handle when that cue expires or playback stops.

Muted RPCS3 reached the title script redirect and passed the English strings to `L_text.SetText`. At the cue “We believe the enemy knew about our operation in advance.”, the debugger let the game run for 550 ms before capturing both 720p display buffers. Both showed the original trailer with no visible English. Restoring the title UI fade during playback did not make the text visible in those frames. The capture is `work/ui/0.1.33-native-trailer-caption-test.png`. The movie draw order, campaign caption manager integration, and retail PS3 behavior remain unverified. The diagnostic executable is for RPCS3.

The initial call passed a character limit of zero. `L_text.SetText` interpreted that as an empty string. The diagnostic now passes the full length of each English line. A breakpoint at `0x858E4` confirmed the complete string at the call to the native renderer, after the character limit was applied.

Using the same text settings, the control line rendered on the title screen and the trailer cue remained invisible in both movie buffers. The captures are `work/ui/0.1.33-native-caption-title-control.png` and `work/ui/0.1.33-native-caption-trailer-control.png`. Starting the original trailer with the Movie Gallery's `L_movie.Start(true)` call produced the same result. Both tests supplied the full cue to the native text renderer.

Matching the captured normal playback frame against the original footage put the picture at about 28.23 seconds after the 30.22-second cue had been sent. The corrected diagnostic uses a 60 Hz game counter. Accurate timing still requires the movie's presentation clock.

### Decoder-time subtitles

The working diagnostic applies the subtitle after `cellVdecGetPicture` returns at `0x882424` and before the decoded YUV420 picture is converted for display. The compositor selects a cue from the picture's 90 kHz presentation timestamp. The movie creation and deletion hooks scope it to `s_evc_98_008.pam`. Both test archives point to the original disc data. The 173,817,856-byte trailer has SHA-256 `4eaf263d82c1bde76843e9dbea902e212e4ccab66fba8424adcde3cb9699cacf`.

The first decoder overlay used 2×2 pixel blocks and stored 66,275 bytes of code and caption data for all 30 cues. Its 720p RPCS3 captures in `work/ui` show the Desert Wind line at 5.339 s, an empty subtitle gap at 20.387 s, the investigation line at 31.899 s, and “Change formation” at 39.673 s. The times come from matching the captured pictures to the original trailer frames. `work/ui/0.1.33-native-trailer-runtime-demo.mp4` is a silent recording from this earlier version.

The current overlay blends the font's edge coverage at full 1280×720 luma resolution. The color planes use a separate averaged mask at their native 640×360 resolution. All 30 cues use 909,601 bytes of code and caption data. Executable growth is 952,256 bytes including alignment padding. `work/ui/0.1.33-native-trailer-runtime-smooth.png` shows the smoothed Desert Wind caption in muted RPCS3.

`tools/movie_runtime_subtitles.py` takes a decrypted BLJS-10050 01.00 ELF, the English cue JSON, and a new ELF output path. It keeps the normal title timing. The local diagnostic at `work/source/movie-playback-diagnostic/0.1.33-native-caption` shortens the title idle delay for testing.

The raw trailer diagnostic ELF was tested in RPCS3.

## Runtime subtitles for all movies

Build 0.1.42 covers all 76 previously subtitled disc slots with 701 dialogue cues and 12 cards. Both movie archives are hardlinks to the original disc extraction. The build validates the format of all 82 PAMF streams and checks the translated cue times against each movie's original timeline. It checks 101 portrait cues against their original opacity masks and reduces the font size of four cues by one to three pixels to fit their panels.

The movie manager selects the cue table by filename at `0xA3908` and clears it at `0xA3688`. The worker at `0x882424` selects the cue by presentation timestamp and decompresses the visible bitmap into a shared 128 KiB buffer when the cue changes. Luma coverage is blended at 1280 × 720, with a separate 640 × 360 mask for the color planes. The tool supports cards and speech visible at the same time. The compressed cue data and code use 16,208,892 bytes in the executable.

Muted RPCS3 rendered the trailer, the Federation opening with simultaneous speech and two location cards, and positioned portrait dialogue. The 720p captures are `work/ui/0.1.42-runtime-subtitle-trailer.png`, `work/ui/0.1.42-runtime-subtitle-opening.png`, and `work/ui/0.1.42-runtime-subtitle-portrait.png`. These tests started each movie through the game's title autoplay routine. The wrapped executable booted to the title screen in RPCS3.

`tools/retime_runtime_movies.py` accepts the existing version, stock disc folder, original cue JSON, revised cue JSON, and a new version folder. Run without `--write` to preview the changes. The tool checks the timestamps already in the executable against the original JSON, validates the revised intervals against the disc timeline, and checks that each interval still uses the same caption artwork. It stages the version with a patched executable and links the other disc files from the source build. Use `tools/build_runtime_movies.py` when a change also needs new text, placement, or overlap between captions.

`tools/build_runtime_movies.py` takes the prior translated build, the original disc extraction, the English movie cue directory, and a new version directory. It requires Pillow, Keystone, NumPy, and Python lz4 to build. The game uses the embedded code and cue data during playback.

The wrapped variant targets a PS3 environment that accepts debug APP SELF executables. On physical hardware, the increased memory mapping, decoded buffer layout, and cache visibility to video postprocessing still need verification.
