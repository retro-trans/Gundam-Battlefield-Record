# Battlefield Record U.C. 0081 English translation

The current source is the `BLJS-10050` disc at application version `01.00`. The local ISO SHA-1 is `b42e5ea09ab2e98d602a47e6303a260d8c48847a`. Its filesystem and sampled game payloads are readable directly. This hash differs from the cataloged Redump identity, so use the local hash when reproducing these checks. [Title Screen disc record](https://titlescreen.org/release/r3c7n0d5/kidou-senshi-gundam-senki)

The latest local build is `0.1.54`. Open `work/output/0.1.54/BLJS10050` in RPCS3. The folder under `hardware/BLJS10050` requires a PS3 loader that accepts fSELF executables. There are 26,936 localized XMB references across the three locales. The 75 remaining scanner matches include 30 full-width serial digits, 36 unused markers, and nine spacing characters. The build draws 701 English dialogue subtitles and 12 location and date cards during the original movies. Thirteen staff name readings and physical PS3 validation remain open.

| Asset | Result |
| --- | --- |
| `game.arb` | 4,640 `BfPk` index records. Payload positions are relative to `0x43000`. |
| Embedded parameter text | Parsed 3,372 nested XMB tables and eight CSVs. Japanese appears in one environment-effect table and all eight parameter CSVs. |
| XMB | 548 parsed files. 27,011 Japanese references across 420 language tables, including 9,044 in the JP tables. 134 of the 140 locale families are byte-identical between JP, KR, and US. |
| CAP | 135 files, 4,147 cue groups, 5,646 cues. The FNV-1 hash of the cue label matches XMB keys. There are 5,082 unique Japanese links, 398 with identical text in multiple tables, 163 with multiple distinct Japanese readings, and 3 punctuation-only XMB links. |
| `sdata_arb.sdat` | RPCS3 decrypted it locally to a ten-entry `BfPk`. Parsed and decompiled all 209 Lua 5.1 chunks. The decompiled usage review traces 610 of 617 Japanese CP932 constants to `L_db.Print`, including 72 through diagnostic wrappers or indirect arguments. Two more appear in an invalid title-step `Ldb.Print` call whose receiver remains unresolved. Five are payloads for `L_db.TxtDisp`. The audit of the 79 previously unresolved constants is in `work/source/lua-usage-review.json`. |
| `font_g24*` | The HD and SD faces store a little-endian glyph index and separate DXT5 pages. The nominal atlas cells are 32 and 24 px. The observed tile pitch is 33 and 25 px respectively. |
| Trophies | `TROP_00.SFM` and the original English `TROP.SFM` contain the same 39 trophy IDs and 80 complete title and description pairs. The package stays signed and intact. |
| Movies | 82 archived PAMF clips yielded 82 audio tracks. The separate disc and install previews use one identical PAMF. Frame sampling and three speech detection passes found no localizable lettering or speech in that preview. |
| Interface textures | `tools/texture_tsb.py` decoded all 786 pages in the 31 top-level interface and access indicator TSB assets. Review of texture text and other asset directories remains open. |
| Executable strings | `tools/text_elf.py` found 50 UTF-8 candidates in allocatable data sections. 44 were verified as strings and translated. The remaining six candidates were short binary matches. An optional CP932 scan produces many false positives and needs reference-based triage. |

Keep original scripts in `work/source`. The working translation JSON maps archive paths to XMB node indexes. The `.en.json` file is generated with `tools/strip_jp.py`. For the `0.1.0` build the extractor found 26,679 remaining Japanese XMB references, a decrease of 332 from the original. JP/KR/US replacements share a hash key and the exact Japanese source. Ten region-specific references in `lang_file_*00.xmb` were excluded from propagation and are listed in the build manifest.

The three cues absent from the Japanese text catalog resolve to ellipses in the complete XMB tables. Keep their source text and timing.

| CAP cue | FNV-1 key | JP XMB table and node |
| --- | --- | --- |
| `$cpt_0100_0081` | `a961acba` | `lang_file_jp04_0100.xmb:588` |
| `$cpt_0104_0065` | `e5ac054c` | `lang_file_jp04_0104.xmb:216` |
| `$cpt_0157_0176` | `8b17bb85` | `lang_file_jp04_0157.xmb:120` |

## Unused Free Mission caption slots

The 12 placeholder cue labels occur in seven groups in mission 0253 and four groups in mission 0256. All 12 placeholder cues have a timing value of 9. The mission event tables reference eight caption groups in 0253 and ten in 0256, all with other cues. The readback identifies the groups by the opcode 25 argument in each event format.

The same labels appear in missions 0293, 0294, 0343, and 0344. Their mission-specific tables carry 72 English strings for these labels across JP, KR, and US. The stock 0294 package has an empty FPK directory, so its check covers the caption and language tables. The group calls, CAP records, and locale node positions are in `work/source/caption-reachability/0.1.49-events.json`.

## PlayStation menu preview

`PS3_GAME/ICON1.PAM` and `PS3_GAME/USRDIR/cache_info/icon1.pam` match each other in the stock disc, RPCS3 build, and wrapped PS3 build. The common 37-second animation contains 1,111 frames at 320 × 176 and stereo ATRAC3plus audio. The periodic and scene-change frames show action footage and a fade, with no readable Japanese identified. Speech detection found zero segments in the mixed audio and in each channel separately. See `work/source/artwork-audit/shell-pamf-0.1.51/audit.json`.

## Embedded parameter text

The stock disc and production 0.1.49 have identical embedded-text catalogs. The 51 Japanese environment strings are `Name` fields paired with effect IDs and component files, including rain, mist, and dust. The eight CSVs contain 3,731 Japanese fields across parameter headers, comments, and unit and equipment labels. The parser also reads XMB version `0x01020001`, used by nested animation tables. The reports are in `work/source/embedded-text`.

The boot parameter tables contain 105 unit and 277 weapon model codes with Japanese names. Of those, 104 unit codes and 249 weapon codes have English `$code_` values in all three main language tables. A search for the 29 other identifiers found zero exact code strings in the nine stock PRM tables. Several of the weapon codes occur in the model-position tables. This check covers the listed identifiers and the stock parameters.

A muted RPCS3 diagnostic substituted distinctive test names for five boot CSV fields and separate names for the Gelgoog and Heavy Beam Rifle in each main language table. The mission 167 roster displayed the XMB Gelgoog marker. The pause screen displayed the XMB rifle marker, Beam Naginata +, and Invisible Shield. See `work/ui/0.1.49-parameter-probe-layout.json` and the receipt in `work/source/embedded-text/0.1.49-probe/diagnostic.json`. The diagnostic uses the isolated QA profile and its saved checkpoint.

## 0.1.54 Odessa Defense cutscene fix

Reproduced the Earth Federation mission 3 opening crash in `0.8.0` on RPCS3. Restored the original G24 texture bundles at both resolutions. The resulting `game.arb` matches the verified `0.1.52` archive byte for byte. Both executables come from `0.1.53` and retain the variable-width font and movie subtitle code. With the submitted save, the local build played the English-subtitled opening cutscene and reached combat in muted 720p RPCS3. A separate diagnostic advanced the battle phases on timers and confirmed that the boss cutscene also plays with English subtitles and returns to combat. Audible playback and physical PS3 playback still need verification.

## 0.1.53 double-resolution G24 font

The 720p G24 atlas now stores 64 × 64 texels per nominal glyph cell. The 480p atlas stores 48 × 48. Each page has twice its original width and height, including the shorter ninth 720p page. The new top mip uses a Lanczos resample of the stock G24 bitmap in BC3. The original mip chain follows it byte for byte. The existing glyph table supplies logical dimensions, bearings, and advances, so menus and subtitles keep the same layout. The visual comparison is `work/ui/0.1.53-g24-atlas-comparison.png`.

Only the two G24 TSB entries changed. The larger bundles add up to 33 MiB in 720p and 20 MiB in 480p compared with the corresponding original bundle. The archive audit is `work/source/font-2x/0.1.53-audit.json`. The executable and fSELF packaging use the same code as 0.1.52. Physical PS3 testing needs to cover texture memory use during mission loading.

In muted RPCS3 at 720p, the Pincer Attack objective's bright text occupied pixels x=770 through x=1128 in both builds. The tactical briefing, wingman names, and radio captions also rendered. The 480p check displayed the main menu and the same mission panel with a 640 × 480 capture. The first 480p run showed a black boot screen during the check. The successful rerun used Write Color Buffers in the isolated emulator profile. See `work/ui/0.1.53-g24-layout.json` for the captures and coordinates.

## 0.1.52 combat HUD and menu layout

Both native paths that draw wingman names passed a spacing argument of 4.0 to `CAppText`. In the 720p Pincer Attack HUD, the resulting tracking of −5.44 px offset 5.12 px of VWF padding. Changing the argument to 8.0 at the two call sites produced −2.88 px tracking. Ailos Bade's visible width increased from 62 to 85 px and Fritz Bauer's from 63 to 88 px. Both names fit before the health readout. The patch changes two existing PPU instructions and uses an existing floating-point constant.

The connection dialogue uses the original G24 bitmap atlas. The HD font has 32 × 32 px glyph cells with 33 px tile pitch in eight 1024 × 1024 pages and one 1024 × 256 page. The 480p variant uses 24 × 24 px cells with 25 px pitch in five 1024 × 1024 pages. The glyphs share a baseline, with descenders and differences of one atlas row on some glyph outlines.

The Weapon Set rows display “Primary” and “Secondary”. The MS Change list uses the original full-width digit glyphs with its existing fixed tracking, preserving leading zeroes. Skill Up uses a word space before “Training” and four revised XMB column offsets for “Required EXP”. Pincer Attack displays “Wipe out foes. Save 50%+ of allies.” with 40 px of clearance inside the objective panel at 720p.

The objective readback matched the enemy defeat and minimum 50% allied survival conditions in all three original locales. Proofreading confirmed the skill labels, serial digits, controls, and objective in the production archive. Muted RPCS3 used a copy of the Zeon checkpoint in the isolated QA profile. The four menus and both wingman names also fit in the 640 × 480 captures. Some of the existing uneven spacing is visible in the 480p font. Captures and 720p coordinates are in `work/ui/0.1.52-pincer-layout.json`. The archive and executable audit is `work/source/user-layout/0.1.52-audit.json`.

## 0.1.51 variable-width font at 480p

The game stores the selected video configuration's resolution byte at `0x019abd1c` in its existing writable segment. The VWF padding for printable ASCII in fixed-width styles now uses three atlas units when that byte is 4, the disc's 480p mode. Other modes use the existing eight units. Measurement and drawing use the same rule. Two PPU stubs fit in the code segment padding. The game archive and other 21 disc files in each local variant match 0.1.50. The packaged executables are documented in `work/source/sd-layout/0.1.51-audit.json`.

In muted RPCS3 at 480p, the Scenario and Free Mission menu descriptions fit. Libyan Desert Sweep's briefing ended 24 pixels before the panel edge, and the Objective label left three pixels before its value. The game played the English tactical briefing and reached gameplay and the pause checklist. Some glyph spacing remains uneven at this size. In the 720p comparison, WO, GM and the briefing matched the 0.1.50 pixel bounds. The two runs and coordinates are in `work/ui/0.1.51-sd-layout.json`. Physical PS3 testing remains pending.

## 0.1.50 Free Mission roster and faction menu

**Accuracy review.** Compared every rank in the main table against the original Japanese label and matched the faction name to Earth Federation Forces in the glossary. The 0.1.49 roster screenshot shows Warrant Officer overlapping GM at the starting Federation base.

**Editorial review.** Shortened eight rank labels and recorded all 17 full names and their displayed forms in the glossary. The revised set measures 30–92 atlas pixels. Added the final “s” on page 28 of `game/interface/title2.tsb` using the existing menu lettering.

**Proofreading.** Reopened the three locale tables and verified the 24 rank changes, their keys and all surrounding strings. The archive comparison verified the three updated directory records, the appended tables, and the page 28 edit. The page keeps its 512 × 1024 dimensions and eleven mip levels. The 21 other disc files and both executables match 0.1.49. The archive readback is in `work/source/artwork-audit/0.1.50/combined-audit.json`.

Muted RPCS3 displayed the faction name in both selection states. After loading the isolated QA save in Offline Mode, the base roster left 76 pixels between WO and GM. The deployment roster left 38 pixels. Libyan Desert Sweep displayed its English mission list briefing and tactical caption, reached live gameplay, and showed the English pause checklist and equipment labels. See `work/ui/0.1.50-free-mission-layout.json` for the 720p evidence. Physical PS3 testing remains pending.

### 480p display check

The stock and patched disc identify 480 and 720 output modes in `PARAM.SFO`. Under RPCS3's 720 × 480, 4:3 configuration, the game requested resolution ID 4 and registered two 720 × 480 display buffers. The native screenshots are presented at 640 × 480. Write Color Buffers was enabled for the recorded test. [PARAM.SFO resolution mask](https://playstationdev.wiki/ps3/PARAM.SFO)

The production build showed clipped English descriptions on the Scenario and Free Mission menus. The first Free Mission briefing and its objective row also exceeded the available width. The Free Mission roster separated WO from GM, with other fields extending past the column or panel edge. Evidence and coordinates are in `work/ui/0.1.50-sd-layout.json`.

An isolated diagnostic removed the eight-unit ASCII padding in both VWF paths. The descriptions, roster and briefing fit, with visible overlap between neighboring characters. The diagnostic confirms that reducing the padding affects both layout and legibility. See the `0.1.50-sd-zero-padding-*.png` captures and `work/source/sd-layout/0.1.50-padding-probe/diagnostic.json`.

## 0.1.49 wingman pause display

**Accuracy review.** The wingman pause panels show the amount of supplies as a percentage. The 0.1.48 mission 167 capture showed the English label overlapping the wingmen's current command.

**Editorial review.** Changed “Resupply Rate” to “Supply” in the three locale tables. The label measures 64 atlas pixels, down from 147. The percentage remains beside the label.

**Proofreading.** In muted RPCS3, both Supply labels began at x=1071 and both Auto Battle labels ended at x=1061. The nine intervening pixels kept both labels readable. The 720p evidence is in `work/ui/0.1.49-pause-wingman-supply-layout.json`. Archive readback verified one string change per locale, the three directory pointers, and the unchanged 21 other disc files. Both executables match 0.1.48. Physical PS3 testing remains pending.

## 0.1.48 Zeon finale objective

**Accuracy review.** Compared the briefing objective and the two-line objective checklist against their Japanese sources and the mission briefing. The mass driver launches a projectile. The briefing requests interception of the approaching force, and the checklist requires defeating the enemy force.

**Editorial review.** Shortened the briefing objective to “Launch projectile. Intercept foes.” and clarified the checklist's first line as “Launch the projectile.” The briefing line went from 588 to 356 atlas pixels. The nine objectives in the same key family measure 170–366 atlas pixels.

**Proofreading.** Verified both strings in all three locale tables. The archive audit found three updated directory records and their appended tables. The other 21 disc files and both executables match 0.1.47. Physical PS3 testing remains pending.

Loaded the saved Zeon checkpoint in the production 0.1.48 build. With RPCS3 muted and GDB disabled, the new briefing objective ended at x=1081, leaving 88 px before the panel edge at x=1170. Both checklist lines also fit in the live pause menu under Clear Conditions. The frames and measured bounds are in `work/ui/0.1.48-zeon-finale-objective-layout.json`.

Reviewed all 297 distinct decoded pages from the nested briefing maps, pause maps, weapon icons, and intermission assets. The 701 source pages include duplicate portraits and templates. The lettering was already in English, including the eight localized tutorial screens. The 33 pages in the picture, marker, and presence assets also needed no translation. The contact sheets and page inventory are in `work/source/artwork-audit/0.1.48`.

## 0.1.47 tactical briefing artwork and maintenance notice

**Accuracy review.** Matched the briefing faction labels to Earth Federation Forces and Principality of Zeon in the glossary. Node 448 in `lang_file_jp01.xmb` describes the temporary withdrawal of the listed Gelgoog and its gear for maintenance. The original English “recalled for service” left the reason unclear.

**Editorial review.** The new notice reads “This suit and its gear are going in for maintenance.” It measures 576 atlas pixels against the old line’s 627. Both equipment list lines keep their original wording. The new faction lettering reuses the stock pixel style and stays inside each original atlas row.

**Proofreading.** Verified the notice in all three locale tables. The revised 512 × 512 BC3 page preserves all ten mip levels. The archive audit verified the unchanged bytes outside the three updated table pointers, the appended tables, and the briefing page. The decoded atlas and label bounds are in `work/ui/0.1.47-briefing-factions-atlas-layout.json`. This comparison is an atlas readback. Physical PS3 testing remains pending.

## 0.1.46 Zeon opening location captions

**Accuracy review.** Compared the two English location captions to the original 720p frames in `movie2/s_evc_52_000.pam`. The card for the Arabian Theater base was still visible at about 15.45 seconds in muted RPCS3 after the English caption had ended. The screenshot is in `work/ui/0.1.44-zeon-opening-card-timing-live.png`.

**Editorial review.** Matched the June 1 and Northern Arabian Peninsula caption to frames 65–239 and the Arabian Theater base caption to frames 303–471. The resulting cue times are 2.168–8.008 seconds and 10.110–15.749 seconds, with exclusive end times. The two English captions sit below the lettering baked into the original movie.

**Proofreading.** Confirmed the English text and positions against the reviewed cue file. The staged executable differs from 0.1.45 only at the two timestamp pairs. The movie assets match the original disc. The stock-to-build XMB audit counts 26,966 replaced Japanese references. The remaining 45 are 36 unused markers and nine spacing entries across the three locale tables. Physical PS3 testing is pending.

Muted RPCS3 displayed the date and location at a decoded time of 2.602 seconds, the blank gap at 8.208 seconds, and the base caption at 10.543 seconds. A separate pass through Zeon's opening mission captured the base caption on the frame matching 15.516 seconds of the original movie. These two samples cover both extensions to the former 11.180–15.210-second cue. See `work/ui/0.1.46-zeon-opening-cards-layout.json` for the cropped frames and coordinates.

## 0.1.45 mission headings

**Accuracy review.** Checked the 67 mission heading keys in each of the three locale tables. Compared the eight shortened headings with the Japanese source and their mission briefs. The Musai title identifies the target as a cruiser, with its light-cruiser class spelled out in the briefing. The four regional title variants keep their existing wording.

**Editorial review.** Shortened the headings to fit the stock 720p panel. The longest revised heading measures 328 atlas pixels against the estimated 330-pixel allowance. The heading that clipped in the Federation lunar briefing went from 424 to 325 atlas pixels.

**Proofreading.** Reopened all 24 replacements and checked the exact strings, keys, control characters and neighboring rows. The audit verified three archive index changes and their appended text tables. The 21 other disc files match 0.1.44. The 0.1.45 deltas are under `work/output/history`. Physical PS3 testing is pending.

Muted RPCS3 displayed “Breach the Final Defense Line” in both the mission list and briefing panel of the 0.1.46 finale preview. The visible title ends at x=1140 inside the briefing panel at x=1170 and at x=396 before the list divider at x=437. The screenshot and coordinates are in `work/ui/0.1.46-federation-lunar-heading-layout.json`.

## 0.1.44 mission briefing layout and credits

**Accuracy review.** Checked 98 multiline briefing entries in each locale against the 0.1.43 build. Compared the seven briefings that needed shorter wording against the Japanese. The other briefing changes retain every word and punctuation mark. The regional variations still distinguish reconnaissance from diversion and preserve the extra warning in the US and Korean jungle-base briefing. Haruki Tsuchiya's animator profile pairs the Roman spelling with the Japanese name in the source credits. [Animator profile](https://animecentrum.pl/osoba/haruki-tsuchiya) · [Fairy Tail episode credits](https://seesaawiki.jp/w/radioi_34/d/FAIRY%20TAIL)

**Editorial review.** Reflowed the briefings within their existing line counts and paragraph breaks. Shortened six terrain labels, keeping both terrain types and the location. Based on the captured mission panel and the game's font metrics, the revised briefing lines are at most 533 atlas pixels wide against an estimated allowance of 535. The six terrain labels are at most 262 atlas pixels wide against an estimated allowance of 300.

**Proofreading.** Reopened all 271 locale replacements and verified their keys, control characters, and surrounding strings. The credits update changes one row on page 30 in each campaign and preserves the page dimensions and mip levels. The decoded name and coordinates are in `work/ui/0.1.44-confirmed-staff-preview.png` and `work/ui/0.1.44-confirmed-staff-layout.json`. Thirteen staff name readings remain open. Both build folders are under `work/output/0.1.44`. Physical PS3 testing remains pending.

Muted RPCS3 reached Federation mission 116 through the finale preview. The reflowed briefing, shortened terrain label, and abbreviated ranks fit in the captured fields. The mission title extended past the heading panel in this build. See `work/ui/0.1.44-federation-lunar-layout.json` for the framebuffer evidence and coordinates.

## 0.1.43 campaign menu layout

**Accuracy review.** Compared the first Federation briefing, Libyan Desert location card, enemy label, and displayed ranks with their source rows. The location heading already displays “Libyan Desert”. The terrain value uses “Libya (Crags, Wasteland)” and retains both terrain types. The roster uses the standard abbreviations “1st Lt.” and “2nd Lt.” The briefing retains the Phantom Sweep Corps assignment and the main force it supports.

**Editorial review.** Replaced “Enemy Forces” with “Enemies”. Shortened the briefing's third line while retaining its line breaks. The edits apply to the five shared strings in each of the three locale tables.

**Proofreading.** Read back all 15 replacements across nine tables and checked the original keys, control sequences, and packed main-table order. Glyph widths estimated from the 0.1.42 captures fit the available fields. See `work/ui/0.1.42-federation-mission-layout.json` for the preceding build's overlap locations. Rendered verification of the revised text is pending.

The RPCS3 build is under `work/output/0.1.43/BLJS10050`. The hardware folder uses the same wrapped executable as 0.1.42 and the revised text archive. The archive audit verified all bytes outside the nine updated directory records and appended payloads. The other 21 production disc files match 0.1.42. The historical deltas in `work/output/history` reconstruct 0.1.42 from the stock extraction.

## 0.1.42 movie subtitles

Build 0.1.42 draws 701 English dialogue subtitles and 12 cards across 76 movie slots during playback. It uses the original video and audio. The build checks cue times against all 82 original movie timelines. It checks 101 portrait cues against their panel masks and reduces four font sizes to fit their existing positions.

Muted RPCS3 displayed English timed subtitles in the trailer, the Federation scenario introduction, and movies before and after the first Federation mission. The three campaign captures and subtitle bounds are in `work/ui/0.1.42-federation-scenario-live.json`. The `0.1.42` production archive scan parsed 548 XMB tables. Its 45 Japanese matches are 36 unused markers and nine ideographic spaces. Fourteen staff name readings remain open in the credits artwork.

## 0.1.41 staff credits

**Accuracy review.** Matched Katsuhiro Ishii's Japanese and English names in the Namco production-support credits. The *Ace Combat 04* developer event and game credits independently connect the Japanese name to the English spelling. Fourteen staff name readings remain open. [Kosodate Quiz credits](https://www.mobygames.com/game/246312/kosodate-quiz-my-angel/credits/playstation/) · [Dengeki developer event](https://dengekionline.com/data/news/2001/3/30/581c299e786d79aff4b8240e482cbdfd.html) · [Ace Combat 04 credits](https://gamefaqs.gamespot.com/ps2/452838-ace-combat-04-shattered-skies/credit)

**Editorial review.** Placed the English name in the original Bandai Namco Games row in both campaign rolls. Matched the surrounding lettering and shadow.

**Proofreading.** Inspected the decoded 150 × 16 px name, verified its row bounds, and checked both page 29 BC3 payloads at their original 1024 × 2048 dimensions and twelve mip levels. The archive comparison verified both payload changes and byte equality elsewhere. The other 21 disc files match 0.1.40. The PS3 hardware-test build uses the same wrapped executable as 0.1.40 and the revised archive. Physical PS3 testing remains pending.

**Playback check.** Muted RPCS3 with LLVM and the GDB server disabled accepted virtual-controller input, reached the native Federation credits through the opening-mission diagnostic, and later returned to the title screen. The log records the named XInput profile and contains no instances of the repeated interpreter warnings from 0.1.40. The check changes both the PPU decoder and debugger settings. It does not isolate which setting caused the earlier stall. The cast screenshot and bounds are in `work/ui/0.1.41-federation-credits-llvm.json`. Direct captures of the revised names and verification through normal campaign progression are pending.

## 0.1.40 staff credits

**Accuracy review.** Matched Sho Ishii to the Japanese and English B.B. Studio credit in *Kokoro Connect: Yochi Random*. BEC merged into B.B. Studio in 2011. Manga translator Marc Bernabé identified Tomoya Hirao by name and role after meeting the *Gundam Ace* editor in 2008. Fifteen staff-name readings remain open. [Kokoro Connect credits](https://www.mobygames.com/game/75004/kokoro-connect-yochi-random/credits/psp/) · [Bandai Namco company history](https://www.bandainamco.co.jp/en/about/history/corporate.html) · [Bernabé's 2009 account](https://marcbernabe.blogspot.com/2009/06/)

**Editorial review.** Placed each spelling on the original row. The two campaign rolls use the existing credits typography and shadows.

**Proofreading.** Inspected the decoded names at their original size, including the boundaries around both rows. The page 29 payloads retain their 1024 × 2048 dimensions and twelve mip levels. The full archive comparison verified both replacement payloads and byte equality elsewhere. The other 21 disc files match 0.1.39.

The local builds are `work/output/0.1.40/BLJS10050` for RPCS3 and `work/output/0.1.40/hardware/BLJS10050` for a PS3 environment that accepts debug APP SELF executables. The wrapped executable matches 0.1.39 by SHA-256. Physical PS3 testing is pending. The 0.1.39 archive and wrapped executable both reconstructed from their retained xdelta files and matched their recorded hashes.

The stock-disc XMB comparison found 9,029 replacements in JP, 9,015 in KR, and 8,922 in US. Each locale retains the same 15 references as 0.1.37, covering unused slots and ideographic spaces. The updated coverage report is `work/source/0.1.40-xmb-coverage.json`.

The muted Federation diagnostic reached the native roll and displayed the English cast and staff sections. The debugger captures bracketed the debugging rows, and the live window then stalled at the animation heading. The RPCS3 interpreter log repeatedly reports `MFFS` and `MTFSF` in `gi_setup`. The same warnings appear in the 0.1.39 diagnostic logs. Decoded artwork and archive readback verify both revised names. Direct runtime captures of the revised rows are pending.

## 0.1.39 staff credits

**Accuracy review.** Confirmed Masanori Fujimoto's spelling against the corresponding Japanese name and debugging role in the *Great Battle Fullblast* credits. Seventeen distinct staff name readings remain open. [Great Battle Fullblast staff](https://www.mobygames.com/game/253719/great-battle-fullblast/credits/psp/)

**Editorial review.** Kept the original debugging credit order, placement, type size, and shadow in both campaigns.

**Proofreading.** Inspected the decoded credit row and verified both page 29 BC3 payloads, retaining their 1024 × 2048 size and twelve mip levels. The remaining archive bytes and the other 21 disc files match 0.1.38. Muted RPCS3 displayed the English debugging credit for Masanori Fujimoto in both native rolls using the credits diagnostic. The Federation run also captured Yumi Yoshida in the animation credits. The Zeon run captured the English cast order, Kyouhei Terui in environment modeling, and Kazutaka Ohashi in environment props. See `work/ui/0.1.39-campaign-credits-live.json` for these 720p samples. The standard campaign finale transitions and retail PS3 playback still need direct checks.

The 0.1.38 late tutorial diagnostic displayed the Federation and Zeon pilot-selection screens and the opening Zeon customization screen at 720p. The pilot-selection screens displayed Rob Hartley and Hilde Nietzsche alongside their mobile suits, with the deployment prompt fitting below each panel. Those three captures bring the runtime coverage to all eight translated tutorial images. Their coordinates are in `work/ui/0.1.38-late-tutorial-live.json`. The 0.1.39 archive contains the same tutorial payloads. Standard campaign progression still needs direct playthroughs.

### PS3 hardware test folder

`work/output/0.1.39/hardware/BLJS10050` contains the translated disc for a PS3 environment that accepts debug APP SELF (fSELF) applications. The package uses the original title ID and application version `01.00`. The tool stages the disc in a separate folder and links the 21 other disc files to the verified English build. [PSL1GHT fSELF source](https://github.com/ps3dev/PSL1GHT/tree/f649a08fd536a9e27c08c7db2d93a2d7ee4c3bbe/tools/fself) · [fSELF format](https://playstationdev.wiki/ps3/SELF_-_SPRX#fSELF)

The original SELF supplies its SDK version list and application metadata. The packer restores that list and its name outside the file-backed program segments, then verifies the embedded ELF, program headers, segment descriptors, and control digest. The static audit recreated the five VWF hooks and 44 translated system strings from the stock ELF. All five file-backed program headers and their bytes match the emulator build. The receipt is `work/source/hardware-test/0.1.39/static-audit.json`.

Muted RPCS3 booted the wrapped executable through the English Scenario menu and into the opening Federation mission. The game showed its normal failure result while left idle. Retry restarted the mission and displayed English location, radio, and live combat subtitles. See `work/ui/0.1.39-fself-rpcs3-smoke.json` for the 720p captures and coordinates. A second packaging run reproduced the wrapped executable byte for byte.

Physical verification still covers the console loader and firmware configuration, VWF rendering in each output mode, seeking within the rebuilt archives, decoding the subtitled PAMFs, and the normal game-data and save-data flows. The test folder includes the production mission records and campaign transitions.

The local packer was compiled from PSL1GHT commit `f649a08fd536a9e27c08c7db2d93a2d7ee4c3bbe`. Use the same `fself` executable or a build of those sources to reproduce the folder.

```powershell
python tools/package_ps3.py work/output/0.1.39 work/source/BLJS10050 work/output/0.1.39/hardware --fself work/source/hardware-test/psl1ght-f649a08/fself.exe --write
```

## 0.1.38 staff credits

**Accuracy review.** Confirmed Kyouhei Terui in *Tokyo Mirage Sessions ♯FE* field design, Kazutaka Ohashi in *Million Classic* 3D design, and Yumi Yoshida in *SD Gundam Sangokuden Brave Battle Warriors* in-between animation. The credits pair the same Japanese spellings with related roles. Eighteen distinct staff name readings remain open. [Tokyo Mirage Sessions staff](https://kyoto-report.wikidot.com/tokyo-mirage-sessions) · [Million Classic staff](https://www.mobygames.com/game/73295/million-classic/credits/playstation/?autoplatform=true) · [SD Gundam Sangokuden staff](https://keyframe-staff-list.com/staff/56e70d977921dc4feca82315ad403412b47d687a35fa6ca1)

**Editorial review.** Used the attested spellings in the original three rows of both campaign rolls. Matched the existing letter size, alignment, and shadow.

**Proofreading.** Reopened the changed BC3 artwork at full resolution. The two affected pages in each roll retain their 1024 × 2048 dimensions and twelve mip levels. Readback matched the four authored texture payloads and every archive byte outside them. The other 21 disc files match 0.1.37. Playback of the credits in both campaigns remains open.

The 0.1.38 archive contains the same Zeon tutorial and movie payloads tested with the 0.1.37 intermission diagnostic. The test used the `Gundam QA` profile and a diagnostic clear trigger for the opening mission. The opening and journal movies displayed English subtitles, and tutorial images 11 and 12 rendered in the original 720p panels. See `work/ui/0.1.37-zeon-opening-tutorial-live.json` and the adjacent subtitle records.

## 0.1.37 regional text corrections

**Accuracy review.** Matched 27 stock KR and US strings by XMB node and key to the corresponding Japanese entries and reviewed English. These include eight US preset chat lines, ten US mobile-suit names, one US Analog Stick label, and four match help prompts in each of the KR and US tables. The preset rows now convey the original calls about depleted ammo, resupply, and holding position.

**Editorial review.** Used the existing roster, control, and chat wording from the Japanese-language build. The stock strings in 18 `$code_presence_*` entries are retained at the game's presence interface. Three US test-unit labels keep their stock debug identifiers. Three other entries already match their English equivalents.

**Proofreading.** Verified all 27 replacements and the keys of every string in the three changed tables. The US main table retains the original order and two-byte string separators. `game.arb` changes only at three directory records and the appended replacement payloads. The other 21 disc files match 0.1.36. The Japanese scan still finds only unused markers and spacing records. The patched chat list and match help still need in-game verification.

The staged production build displayed the English title and Free Mission faction selection in muted RPCS3. The Federation description fits the visible panel. The capture and screen bounds are in `work/ui/0.1.37-free-mission-live.png` and its adjacent JSON.

The review file is `work/translation/en/regional-stock.en.json`. Use `tools/build_xmb.py` with `--regional-overrides` to apply it during a full rebuild. To reproduce the incremental build with the existing media and executable, use `python tools/build_xmb.py work/source/retired-0.1.36 work/source/title-stage/0.1.37 --update-build --regional-overrides work/translation/en/regional-stock.en.json --write`.

## 0.1.36 staff name readings

**Accuracy review.** Confirmed 12 spellings against related game and animation credits. These cover five designers and artists, four BEC staff members, two publishing and production credits, and one Sunrise coloring credit. Several names recur under more than one design role. Twenty-one distinct name readings remain open. [Gundam model and motion credits](https://www.mobygames.com/game/202412/kido-senshi-gundam-senshitachi-no-kiseki/credits/gamecube/) · [Super Robot Wars T quality assurance](https://www.mobygames.com/game/124005/super-robot-wars-t/credits/playstation-4/) · [Soul Eater staff](https://www.mobygames.com/game/145670/soul-eater-battle-resonance/credits/ps2/) · [Sunrise coloring credit](https://keyframe-staff-list.com/staff/b2d6f655f1173ed8b8f2ccd40d9ef29ea3034ecc46444bca)

**Editorial review.** Applied the documented English spellings to 16 credit rows per faction. Matched the existing letter size, alignment, and shadow in both rolls. The original staff order and repeated assignments are preserved.

**Proofreading.** Decoded the changed BC3 rows at full resolution. The credits pages use their original 1024 × 2048 dimensions and twelve mip levels. Full archive readback matched all six authored payloads and every byte outside those pages. The other 21 disc files match 0.1.35. See `work/ui/0.1.36-confirmed-staff-preview.png` and its layout JSON. Campaign credits playback and retail PS3 testing remain open.

Compared the original and 0.1.35 XMB tables by string node. The remaining 45 Japanese references are 36 unused slots and nine ideographic spaces across the three locales. A second check of the 51 regional matches flagged in the build manifest found three that already match the English wording and 48 with different ASCII text. Eight of the latter are US preset chat phrases whose placeholders change the intended message. They still need direct replacements and an in-game check.

## 0.1.35 intermission tutorial images

**Accuracy review.** Checked 108 text placements in the eight tutorial screenshots against the original lettering and the live menu translations. Matched faction-specific pilot names, ranks, and mobile suits to the glossary. The Syrian Desert screenshot carries the location in its heading, so the terrain row can say “Rocky Peaks, Wasteland” and fit beside that heading’s mission count. The Sunrise credit uses the verified spelling Akihiro Morita. Thirty-three staff name readings remain open. [Sunrise staff credit](https://www.mobygames.com/game/59035/another-centurys-episode-3-the-final/credits/ps2/)

**Editorial review.** Retained the original highlighted entries, roster order, stats, and control prompts. Matched the live menu language for equipment and pilot selection. Used narrower lettering where needed to keep small labels legible within their source boxes.

**Proofreading.** Reopened and inspected all eight BC1 textures with the original 1024 × 512 size and eleven mip levels. The archive audit verified the exact eight tutorial payloads and both copies of the revised staff credit. All other archive bytes and the other 21 disc files match 0.1.34. Decoded previews and coordinates are in `work/ui/0.1.35-tutorial-readback.png` and `work/ui/0.1.35-tutorial-readback-layout.json`. The original event triggers and retail PS3 playback still need direct checks.

The cinematic artwork review covered 347 texture pages from 41 populated assets. The readable status overlays already use English. A worn container decal is too degraded to transcribe. The portrait and icon inventory also decoded 1,100 pages. The sampled pages show layered portraits, frames, and symbols.

The original intermission table links `event_image02` and `03` to Federation event `sr001`, `04` to `sr002`, and `05` to `sr008`. On the Zeon side it links `10` and `11` to `sz000b`, `12` to `sz002`, and `14` to `sz007`. The turn event tables place the first two pairs after the opening missions, Federation `100` and Zeon `150`.

The packaged 0.1.35 build displayed the English title at 1280 × 720 in muted RPCS3, entered the Scenario difficulty menu, and played the prologue with a visible English subtitle. The Federation opening then displayed the English date and terrain underneath the source card. Runtime captures and measured text bounds are in `work/ui/0.1.35-title-live.png`, `work/ui/0.1.35-prologue-subtitle-live.png`, `work/ui/0.1.35-federation-opening-card-live.png`, and their adjacent JSON files.

The smoke test reached the first Federation mission and its failure screen. It ended before a mission clear, so the translated intermission images still need runtime verification.

The later 0.1.37 diagnostic used a shorter clear condition to enter the original intermissions. RPCS3 displayed the English Federation debrief, the post-mission subtitle, and tutorial pages 02, 03, and 04 at 720p. The captures and element bounds are in `work/ui/0.1.37-federation-opening-tutorial-live.json`. The Zeon test captured pages 11 and 12. The 0.1.38 preview captured the other three, pages 05, 10, and 14. The ordinary campaign clear conditions still need runtime checks.

## 0.1.34 title artwork and save-data icons

**Accuracy review.** Matched the English title to the disc’s bilingual title treatment. Used “Sotsu Agency” on the older copyright texture, where the original Japanese uses the earlier company name. Matched Takeshi Mukai and Keiko Hori to their other credits. Thirty-four staff name readings remain open. [Sotsu history](https://www.sotsu.co.jp/en/corporate) · [Takeshi Mukai](https://keyframe-staff-list.com/staff/mai-hime) · [Keiko Hori](https://www.mobygames.com/person/743609/keiko-hori/)

**Editorial review.** Used the same lettering on the title screen, the disc and cache images, and all six save-data icons. Placed the shorter treatment on faction icons above the silhouettes and clear of the emblems. Recovered the original background colors in the areas previously covered by the Japanese title.

**Proofreading.** Reviewed the decoded title and credit pages, both foreground images, the disc and cache icons, and all six save icons. The in-game logo uses the original 1024 × 256 BC1 page and eleven mip levels. The older copyright uses the original 512 × 32 BC3 page and ten mip levels. The replacement save icons fit within their original archive slots and keep the same data offsets and background images. Asset previews and pixel coordinates are in `work/ui`.

The archive audit verified all six edited texture pages and all six save-icon payloads. It confirmed every byte outside the expected game archive ranges, all four shell replacements, and the 17 reused disc files. The variable-width font still uses the modified executable. In-game title rendering, native save-data rendering, campaign credits playback, and retail PS3 compatibility remain open for this build.

The interface review located eight tutorial screenshots in `game/interface/intermission_event` with Japanese labels embedded in the pixels. The English strings and their 108 placements are in `work/translation/en/textures/intermission-tutorial.json` for the next texture pass. The samples include mission selection, loadout, and support-pilot deployment screens for both campaigns.

## 0.1.33 staff credits

**Accuracy review.** Matched the five shared staff pages to the original artwork. Cross-checked credited staff against bilingual credits and publisher records. The English role labels cover programming, design, sound, production, quality assurance, animation, and publishing. Kept 36 names in their original spelling where the reading remains unconfirmed. [Bandai Namco staff profile](https://www.bandainamcoent.co.jp/corporate/bnours/nours/vol46/pdf/46_03_09.pdf#page=4) · [Valtone team](https://valtone.com/about_en.html) · [Bandai Namco sales staff](https://www.mobygames.com/game/59491/summon-night-granthese-horobi-no-tsurugi-to-yakusoku-no-kishi/credits/ps2/)

**Editorial review.** Used a consistent two-column layout and preserved the original English headings, credit order, and company affiliations. Kept the original artwork for each name awaiting confirmation.

**Proofreading.** Reviewed 86 English role labels, 176 name and organization credits, and the 40 original name occurrences. The archived pages match all ten authored BC3 payloads and preserve the 1024 × 2048 dimensions and twelve mip levels. A full comparison found identical archives outside the replaced page ranges. The movie archives and the other 19 disc files were reused unchanged. Decoded previews and their page coordinates are under `work/ui`. Campaign playback and retail PS3 validation remain open.

Ten contact sheets cover all 718 decoded top-level interface pages outside the two credits assets. This review found Japanese lettering in the active title logo and a copyright credit in the older title archive. The disc, cache, and all six save-data icons also contain Japanese title artwork. The inventory folder `work/source/movie-cinematic-review/0.1.33/interface-inventory` contains the shell contact sheet and 989 decoded pages from briefing, map, intermission, and related interface assets.

The English title logo has a staged 11-mip BC1 texture and a preview in `work/ui/0.1.34-english-title-preview.png`. Matching red logo previews are staged for the disc icon, the two foreground images, and the cache icon. The faction save-data logos need separate artwork review because they share pixels with emblems and backgrounds.

## 0.1.32 campaign cinematics, trailer, and closing credits

**Accuracy review.** Matched dialogue to the original mission captions and reviewed additional readings against the disc audio. Included both versions of the Universal Century opening, the Federation and Zeon journals, the countdown, and the late campaign cinematics. A second audio pass recovered additional orders and replies. Marked uncertain readings and estimated timing in the English movie files.

**Editorial review.** Kept character names, unit names, and military phrasing consistent with the campaign glossary. Fit the final duel's dialogue within the original cockpit masks. In the placeholder footage already present on the disc, placed the English production notes and dialogue where both could be read.

**Proofreading.** Checked 345 dialogue cues and six on-screen text translations across 28 movie slots. Archive readback confirmed the new payloads and the unchanged entries. Each remux preserves MPEG-2 stream attributes, decoded frame count, PAMF sequence timestamps, and original audio. The title-screen idle trailer displayed “Change formation.” in muted RPCS3. The capture and its coordinates are in `work/ui/0.1.32-title-trailer-runtime.png` and `work/ui/0.1.32-title-trailer-layout.json`.

Of the six disc slots without English subtitles, five yielded no speech in a second detection pass. The sixth, `movie2/s_evc_06_000.pam`, contains a brief sound for which channel-by-channel recognition produced inconsistent results. Sampled video frames showed no localizable text in the six clips. The coverage record and raw detection logs are in `work/source/movie-cinematic-review/0.1.32`.

Both credits archives contain English page 32. Only the two compressed page payloads changed in `game.arb`. Both pages preserve their dimensions, mipmaps, descriptors, logos, and licensing artwork. Five shared staff pages remain open, along with campaign credits playback, other interface lettering, and retail PS3 validation. [Producer name spellings](https://raido.moe/staff/ps3/ps3_mobile_suit_gundam_target_in_sight.html) · [Publisher name history](https://www.bandainamco.co.jp/en/about/history.html)

## 0.1.31 cockpit scenes and title credit

**Accuracy review.** Matched short cockpit and radio exchanges to mission tables `0100`, `0102`, `0104`, `0150`, `0152`, `0153`, `0156`, `0157`, `0158`, and `0161`. A second pass on the original PCM clarified the Federation pursuit order, the Zeon commander's warning, and the replies addressed to Ailos and Tatiana. The subtitle starts inside a few continuous exchanges use estimates from the recognition timestamps.

**Editorial review.** Followed the original speaker panels. Broke long radio orders at phrase boundaries and kept names and ranks consistent across both factions' versions of the same exchanges.

**Proofreading.** Verified 55 cues across 23 PAMFs, including 45 cues positioned inside the approved opaque regions of 20 masked movies. All 23 preserve the source audio, decoded frame count, and PAMF sequence timestamps. The build has 48 of the 82 movie slots with English subtitles.

The English title credit occupies the same position in muted RPCS3. Its DXT5 page retains the original dimensions and ten mip levels. A binary comparison of `game.arb` against 0.1.30 showed changes confined to page 59 of `game/interface/title2.tsb`. The cast pages remain included. The remaining shared staff pages, texture lettering, campaign playback checks, and retail PS3 validation are open.

## 0.1.30 Zeon opening, campaign films, and cast credits

**Accuracy review.** Matched dialogue from eight films to mission tables `0108`, `0109`, `0111`, `0113`, `0117`, `0150`, `0152`, and `0161`. A second stereo pass recovered the latter halves of the New Yark and Federation Augusta scenes, the exchanges around the Efreet's startup, and the colonel's withdrawal order. A short name call near 60 seconds in the Efreet film needs a separate audio check. Several late cue starts in the Federation Augusta film are estimated.

**Editorial review.** Kept the glossary's faction, operation, and character names across the two campaigns. Split speakers, shortened radio orders, and preserved the unfinished lines in Cherie's conversations. The two Zeon opening cards have English below the original art.

**Proofreading.** Checked 150 dialogue cues and two cards. Readback confirmed all eight rebuilt PAMFs keep the original audio, decoded frame counts, and start and end sequence timestamps. In muted RPCS3 the Zeon opening autoplay diagnostic displayed the final English order and returned to the title. The build has 25 of the 82 movie slots with English subtitles. The comparison still needs to establish which unsubtitled clips contain speech or Japanese lettering.

Both credits archives now contain English page 33. The only byte changes in `game.arb` are inside the two compressed page payloads. The file size, entry table, TSB descriptors, and twelve mip levels per page match the source build. Muted RPCS3 reached the title with the patched cast assets. Both campaign credits sequences still need direct playback checks. The six shared staff pages are in review and the credits catalog records draft spellings from related game credits and publisher records. [Mobile Suit Gundam: Crossfire credits](https://www.mobygames.com/game/46485/mobile-suit-gundam-crossfire/credits/ps3/) · [Bandai Namco appointments](https://www.bandainamco.co.jp/releases/images/3/49578.pdf#page=8)

Normal campaign triggers and retail PS3 playback remain unverified. The local build uses the previously tested variable-width executable for RPCS3.

## 0.1.29 opening and campaign cinematics

**Accuracy review.** Compared two local speech recognition passes with the disc captions for the Federation opening, the Aden launch, and the jungle withdrawal. The second pass recovered the whispered “Varuna's Tears” and the dialogue late in the launch. The Belfast hangar conversation has no matching entry in the extracted mission text, so its English comes from the film audio and the scene. The brief opening call at 82 seconds appears in both audio passes. Its speaker is uncertain. The early company report uses an estimated start. The unconfirmed short reactions are recorded in the review files.

**Editorial review.** Split adjacent speakers where recognition had merged their lines. Matched operation names, ranks, units and character names to the glossary. Retained the source cards on each side of the frame and placed English radio dialogue above them while both information tracks are visible. Confirmed 11 cockpit cues fit the opaque areas of three original masks.

**Proofreading.** The eight added films contain 74 English cues. The revised opening contains 25 dialogue cues and four card fragments. Readback verified the original frame count, sequence timestamps and audio in all nine rebuilt films. The local build has 17 movie slots with English subtitles. The movie update reuses the other 20 extracted disc files by hardlink. The credits translation and timing uncertainties remain separate for review.

Muted RPCS3 displayed the recovered Command acknowledgment and later dialogue from the revised opening in a title autoplay diagnostic. It returned to the title prompt. The positioning of simultaneous spoken and card text is recorded separately in the decoded frame preview. The normal scenario trigger and retail PS3 playback still need testing.

The Federation and Zeon credits use seven lettering pages per faction in `game/interface/end_back_eff.tsb` and `game/interface/end_back_zeon.tsb`. Pages 27 through 32 have identical pixels. Page 33 moves each faction's cast to the top. The texture index records the alpha bounds, and `work/translation/en/textures/credits.json` contains 92 role and company labels, 18 named cast pairs, and ten additional voice credits. Remaining staff spellings and replacement artwork still need review. [Game credits reference](https://www.mobygames.com/game/240497/mobile-suit-gundam-battlefield-record-uc-0081/) · [Cast readings](https://gundam.fandom.com/wiki/Mobile_Suit_Gundam%3A_Battlefield_Record_U.C._0081)

Both English cast pages are staged as BC3 TSB replacements with the original twelve mip levels and faction order. Decoding the two outputs verified the artwork and confirmed the adjacent pages and descriptors match the original files. The cast pages are ready for a subsequent credits build.

The retained 0.1.28 movie deltas use the original archive entry boundaries. The native xdelta decoder reconstructed both archives and matched their recorded SHA-256 hashes. `tools/movie_delta.py` records unchanged payload bytes as source-copy windows and includes a checksum for every target window. [VCDIFF specification](https://www.rfc-editor.org/rfc/rfc3284)

## 0.1.28 cinematics

**Accuracy review.** Matched 52 timed cues in eight cinematics to the original captions in mission tables `0102`, `0104`, `0108`, `0150`, `0153`, `0157`, and `0167`. A fresh pass over the correctly decoded PCM separated the two sentences at 6–11 seconds in `zm_c_04` and recovered the full last call in `s_evc_73_001`. The final 98 seconds of the Zeon ending film contained no additional detected speech. The separate credits overlay still needs review.

**Editorial review.** Preserved the contrast between Fritz's frustration and Ailos's composure, Hugues and Carter's exchange about trust, and the cadence of the closing reflection on Varuna's Tears. Split adjacent speakers into separate cues where recognition had combined them. Set the 19 cues in `s_evc_71_001`, `s_evc_73_001` and `um_c_12` in the opaque areas of the cockpit masks.

**Proofreading.** Reopened all eight remuxes and checked the decoded PCM or original AC-3, source sequence timestamps, MPEG-2 stream attributes and frame counts. Checked all 19 portrait cues against the original pixel masks with padding for their outlines. Kept the same archive order and assets for the 102 entries outside the new replacements, including the existing Federation opening pilot. The executable, text archive, and game-list metadata match 0.1.27. Captures from decoded clips are in `work/ui/0.1.28-belfast-movie-preview.png` and `work/ui/0.1.28-masked-cinematic-preview.png`.

Muted RPCS3 played the Belfast clip via a diagnostic copy of the title autoplay slot. It displayed the last radio order and returned to the title prompt. The packaged build keeps the Belfast clip in its original campaign slot. The captured subtitles and their regions are in `work/ui/0.1.28-belfast-runtime-layout.json`. The campaign trigger, masked-scene playback and retail PS3 playback remain open.

The source review folder contains a revised Federation opening draft with 24 dialogue cues and four separately positioned card fragments. A decoded frame confirms that the date and terrain captions can stay visible while the radio line appears above them. Timing for the first report and parts of the attack still needs review. This draft has yet to enter a test build.

## 0.1.27 roster, settings and loadout

**Accuracy review.** Reviewed 326 JP roster and HUD rows, 324 JP settings and loadout rows, and 65 reused Phantom Sweep dialogue rows. Compared the dialogue against the reviewed `jp04_0001` copy and the available lines in `jp04_0020`. Checked the prompts assembled from part quantities, equipment names and rank labels against the intermission Lua. Read the alternate regional Japanese verbatim where it differs, including full rooms, parental controls and restarting a mission. Identified generic placeholders by exact source spelling and a unique matching main-table key.

**Editorial review.** Used established pilot and unit names in the roster, concise HUD labels, and short radio calls. Matched the full-armor 7th Gundam variants and retained the distinct RX-81 variants. Preserved stock ASCII status values in the regional tables. [Battlefield Record roster](https://gamefaqs.gamespot.com/ps3/958883-mobile-suit-gundam-battlefield-record-uc-0081/faqs/61945) · [Bandai GM nomenclature](https://manual.bandai-hobby.net/?freeword=MG&page=8)

**Proofreading.** Verified the original control sequences, node keys and glyph coverage in both SD and HD fonts. Archive readback verified 2,101 new references, including 92 KR and 70 US placeholders. The build contains 9,982 authored XMB rows and 27,036 localized references across 420 tables. Each locale retains three full-width spacing records and the twelve CAP values marked unused in the source. Extended menu layouts, playable movies beyond the subtitle pilot, text in textures and retail PS3 testing remain open.

Muted RPCS3 with Japanese system language displayed Reset Settings, Music, Sound Effects, and Voices and Movies. The first Controls capture showed the camera and radar label under the L2 icon. The final build renders the full “Recenter / Toggle Radar” label at 235 px, with a 24 px gap before the icon. The screen regions are in `work/ui/0.1.27-settings-layout.json`.

The stereo channel mix recovered five early calls and a later reaction missing from the Federation opening subtitle pilot. Their disc caption IDs and estimated times are in `work/source/movie-opening-audio-review/timing-review.json`. The film index in the same folder compares the 541 recognized segments across 82 clips with the original mission tables and proposes links for manual review. The Belfast cinematic `movie2/s_evc_09_000.pam` has twelve timed English lines matched to the original mission script. Its local remux preserved the source PCM and sequence timing. It is staged for in-game review, and 0.1.27 retains the existing opening pilot.

The bilingual title logo comes from the DXT1 texture on page 57 of `game/interface/title2.tsb`. The English start prompt comes from page 58. Their rendered regions and source dimensions are recorded in `work/ui/0.1.27-title-texture-layout.json`.

## 0.1.26 mission information

**Accuracy review.** Reviewed the 964 JP source entries remaining in the mission table, including 99 objective entries. The 503 distinct texts also cover full briefings, short victory conditions, enemy lineups, location details, mission titles and command descriptions. Compared 243 distinct node-level differences per regional table. The KR and US entries sometimes call for reconnaissance where JP calls for a diversion, and the two tables occasionally change map names, time limits, victory conditions or the enemy units disclosed.

**Editorial review.** Used established campaign and equipment names, including Operation Varuna's Tears, Southeast Asia Command, the Efreet Nacht and the 7th Gundam. Kept the directives concise while preserving the first-person voice in the late Zeon briefings. The repeated dash entries use an ASCII dash. Regional entries that explicitly say there is no condition use “None.” [Campaign and mission reference](https://gamefaqs.gamespot.com/ps3/958883-mobile-suit-gundam-battlefield-record-uc-0081/faqs/57672)

**Proofreading.** Verified all original control sequences and supported glyphs. Archive readback matched 2,916 new lines, including eight General Setting labels in each locale. The three mission tables contain no Japanese. Other language tables match 0.1.25. The build has 9,201 authored XMB rows and 24,935 localized references across 417 tables. The JP text tables retain 727 Japanese references, including 65 in `jp04_0002` and the 12 caption entries marked unused. The movie archive, executable and game-list metadata match 0.1.25. Retail PS3 testing remains open.

Muted RPCS3 with Japanese system language displayed all eight English General Setting labels. The longest rendered label occupied 241 px and ended before the Normal and Reverse choices. The reset-settings label is still Japanese in this build. The mission text was verified by archive readback and needs rendered layout checks. See `work/ui/0.1.26-general-settings-layout.json`.

## 0.1.25 equipment and menu help

**Accuracy review.** Read all 626 JP rows covering 505 distinct source texts. Matched the equipment grades and stat changes to the game's terminology and checked movie title names against the campaign glossary. Reviewed 113 differing source rows per regional table. In each locale, 55 rows differ only by an omitted sniping note and 42 only by an omitted shield guard grade. Fourteen other regional differences include added charge-time details, different unit descriptions, and different chat settings. The two already-English labels per locale retain their original text. [Game stat reference](https://wikiwiki.jp/ps3-gundam/パーツ)

**Editorial review.** Used consistent descriptions for repeated equipment text, the same AP, CAP and GEN terms as the loadout, and direct instructions for settings and menu actions. Preserved variant suit names and the campaign wording of movie titles.

**Proofreading.** Verified the original control sequences and supported font glyphs for all 848 authored rows. Archive readback matched 626 JP, 624 KR and 624 US text changes and confirmed that the other language tables match 0.1.24. The build contains 7,743 authored XMB rows and 22,019 localized references across 417 tables. Of 9,044 original Japanese references in the JP tables, 1,699 remain.

Muted RPCS3 with Japanese system language displayed the camera-angle and vertical sniping camera help in English. The longer sample occupied 456 px in the 720p options footer and stopped before the button icons. The settings labels above the footer are in `jp01`, which still contains Japanese in this build. The capture regions are in `work/ui/0.1.25-options-help-layout.json`. Equipment and movie gallery layout checks are still open.

The working files for eight General Setting labels and 99 JP mission objectives entered 0.1.26. The objective file includes 47 alternate entries for each of the KR and US tables, preserving their deadlines, escort targets and victory conditions.

## 0.1.24 turn-event review

**Accuracy review.** Compared all 81 untranslated turn-event notices with their Japanese source and checked the linked commands, unit assignments, mission restrictions and rewards. The notice at `jp01:84` refers to Lt. Hugh Carter. Capt. Hugues Courand is the pilot named in the adjacent RX-81 notices. The General promotion notices retain their faction-specific reward names. The Federation notice at `jp01:1152` names General Revil's Cap across all three source locales. The corresponding display name for the reward in the regional inventory still needs an event-to-item check.

**Editorial review.** Matched 26 command unlock notices to their menu labels and used the mission names from nine linked title rows throughout the equipment notices. Coordinated Attack uses a different Japanese label in the KR and US tables. Its shared event key and unlock description identify the same command. The player now sees the same name for the unlock and the command in each locale.

**Proofreading.** Checked all 116 distinct JP entries and both alternate KR and US labels. Preserved source line breaks and formatting tokens. Compared names with the glossary and inventory text. The notice window and command menu still need rendered width checks.

Archive readback matched 348 new references and confirmed that all language tables outside the six edited tables were byte-identical to 0.1.23. The build contains 6,895 authored XMB rows and 20,145 localized references across 417 tables. The JP tables retain 2,325 Japanese references, including the 12 caption entries marked unused. The remaining movies, texture text and PS3 hardware checks are open.

The first 0.1.24 boot failed while loading a texture from a folder built with uppercase ISO 9660 filenames. After restoring the original Joliet names, the build reached the English main menu in muted RPCS3 with Japanese system language. The builder now restores those stock paths from either extraction. The capture is in `work/ui/0.1.24-verified-runtime/20261211-081424-843084/buffer-1-y145-300.png`.

## 0.1.23 test build

Completed the between-mission text in the Federation and Zeon campaigns and the Free Mission introductions. Archive readback confirmed all 465 text events and their 453 distinct XMB references in JP, KR and US. The new Zeon events cover the Efreet Nacht recovery, the jungle base aftermath, the Augusta diversion, the launch at Aden and the final lunar briefing. The Free Mission recruit and mercenary introductions are also translated.

The inventory pass adds 369 JP labels for weapons, modification parts, equipment and built-in armament. Forty-eight corresponding keys have different names in both KR and US. The build translates those differences explicitly. For example, `jp00:532` names General Revil's Cap, while the KR and US tables at that key name the Fb Vernier Pod modification. Equivalent forms such as GM in kana and Latin lettering use the same English. The region tables' generic placeholder names for some mobile suits remain a separate audit. [Battlefield Record weapons](https://wikiwiki.jp/ps3-gundam/武装) · [Battlefield Record parts](https://wikiwiki.jp/ps3-gundam/パーツ)

The build contains 6,777 authored XMB rows and 19,797 localized references across 417 tables. Readback verified 1,770 new localized references. The JP tables have 2,441 remaining Japanese references, including inventory and UI strings, unlock notifications, and the twelve caption entries marked unused. The local index `work/source/turn-event-text-index.json` identifies 81 distinct untranslated `jp01` references linked by turn events. The 720p radio checker found zero estimated overlaps across 5,216 rows. Inventory and between-mission windows require their own rendered layout checks. Remaining movies, text embedded in textures and real PS3 hardware compatibility are open.

The muted RPCS3 test with Japanese system language opened the Qt dialog with `Enter Pilot Name` and `Player`. After confirming it, the game rendered `Create a new save.` and opened RPCS3's separate `New Saved Data` selector. The test stopped at that selector before creating a save. The introduction and loadout labels were verified by archive readback and still need a rendered check. Capture coordinates are in `work/ui/0.1.23-qt-pilot-name-layout.json` and `work/ui/0.1.23-free-mission-save-layout.json`.

## 0.1.22 test build

The remaining 406 shared character radio rows complete `caption0000.cap`. Readback matched English for all 886 cue references in JP, KR and US. The 720p checker estimated zero overlaps across 5,216 mission and shared radio rows using the measured mission HUD width.

Reviewed all 212 Federation intermission events and the start of the Zeon campaign. The first 240 events in scene order are complete, and four later Zeon events reuse the translated help panels. Readback matched those 244 events, which use 232 distinct XMB references. Continue at row 240 in `work/source/review-intermission-0240.json`. The intermission windows need their own rendered fit check. The mission HUD estimator does not measure those windows.

RPCS3 played the subtitled Federation opening and reached the first playable mission. The shared damage warning at `lang_file_jp04_0000.xmb:472` displayed within the radio HUD. The test run ended at the mission failure screen before the intermission. Captures and HUD coordinates are in `work/ui/0.1.22-campaign-layout.json`.

The item lists and between-mission rewards now use the same terms for Underwater Combat Gear, LA Missile L Mod and ST Gatling S Mod. The JP inventory names and game parts reference identify the RX-81 variants as LA and ST. KR and US use different abbreviations at the same keys, and the reward message uses the JP forms in every locale. The build uses LA and ST across all three regions. [Battlefield Record parts reference](https://wikiwiki.jp/ps3-gundam/パーツ)

Archive readback verified 1,923 new localized references and checked all 5,643 CAP cues with Japanese text links. The rebuilt JP, KR and US tables contain reviewed English for 5,631 distinct linked references. The other 12 rows are marked unused in the source and retain their original text. Runtime reachability still needs checking. The three stock story ellipses were also verified. The build contains 6,091 authored XMB rows and 18,027 localized references across 417 tables. The JP tables have 3,031 remaining Japanese references, including 221 distinct intermission readings and the 12 unused-slot values. The subtitled movie archive matches 0.1.21 by SHA-256. Remaining movies, text embedded in textures and real PS3 hardware compatibility are open.

## 0.1.21 test build

Completed the CAP-linked Free Mission dialogue, including the Samson Trailer objective, classified disks, Odessa withdrawal, Aden spaceport, salvage routes, island facilities, lunar mass driver and Augusta air defenses. Readback examined 930 Free Mission cues and confirmed English for all 921 linked text references across the three locales. Twelve entries marked unused in the source retain that text pending runtime confirmation. The KR and US variants of the `0307:20` artillery warning have a source typo and use the same English as JP.

The build adds 321 shared character radio rows and revises seven older barks for estimated fit. The updated 720p checker estimated zero overlaps across 4,810 mission and shared radio rows using the measured 734 px mission HUD width. Direct measurements for the new shared captions still need gameplay checks. Continue at `caption0000.cap/$cpt_ur0177` in `work/source/review-0000-shared-dialogue-0480.json`.

The pilot-name title, field label and default name have English in all three locales. RPCS3 displayed `Enter Pilot Name` and `Player` in the Free Mission keyboard overlay with Japanese system language. The capture and label coordinates are in `work/ui/0.1.21-pilot-name-layout.json`. The build includes 5,444 authored XMB rows and 16,104 localized references across 417 tables. Archive readback matched 1,899 new entries, 21 revised entries, all linked story and tutorial cues, and the three timed ellipses. The subtitled movie archive matches 0.1.20 by SHA-256. The patched variable-width executable and rebuilt archives still need PS3 hardware validation.

The JP tables have 3,672 Japanese references remaining. These include 406 shared radio rows, twelve entries marked unused and 3,254 references outside CAP. The new `tools/review_intermission.py` export resolves 453 of the non-CAP references in `lang_file_jp01.xmb` to 465 between-mission text events. It reads the order from `intermission_event.xmb`, resolves 80 of 81 scene names from turn-event data, and records 429 voice cues and active portrait markers. The unnamed scene is identified by its raw key. The source-ordered starting slice is `work/source/review-intermission-0000.json`. The remaining movies and texture text still need review.

## 0.1.20 test build

Reviewed 400 Free Mission cues. The remaining linked Zeon free sorties through `0184` have English. The new Federation and shared mission text covers the port and convoy defense, Odessa, the HLV launch, the radar sites, the Big Zam and Samson Trailer operations. Several shared cue labels link to different briefings by mission. The build preserves each reading. Continue at `caption0292.cap/$cpt_0292_0000` in `work/source/review-0292-cooperative-free-missions.json`.

The tutorial's ten equipment families now appear in the item list as 46 English JP entries, including grades and quantities. The 30 corresponding KR and US keys with different source names each have an explicit translation. For example, the source label at key `53e69e3c` is Shooting Booster in JP and Reactive Armor in KR and US. The Japanese part reference lists the Shooting Booster as increasing shooting ability. The effect and tutorial naming at this key in KR and US still need in-game verification. [Battlefield Record parts reference](https://wikiwiki.jp/ps3-gundam/パーツ)

Archive readback confirmed all 1,794 new references in JP, KR and US and rechecked the 3,287 linked story cues, all 276 tutorial cues and the three timed ellipses. Twelve rows marked unused in their source retain the original text pending confirmation of their runtime reachability. The 720p radio estimator found zero overlaps across 4,092 translated mission rows.

RPCS3 booted the build and displayed the complete five-line Federation description in Free Mission. The pilot-name overlay showed the mixed-language title from `lang_file_jp01.xmb:3588` and the Japanese default name from node `2432`. The faction description capture and coordinates are in `work/ui/0.1.20-free-mission-layout.json`. The new mission branches and equipment screens still need direct playthroughs. The movie archive matches 0.1.19 by SHA-256.

The build contains 4,809 authored XMB rows and 14,205 localized references across 369 tables. The JP tables have 4,305 Japanese references remaining, including 1,048 CAP-linked references. Of those, 727 are in the shared `caption0000.cap` table, which contains character barks and longer dialogue. The remaining 3,257 are outside the CAP links. Movies, text baked into textures, briefing layouts and real PS3 hardware compatibility also remain open. The variable-width build uses a patched ELF for RPCS3.

## 0.1.19 test build

The linked CAP dialogue for both story campaigns has reviewed English. Archive readback confirmed all 1,689 Federation and 1,598 Zeon story cues and the preserved punctuation of the three timed ellipses across JP, KR and US. The last 289 Zeon story cues cover the lunar advance, mass driver defense and epilogue. Continue free-mission review at `caption0175.cap/$cpt_0175_0001` in `work/source/review-0175-zeon-free-missions.json`.

All 276 tutorial cues in `0350` through `0357` have reviewed English and passed archive readback in all three locales. Eight tutorial descriptions and eight squad command labels are also in the build. The tutorial and inventory use different source names for some parts in KR and US, which still need a combined item and locale review.

RPCS3 displayed the full English Training 1 menu description and the opening movement instructions. The captured water-speed line occupied 628 px and ended 55 px before the ammunition display. The terrain-speed cue preserved its two-line layout. See `work/ui/0.1.19-tutorial-layout.json` for the captures and coordinates. Movement training took roughly two minutes to appear in this run. The cause of the slower load remains unverified.

The build contains 4,151 authored XMB rows, 12,411 localized references across 255 tables and 44 executable strings. The JP tables have 4,903 Japanese references left. The calibrated 720p estimator found zero overlaps across 3,614 mission rows. The subtitled movie archive matches 0.1.18 by SHA-256. Briefing layouts, late-scene playthroughs, movie localization, remaining UI and PS3 hardware testing are still open.

## 0.1.18 test build

Five batches add 400 reviewed cues through the Zeon Augusta and Aden operations and into the lunar campaign. The first 1,309 linked Zeon story cues have English, through all linked cues in CAP tables `0150` to `0164` and 21 of 100 in `0165`. The repeated closing line adds 12 more copies in later mission tables. Resume at `caption0165.cap/$cpt_0165_0066` in `work/source/review-0165-zeon-lunar-mass-driver.json`.

The build contains 3,533 authored XMB rows, 10,557 localized references across 225 tables and 44 executable strings. Readback matched all 1,236 new regional copies and the other rows in the changed tables. The JP tables have 5,521 Japanese references left. The calibrated 720p estimate reported zero overlaps across 3,049 mission rows. Another 31 new authored rows need their own layout checks.

The subtitled movie archive matches 0.1.17 by SHA-256. Direct playthroughs of the new branches and PS3 hardware validation remain open.

RPCS3 reached the tutorial menu and playable movement training. The captured menu and terrain-speed cue map to `lang_file_jp03.xmb:140` and `lang_file_jp04_0350.xmb:24`. Their source captures and coordinates are in `work/ui/0.1.18-tutorial-source.json`. The next build preview includes eight English tutorial descriptions and 109 rows from the first 80 tutorial cues. The shared cue labels in `0351` select different text for basic shooting and shield defense. Resume tutorial review at `caption0352.cap/$cpt_0352_0002` in `work/source/review-0352-tutorial-weapon-types.json`.

The Lua audit traced the five `L_db.TxtDisp` constants to two branches. Two form an intermission invalid-state message and three form a player-state display in `Deb_MemberData`. The decompiled scripts contain its definition and no Lua calls to it. Runtime visibility and the script-container patch path remain to be verified.

## 0.1.17 test build

Five batches cover 400 Zeon cues through the urban diversion and into the radar-dome operation. All 898 linked story cues in CAP tables `0150` through `0160` have English. The timed ellipsis in `caption0157.cap` retains its original punctuation. Eleven linked cues in `0161` have English. Resume at `caption0161.cap/$cpt_0161_0005` in `work/source/review-0161-zeon-radar-dome.json`.

The build contains 3,121 authored XMB rows, 9,321 localized references across 177 tables and 44 executable strings. Readback matched 1,197 new regional caption copies and all six copies of the Free Mission faction descriptions. The JP tables have 5,933 Japanese references left. The calibrated 720p width estimate covered 2,668 translated mission rows and found zero overlaps. The 26 new briefing rows still need separate layout checks.

RPCS3 displayed all five English lines of both Free Mission faction descriptions with Japanese system language. The longest Federation line occupied 478 px and the longest Zeon line occupied 511 px. Both fit inside the description panel. Captures and full-screen coordinates are in `work/ui/0.1.17-free-mission-factions.json`.

The subtitled movie archive matches 0.1.16 by SHA-256. The variable-width executable and the altered game archives still need testing on PS3 hardware. The new story branches still need direct gameplay checks.

The local audio transcripts link `s_evc_32_000.pam` to the Efreet Nacht recovery in `0152` and `s_evc_52_000.pam` to the Zeon opening in `0150`. For `s_evc_74_001.pam`, 15 recognition segments match 12 reviewed jungle withdrawal captions in `0157`. The draft alignment is in `work/source/s_evc_74_001-caption-alignment.json`. Verify the audio boundaries and the four CAP lines the recognizer missed or the clip omits before encoding.

## 0.1.16 test build

Five batches cover 400 Zeon cues from the canyon counterattack through the jungle breakthrough. The first 510 Zeon cues have English, covering every cue in CAP tables `0150` through `0155` and 58 of 84 in `0156`. Two briefings each have four additional copies in later mission tables. Resume at `caption0156.cap/$cpt_0156_0014` in `work/source/review-0156-zeon-jungle-followup.json`.

The build contains 2,720 authored XMB rows, 8,118 localized references across 162 tables and 44 executable strings. Readback matched 1,224 new regional copies and checked the other rows in the changed tables against 0.1.15. The JP tables have 6,334 Japanese references left. The calibrated estimate found zero overlaps across 2,295 translated mission rows at 720p. The 33 new authored rows outside mission groups need their own layout checks.

The executable and shared HUD tables match 0.1.15. The subtitled movie archive matches by SHA-256. The variable-width executable still requires packaging and validation for PS3 hardware. The new mission branches still need direct playthroughs.

The final build reached the English main menu and opened Free Mission faction selection in RPCS3. Both faction descriptions on that screen were still Japanese. `work/ui/0.1.16-free-mission-factions.json` records the captures and XMB identities. The reviewed English for both descriptions is in `work/translation/en/free-mission-factions.en.json`. The preview for the next build resolved both entries in all three locales. Their English fit still needs an on-screen check.

## 0.1.15 test build

Five batches cover 400 cues across the lunar campaign finale, free missions and the opening of the Zeon campaign. All 1,689 linked Federation story cues in CAP tables `0100` through `0117` have English. The two timed ellipses retain their original text. The first 110 linked Zeon cues also have English. Resume at `caption0151.cap/$cpt_0151_0074` in `work/source/review-0151-zeon-counterattack.json`.

The build contains 2,312 authored XMB rows, 6,894 localized references across 135 tables and 44 executable strings. Archive readback matched all 1,200 new regional caption copies, the three copies of the Invisible Knights faction description and all 255 copies revised for radio fit. The JP tables have 6,742 Japanese references left. Of these, 3,421 are linked from CAP tables and 3,321 are outside the mapped captions, including three spacing-only records. Lua, movie and graphic text are outside that count.

The calibrated 720p estimator measured 1,920 translated mission rows against the 734 px radio boundary and found zero estimated overlaps after the 85 revisions. The 58 new rows outside mission groups need separate layout checks. The subtitled movie archive matches 0.1.14 by SHA-256. Direct playback of late scenes and retail PS3 testing remain open.

RPCS3 reached the first playable Zeon mission and displayed the two-line recovery objective and hangar assignments in English. The first line of the captured hangar assignment used 600 px and ended 67 px before the ammo display. The three opening mission tables match the tested payload by archive readback. See `work/ui/0.1.15-zeon-opening.png` for the crop and the adjacent JSON for its screen coordinates.

The final build reached the Invisible Knights faction screen. It displayed the complete six-line English description in two paragraphs with a 479 px text span. See `work/ui/0.1.15-zeon-faction.png` and its coordinate JSON. The build uses the RPCS3-tested variable-width executable. A CFW executable container and retail PS3 playback still need validation.

## 0.1.14 test build

Five batches add 400 reviewed Federation cues from the radar defense to the Musai engagement. The build contains 1,911 authored XMB rows and 44 executable strings. Readback matched all 1,200 regional copies of the new cues and all 78 regional copies of the shortened cues. The JP tables have 7,143 Japanese references left, including three spacing-only entries. The next slice starts at `caption0115.cap/$cpt_0115_0038` in `work/source/review-0115-lunar-sortie-followup.json`.

At 720p, the radio estimator measured 371 of the new rows with no estimated overlap. The 29 new briefing rows need their own layout check. Editing the 26 widest older mission captions reduced estimated overlaps from 111 to 85. The narrowed copy preserves the original cue boundaries and controls. The list of reviewed nodes is in `docs/field-radio-review.md`.

An RPCS3 diagnostic displayed the widest revised line from that group in the first mission's radio box. Its bright glyphs occupied 716 px and ended at screen x=997, before the ammo HUD at x=1,007. The diagnostic and final build had identical executables and HUD tables. The screen geometry and substituted cue are recorded in `work/ui/0.1.14-radio-fit.json`. The five new mission batches and retail PS3 playback still need direct testing. The subtitled movie archive matches 0.1.13 by SHA-256.

## 0.1.13 test build

Five batches add 400 reviewed Federation cues, with all 1,200 JP, KR and US copies verified on readback. At `0110:392` the original JP text refers to a defensive battle and the KR and US text refer to a defensive line. The build uses separate translations for those readings. The main JP tables contain 7,543 Japanese references, including three spacing-only entries. The next slice is `work/source/review-0110-radar-defense-followup.json`, starting at `caption0110.cap/$cpt_0110_0024`.

`tools/caption_fit.py` uses the 720p radio layout and font estimate from 0.1.12. It measured 383 new mission-caption rows with no estimated overlap. The 17 new briefing rows need their own layout checks. The scan of previously translated mission captions flagged 111 candidates for follow-up. The estimates still need confirmation in the individual scenes.

Readback confirmed the three shared HUD tables are byte-identical to 0.1.12. Of the twelve older locale differences listed in the manifest, eleven already use Latin text, including menu labels and internal-looking identifiers. The remaining KR node shares a key with a JP example string but reads differently. Its runtime purpose still needs confirmation.

RPCS3 reached the main menu and displayed the complete English Scenario description and menu prompt. The subtitled movie archive matches 0.1.12 by SHA-256. The five new script batches still need direct gameplay checks, and retail PS3 playback remains untested.

## 0.1.12 test build

The three new batches reviewed 240 Federation cues. The build adds 239 translated rows and preserves the timed ellipsis at `caption0104.cap/$cpt_0104_0065`. It contains 1,109 authored XMB rows and 44 executable strings. Readback matched all 717 regional copies of the new rows. The primary JP tables contain 7,943 remaining Japanese references, including three spacing-only entries. The next slice starts at `caption0107.cap/$cpt_0107_0002` in `work/source/review-0107-after-air-support.json`.

A 720p RPCS3 diagnostic temporarily displayed a Belfast line in an early mission's radio box. The line stayed on one row and extended into the ammo HUD at screen x=1,007. `work/ui/0.1.12-radio-fit.json` records the crop, line and screen geometry. Captures of three earlier radio lines gave an approximate scale of 0.6875 screen pixels per HD atlas unit with eight units of ASCII tracking. The new radio text was checked against that estimate. Belfast branches and the longer briefing text still need direct layout checks.

The final build reached the publisher splash in RPCS3. Its subtitled movie archive is byte-identical to 0.1.11, and readback matched the three early-mission tables and three shared HUD tables. The 0.1.11 game archive, movie archive, executable and PARAM.SFO were reconstructed from their historical deltas and verified before retaining them in `work/output/history`.

## 0.1.11 test build

Adds 80 reviewed Federation pursuit cues, for 870 authored XMB rows and 44 executable strings. All 240 regional copies matched the reviewed English on readback. The archive contains 2,574 localized XMB references and the primary JP tables have 8,182 Japanese references remaining, including three spacing-only records. The next review starts at `caption0103.cap/$cpt_0103_0097` in `work/source/review-0103-after-pursuit.json`.

The Federation desert introduction `movie2/s_evc_01_000.pam` contains a subtitle pilot from `work/translation/en/movies/s_evc_01_000.en.json`. Its 20 cues include the location card, the date and terrain card, and 18 dialogue lines matched against the reviewed Operation Desert Wind script. Early radio calls, unconfirmed exchanges and timing still need listening review. The baked Japanese title cards remain visible above their English captions. `work/ui/0.1.11-opening-subtitles.json` records frames from the rebuilt movie.

The encoder preserved the source dimensions, MPEG-2 profile, 29.97 fps bitstream rate, 3,330 frames and exact PAMF sequence timestamps. The remuxed Dolby Digital stream matched the original bytes. Pass `--movie movie2.arb work/source/subtitled-movies/0.1.11-final/s_evc_01_000.pam` to `tools/build_xmb.py` to carry this clip into later local builds. The builder aligns each clip to a sector, recalculates the offsets and records the replacement in the manifest. Readback verified the replacement and matched all 29 untouched clips and the archive lookup table byte for byte. Retail PS3 playback with the re-encoded video remains untested.

RPCS3 displayed the English date and terrain card and dialogue subtitles from the final build. The movie played through into the first Federation mission, where the English wingmate names and radio captions appeared. The capture is `work/ui/0.1.11-opening-runtime-mission.png`.

## 0.1.10 test build

The build adds 80 Odessa defense cues. Together with the convoy withdrawal and Odessa opening cues in 0.1.9, this advances review by 160 cues since 0.1.8. The build contains 790 authored XMB rows and 44 English executable strings. Readback verified all 480 copies of the new cues and counted 2,334 localized references across the three locales. The JP tables contain 782 replacements and 8,262 remaining Japanese references, including three spacing-only records. The next review slice is `work/source/review-0102-after-defense.json`, beginning at `caption0102.cap/$cpt_0102_0003`.

`lang_file_jp00.xmb`, `lang_file_kr00.xmb` and `lang_file_us00.xmb` store 769 strings each, with two null bytes after each string. `Xmb.repack()` preserves the source order and delimiters, recalculates the offsets, and validates the original pool boundaries before writing. A first-mission diagnostic with the repacked JP table displayed `Cherie Allison` and `Hugh Carter` within their HUD boxes. The 0.1.10 JP table is byte-identical to the tested payload. The KR table uses the original short-name convention. `work/ui/0.1.10-wingmate-hud-packed-pool.json` records the capture and screen regions. Actual PS3 hardware remains untested.

The output build reached the English Scenario main menu in RPCS3 with Japanese system language. The packed KR and US tables passed readback and still need on-screen locale checks.

## 0.1.9 test build

The build includes 80 newly reviewed Federation cues from the convoy withdrawal and Odessa, for 706 authored XMB rows and 44 executable strings. The archive scan found 2,088 localized references across 39 tables. All 240 copies of the new cues matched the reviewed English on readback. The JP tables contain 700 localized references and 8,344 remaining Japanese references, including three spacing-only records. The next review slice begins at `caption0102.cap/$cpt_0102_0079` in `work/source/review-0102-after-odessa.json`.

## 0.1.8 test build

The build contains 626 authored XMB rows and 44 English executable strings. The rebuilt archive scan found 1,848 localized references across 36 tables, with 620 JP, 614 KR, and 614 US replacements. Six of the entries are regional storage and movie prompts. The two wingmate fields use their original strings in all three locales while the HUD rendering work continues. The reviewed Desert Wind and transport rescue dialogue and the tested radio layout remain in the build.

The output build reached the English main menu in RPCS3 with Japanese system language. All 80 Desert Wind and transport cues were read back from the three locale tables and matched the reviewed English exactly. The six regional prompts passed archive checks and still need on-screen verification under their respective locales.

A separate diagnostic changed Cherie's name to full-width Latin characters and kept Carter's source text. The first HUD label stayed blank and the second displayed Carter's Japanese name. `work/ui/0.1.8-wingmate-hud-comparison.json` records the comparison. This isolates the behavior to the edited name or its XMB relocation. A trial with edited kana can distinguish those two possibilities.

## 0.1.7 test build

The rebuilt archive contains 624 authored XMB rows, including two KR-specific wingmate names, and the executable contains 44 English strings. The disc scan verified 1,848 XMB replacements across 36 tables. The JP tables contain 622 reviewed replacements and 8,422 remaining Japanese references, including three spacing-only records. Across all locales, 25,163 Japanese references remain. The next review slice begins at `caption0101.cap/$cpt_0101_0026` in `work/source/review-0101-after-transport.json`.

RPCS3 displayed the new `Select a faction` prompt with the system language set to Japanese. `work/ui/0.1.7-scenario-faction.json` records the rendered footer.

The revised opening radio call rendered on one line, with roughly 45 native pixels between the last character and the ammunition display. Both wingmate HUD boxes displayed the numeric gauges and omitted their names. The exact archive rows contain the intended English strings. The behavior is visible in `work/ui/0.1.7-first-mission-radio.json` and requires a separate HUD rendering check.

The separate six-letter ASCII diagnostic produced the same blank wingmate labels. The main menu and opening radio displayed ASCII in both builds.

Six of the 18 regional differences in the 0.1.7 manifest are Japanese variants of storage and movie prompts. Their English is in `regional-interface.en.json` for the next build. Ten other regional records already contain ASCII identifiers or labels. The final two are the `lang_file_*00.xmb:20` test-like values, whose role needs confirmation before editing.

## 0.1.6 test build

Reviewed 80 Federation withdrawal cues and added English for 79 XMB rows. The other cue is a timed ellipsis. The build includes 539 reviewed XMB rows and 44 executable strings. Reopening the rebuilt archive found 1,599 replacements across 33 tables and 25,412 remaining Japanese references across the three locales. The JP tables contain 8,505 remaining references, including the three spacing-only records.

RPCS3 booted the build with Japanese system language and displayed the English scenario difficulty and Federation campaign description at 720p. `work/ui/0.1.6-scenario-difficulty.json` and `work/ui/0.1.6-scenario-faction.json` record the rendered screen regions in 1440p desktop captures. The faction-selection footer still appears in Japanese in 0.1.6. Its reviewed replacement uses `lang_file_jp03.xmb:1508` and passed the next build preview for all three locales.

The first playable Federation mission rendered the reviewed call at `lang_file_jp04_0100.xmb:368` as a single line. Its final punctuation sat within a few native pixels of the ammunition HUD. The next build uses more compact wording and translates the two wingmate labels. `work/ui/0.1.6-first-mission-radio.json` records their screen regions. Other radio lines still need in-mission fit checks.

The North Africa title card is part of the original `s_evc_01_000.pam` frames, confirmed by extracting the matching shot from `movie2.arb`. Its capture and English wording are in `work/ui/0.1.6-federation-opening-card.json`. The movie build still needs to apply that wording and review the timed dialogue.

## 0.1.5 test build

The build includes 460 reviewed XMB rows and 44 executable strings. The rebuild check counted 25,649 remaining Japanese references across the three copies of the language tables. In the JP tables, 8,584 of the original 9,044 Japanese references remain. The expanded Federation sortie text includes the canyon, the Big Zam encounter, and the opening Phantom Sweep exchange.

The `0.1.5` build booted and rendered the English Scenario menu in RPCS3. The new radio exchanges still need an in-mission layout check.

The local text review file `work/source/xmb-en-review-draft.json` contains English for all 9,041 textual JP XMB references. It combines the 460 reviewed rows with 8,581 drafts. The other three JP references contain only ideographic spacing at `lang_file_jp00.xmb:396` and `lang_file_jp01.xmb:2616` and `:3348`. A build preview checked the draft against the original source, node IDs, and format tokens and calculated 25,957 regional replacements across 420 tables. The remaining regional differences need direct localization review.

`work/source/movie-english-drafts` contains 541 timed English drafts from 76 clips with detected speech. The other six clips yielded no detected speech. The Japanese recognition and English wording still need listening review. All 541 drafts passed the subtitle tool's text, ordering, and duration checks. Two final cue endpoints were clipped by 4 ms at the end of their clips. The game build uses the original movie payloads. `tools/movie_subtitles.py` accepts the timed English JSON and remuxes it once its segment text is reviewed.

`stream.arb` contains 4,881 NUB audio files, including 59 BGM files and five voice test files. No file stem matched a CAP label directly. Voice-to-cue mapping outside the movie tracks still needs analysis.

## 0.1.4 test build

The build contains 380 reviewed XMB rows and 44 hardcoded system strings. The 380 include shared dialogue keyed separately in the mission-one and Federation operation tables. The XMB scan counted 25,889 Japanese references. The English `PARAM.SFO` title for `BLJS10050` is `Mobile Suit Gundam Battlefield Record U.C. 0081`.

The subtitle builder verified separate MPEG-2/AC-3 and MPEG-2/LPCM pilots. It checked preserved video dimensions, frame rate and profile, original audio samples, and PAMF sequence timing before writing replacement clips. Movie playback on RPCS3 and PS3 needs verification. The generated clips are outside this build.

RPCS3 displayed the English Scenario menu and the English installation confirmation with the console language set to Japanese. The confirmation came from executable address `0x00CB3CF0`. Screen regions are in `work/ui/0.1.4-main-menu.json` and `work/ui/0.1.4-install-confirmation.json`.

## 0.1.3 test build

There are 300 authored English XMB rows and 44 hardcoded system strings. The XMB scan counted 26,129 Japanese references, down by 882 from the source. The six short binary matches are the only UTF-8 candidates left by the executable scan. The system messages preserve source line breaks, format tokens, and the cleared-campaign stars. `Merc.`, `Earth Fed.`, and `Gundam: Battlefield Record` fit their original executable slots. The game title and related savedata metadata still need verification on a fresh profile.

The subtitle pilot reopened as one MPEG-2 video stream and one Dolby Digital stream. The audio extracted from the rebuilt movie matched the source bytes. The pilot is local to `work/source/movie-subtitle-pilot`. Per-scene translation, in-game testing, and compatibility of newly encoded movies with actual hardware remain open.

## 0.1.2 test build

The build combines `starter.en.json` and `field-radio.en.json`. It contains 220 authored English rows and 642 replacements across 18 tables. Its manifest lists 18 regional entries that need direct review.

The Scenario description and footer rendered at 720p in RPCS3. The field-radio rows were verified against their original node and control tokens and read back from the rebuilt archive. They still need in-mission playback and width checks. An additional 80 Zeon field-radio rows passed the text checks for a later build.

`tools/movie_audio.py` uses PAMFtool and FFmpeg to decode the original AC-3, ATRAC3, or PCM tracks into local 16 kHz WAV files. `tools/movie_transcribe.py` uses whisper.cpp and Silero speech detection to draft Japanese cues. The initial opening-scene sample produced 12 segments and contains misheard words and timing merges that need review against the audio. Keep WAVs and transcriptions under `work/source`. [PAMFtool](https://github.com/RavenDS/PAMFtool) · [whisper.cpp](https://github.com/ggml-org/whisper.cpp) · [Silero model](https://huggingface.co/ggml-org/silero-v5.1.2)

## 0.1.1 test build

`work/output/0.1.1/BLJS10050` contains 141 authored rows across 15 regional tables. There are 26,606 Japanese XMB references remaining, a decrease of 405 from the original. Eighteen mismatched regional rows are listed in its manifest. The copied disc folders use hardlinks for stock files to shorten local rebuilds.

`tools/vwf.py` uses the BlueFox font engine's existing glyph boundaries for printable ASCII. The original non-ASCII width-mode choice is preserved. Both measure and advance paths use the same padding for ASCII in styles originally set to fixed width. The tested 720p main-menu prompt used 202 px with VWF, down from 254 px in the original text mode. The five code hooks use ordinary PPU instructions and the appended stubs fit in padding between the original executable and data segments. The current build boots a patched ELF in RPCS3. A CFW executable container and real hardware validation are still open.

`tools/local_draft.py` stages unreviewed suggestions under `work/source` through a local inference server. It preserves row identities, checks placeholders and control codes, and prioritizes cue order when the caption label has one XMB match. The build reads the reviewed English file.

`tools/review_slice.py` exports 80 consecutive caption cues with any source candidates, the English draft, and two adjacent cues on either side. Pass the reviewed `.en.json` XMB files to `--reviewed` to show the current wording for completed rows. The next slice is `work/source/review-0100-withdrawal-followup-checked.json`, beginning at `caption0100.cap/$cpt_0100_0064`. It follows the five reviewed batches in `docs/field-radio-review.md`.

## 0.1.0 review status

The build contains 49 gear and interface strings and 65 mission-one rows. Every mission-one row has a corresponding CAP cue. The cues group the lines by event while XMB stores them in hash order. The English trial preserves the cue boundaries, branching groups, source line breaks in menu text, and the interruption at mission-one node 64. The source omits a specific subject in the contact reports at nodes 76, 80, 204, 252, and 256. English retains impersonal report phrasing or an unassigned subject where the event supports it. Speaker labels, the spoken register of the pilot exchanges, the ducted Dom terminology, and the render fit of the longest radio lines still need review in play.

The main-menu prompt `lang_file_jp03.xmb:1512` or its second identical prompt at node `1516` rendered as `Select a menu option` in RPCS3. The rest of the build needs in-game verification. The baseline and the test boot use the same original executable. The test changes asset offsets inside `game.arb` and extends that file. CFW, retail hardware, game data installation with the translated archive, and compatibility with 01.02 or DLC remain untested.

## Reproduction

```powershell
python tools/ps3_disc.py 'Kidou Senshi Gundam Senki (Japan, Asia).iso' --expect BLJS10050 --extract work/source/BLJS10050 --include 'PS3_GAME/*' --include 'PS3_DISC.SFB'
python tools/arb.py work/source/BLJS10050/PS3_GAME/USRDIR/game.arb --include '*.xmb' --include '*.cap' --include 'game/language/font*' --extract work/source/text-assets
python tools/text_xmb.py work/source/BLJS10050/PS3_GAME/USRDIR/game.arb --output work/source/xmb.json
python tools/captions.py work/source/text-assets/game/caption --catalog work/source/xmb.json --archive work/source/BLJS10050/PS3_GAME/USRDIR/game.arb --output work/source/caption-text.json
python tools/strip_jp.py work/translation/en/starter.json
python tools/build_xmb.py work/source/BLJS10050 work/translation/en/starter.en.json work/output/0.1.1 --vwf-elf work/source/decrypted/EBOOT.elf --link-stock
```

Inspect the preview outputs and add `--write` to perform each write. The disc output is a local emulator test folder. The font preview uses real glyph extents plus a fixed one-pixel gap offline. It does not model the game's advance or establish the in-game width limit.
