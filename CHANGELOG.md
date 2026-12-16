# Changelog

## 0.8.1 - 2026-12-16

- Packaged local build `0.1.54` for RPCS3 and PS3 fSELF loader testing to address the Odessa Defense cutscene crashes.
- Included a full patch for the supported original ISO and an upgrade patch from the matching `v0.8.0` ISO for each edition.

## 0.1.54 - 2026-12-16

- Restored the original 720p and 480p G24 texture sizes after reproducing the Odessa Defense opening crash on the English release. The English translation, variable-width spacing, and movie subtitles are included.
- Played the opening cutscene with English subtitles and entered combat from the reported Earth Federation save in muted RPCS3.
- Played the boss cutscene with English subtitles and returned to combat in a diagnostic run that advanced the battle phases on timers. Audible playback remains unverified.

## 0.8.0 - 2026-12-12

- Packaged the first public English release from local build `0.1.53`, with full disc patches for RPCS3 and PS3 fSELF loader testing.
- Included the English menus, campaign dialogue, field radio, timed movie subtitles, and 2× G24 font textures.
- Published the repository's English translation sources, glossary, tooling, and verified local text-build guide.
- Registered the exact `BLJS-10050` `01.00` decrypted ISO with Retro Trans Automatic. Physical PS3 testing remains open.

## 0.1.53 - 2026-12-11

- Doubled the texture resolution of both G24 font atlases with 64 × 64 texels per 720p glyph cell and 48 × 48 per 480p cell.
- Preserved glyph metrics and the original mip levels and rebuilt the RPCS3 and wrapped PS3 test folders.
- Verified the Pincer Attack mission panel at 720p and 480p, and the briefing dialogue and combat HUD at 720p, in muted RPCS3.
- Retained eight verified 0.1.52 reconstruction deltas.

## 0.1.52 - 2026-12-11

- Increased letter spacing on the wingman HUD and verified Ailos Bade and Fritz Bauer in combat.
- Shortened the equipment labels to “Primary” and “Secondary” and shortened 24 battle command labels that could crowd their menus.
- Restored the original serial numeral spacing in MS Change while preserving three digits.
- Separated the four Skill Up training labels from “Required EXP” and kept their numeric values aligned.
- Shortened the Pincer Attack objective while keeping the enemy defeat and 50% allied survival requirements.
- Verified the reported menu layouts in muted RPCS3 at 720p and 480p and rebuilt both local test folders.
- Retained the eight verified 0.1.51 reconstruction deltas.

## 0.1.51 - 2026-12-11

- Reduced printable ASCII spacing at 480p in both VWF measurement and drawing. The 720p renderer continues to use its existing spacing.
- Verified the 480p menu descriptions, Free Mission roster, Libyan Desert Sweep briefing, sortie and pause checklist. The 720p roster and briefing matched the previous build's text bounds.
- Rebuilt the RPCS3 and wrapped PS3 test folders and retained eight verified 0.1.50 reconstruction deltas.

## 0.1.50 - 2026-12-11

- Corrected the Free Mission faction menu to “Earth Federation Forces”.
- Measured all 17 roster ranks and shortened eight display labels in the three locale tables. Added the full rank names and displayed forms to the glossary.
- Verified the faction menu, English opening dialogue, Libyan Desert Sweep briefing, sortie and pause checklist in muted RPCS3.
- Added a Japanese text inventory for nested asset packages and parameter CSVs.
- Added support for XMB version `0x01020001`, used by embedded animation tables.
- Verified the source of the player mobile suit and weapon names in the Zeon finale roster and pause screen.
- Added a mission caption call audit and verified the event references for the 12 Free Mission placeholder cues.
- Rebuilt both local test folders and retained eight verified 0.1.49 reconstruction deltas.

## 0.1.49 - 2026-12-11

- Shortened the wingman resupply label to “Supply” so it clears the command label on both pause panels.
- Verified the revised text in all three locale tables and measured a 9 px gap in muted RPCS3.
- Rebuilt the RPCS3 and wrapped PS3 test folders and retained eight verified 0.1.48 reconstruction deltas.

## 0.1.48 - 2026-12-11

- Shortened the objective in “Operation Varuna's Tears II” to fit its briefing panel.
- Clarified the matching mission checklist so players know they must launch the projectile.
- Verified both changes in the three locale tables and rebuilt the RPCS3 and wrapped PS3 test folders.
- Reviewed the nested map, weapon icon, intermission, picture, marker, and presence textures for remaining Japanese.
- Added native RPCS3 screenshots to the emulator helper so the game can keep running during capture.
- Retained eight verified 0.1.47 reconstruction deltas.

## 0.1.47 - 2026-12-11

- Corrected the faction names in the tactical briefing artwork to Earth Federation Forces and Principality of Zeon.
- Clarified the Zeon Gelgoog maintenance notice and verified all three locale copies.
- Added a Zeon mission 167 preview that applies the original final loadout after the opening clear.
- Verified the Zeon closing movie, credits, completion bonus, and trophy unlock in muted RPCS3 through the preview.
- Rebuilt both local test folders and retained the verified 0.1.46 deltas.

## 0.1.46 - 2026-12-11

- Matched both Zeon opening location captions to the first and last visible frames of the original cards.
- Added a runtime subtitle retiming tool. Verified the two revised timestamp pairs, the original movie archives, and the 21 other disc files.
- Captured both English location captions and the blank gap between them in muted RPCS3.
- Added the two Zeon opening locations to the glossary with their source frame ranges.
- Verified that the revised Federation lunar heading fits in the mission list and briefing panel in muted RPCS3.
- Rebuilt the RPCS3 and wrapped PS3 test folders and retained the verified 0.1.45 xdelta patches.

## 0.1.45 - 2026-12-11

- Shortened eight mission headings, including “Breach the Final Defense Line”, to fit the campaign menu and briefing panels.
- Measured 67 heading entries per locale and verified the 24 revised strings in the rebuilt archive.
- Rebuilt the RPCS3 and wrapped PS3 test folders and retained the verified 0.1.44 xdelta patches.

## 0.1.44 - 2026-12-11

- Reflowed overflowing Federation and Zeon mission briefings and shortened six terrain labels. The regional briefing variants keep their original instructions.
- Romanized Haruki Tsuchiya in both campaigns' animation credits.
- Added exact-match English revisions to the XMB build tool and verified 271 revised strings across the three locale tables.
- Verified the Federation finale in muted RPCS3 from the lunar briefing through the native credits and scenario completion bonus using the QA clear triggers.
- Rebuilt the RPCS3 and wrapped PS3 test folders and retained the verified 0.1.43 xdelta patches.

## 0.1.43 - 2026-12-11

- Shortened the Libyan Desert terrain line, the enemy label, two roster rank labels, and one Operation Desert Wind briefing line to fit the campaign menus.
- Verified 15 revised strings across the Japanese, Korean, and US locale tables and staged a wrapped executable for physical PS3 testing.
- Refined the local finale preview to apply each campaign's original move to the lunar area after the first mission clears.
- Reconstructed the eight changed 0.1.42 files from their verified xdelta patches and retained the ten latest previous versions.

## 0.1.42 - 2026-12-11

- Rendered all 701 dialogue subtitles and 12 cards across 76 movie slots at native 720p during playback. Restored the original disc archives for both video and audio.
- Checked all 101 portrait cues against the original panel masks. Reduced four font sizes slightly to fit their existing positions.
- Verified timed text, an empty cue gap, simultaneous location cards and dialogue, and portrait dialogue in muted RPCS3. The wrapped PS3 test executable booted to the title screen in RPCS3. Physical PS3 testing is pending.
- Verified the previous build's archive and retained 0.1.41 in the ten-version delta history.
- Added an RPCS3 finale preview that reaches the last two missions of both campaigns through their original result dispatcher.

## 0.1.41 - 2026-12-11

- Added the verified Katsuhiro Ishii spelling to the Bandai Namco Games credits in both campaigns.
- Rebuilt the RPCS3 and PS3 hardware-test folders and verified the 0.1.40 archive from its retained xdelta.
- Added a named portable RPCS3 pad profile option and a switch to disable the GDB server for playback tests.

## 0.1.40 - 2026-12-11

- Romanized Sho Ishii in the debugging credits and Tomoya Hirao in the Kadokawa Shoten credits for both campaigns.
- Rebuilt the local RPCS3 and PS3 hardware-test folders and verified the 0.1.39 archive and wrapped executable from their history deltas.

## 0.1.39 - 2026-12-11

- Added the confirmed Masanori Fujimoto spelling to the debugging credits in both campaigns.
- Added a local intermission preview option and verified Federation page 05 and Zeon pages 10 and 14 at 720p, completing the runtime image checks for all eight translated tutorial pages.
- Added per-process RPCS3 shutdown and associated debug logs with the run that produced them.
- Added a native campaign credits preview and kept the interactive debugger available after a pad command times out.
- Verified both native credits rolls in RPCS3 and captured Masanori Fujimoto's revised credit in both factions.
- Staged a debug SELF variant for PS3 hardware testing and verified its translated executable segments against the emulator build.
- Booted the debug SELF variant in muted RPCS3 and verified the English Scenario menu, opening Federation mission, failure result, and subtitled retry.

## 0.1.38 - 2026-12-11

- Added three confirmed staff name spellings to both campaign credits.
- Added local RPCS3 profile selection for progress-changing diagnostics.
- Verified the two opening Zeon movie subtitles and tutorial pages 11 and 12 at 720p using the intermission diagnostic.

## 0.1.37 - 2026-12-11

- Replaced eight placeholder US preset chats with the intended English dialogue.
- Corrected ten US mobile-suit names and the Analog Stick label. Added the four match-setting descriptions to both KR and US tables.
- Verified 27 corrected records and preserved the packed US main table's source ordering and delimiters.
- Added an RPCS3 diagnostic for opening intermission playback and verified three Federation tutorial pages at 720p.

## 0.1.36 - 2026-12-11

- Added 12 confirmed staff name spellings across 16 credit rows in each campaign.
- Preserved the credits texture dimensions, mip levels, archive offsets, and directory entries.

## 0.1.35 - 2026-12-11

- Localized 108 text placements in eight tutorial screenshots, including Federation and Zeon mission selection, loadout, and support-pilot deployment.
- Added the verified English spelling of Akihiro Morita to both factions’ credits.
- Verified the eight tutorial textures at 1024 × 512 with eleven BC1 mip levels. Preserved the original archive offsets and texture descriptors.
- Confirmed the English title screen, Scenario difficulty menu, prologue subtitle, and Federation opening date and terrain captions in muted RPCS3.

## 0.1.34 - 2026-12-11

- Added English title lettering to the game title screen, the PS3 disc and cache images, and all six save-data icons.
- Translated the older copyright credit and added the verified English readings of Takeshi Mukai and Keiko Hori to both factions’ credits.
- Added support for rebuilding PS3 shell images and archive-contained save icons alongside texture pages. Save-icon replacements preserve their archive locations and neighboring background images.

## 0.1.33 - 2026-12-11

- Localized five shared staff pages for the Federation and Zeon credit rolls. Added 86 English role labels and 176 rendered name and organization credits. The 36 names with unconfirmed readings retain their original spelling.
- Verified all ten replaced texture payloads in the game archive. The archive index, page sizes, offsets, and twelve mip levels per page match 0.1.32.
- Tested native title text over the original trailer in a separate RPCS3 diagnostic. The game received the English cues, but the framebuffers showed the trailer without text.
- Corrected the caption character limit in the diagnostic. A control line rendered on the title screen, and the full English cues reached the text renderer during the original trailer. The trailer still showed no captions.
- Added a decoder-time overlay to the separate trailer diagnostic. Verified three timed English cues and an empty gap in muted RPCS3 while using the original disc movie archives.
- Smoothed the trailer subtitles at native 720p using the font's antialiasing. The original video and audio remain byte-identical to the disc.

## 0.1.32 - 2026-12-11

- Added 345 English dialogue cues and six on-screen text translations across 28 movie slots, including both versions of the Universal Century opening, campaign journals, the late campaign battles, and the title-screen trailer.
- Localized the closing producer and publisher credits for both factions while preserving the original logos and licensing artwork.
- Verified the original audio, frame counts, and sequence timestamps of the 28 rebuilt movies. Confirmed that the English trailer plays from the title screen in muted RPCS3.
- Subtitle coverage is now 76 of 82 disc movie slots. A short sound in one of the six remaining clips still needs a listening review.

## 0.1.31 - 2026-12-11

- Added 55 English dialogue cues across 23 short cinematics, including early Phantom Sweep and Invisible Knights cockpit exchanges and the Augusta withdrawal orders.
- Verified that 45 cockpit cues fit their original opacity masks. Reopened all 23 rebuilt movies and verified the original audio, frame counts, and sequence timestamps.
- Localized the title-screen copyright credit and verified its placement in muted RPCS3.

## 0.1.30 - 2026-12-11

- Added 150 English dialogue cues across eight cinematics, including the Zeon opening, the Efreet Nacht recovery, and both factions' Augusta scenes. The Zeon opening also includes two translated location and time cards.
- Added the English cast page to each faction's campaign credits. Both texture pages keep their original dimensions, mipmaps, archive offsets, and faction-specific cast order.
- Reopened all eight rebuilt movies and verified the original audio, decoded frame counts, and PAMF sequence timestamps.

## 0.1.29 - 2026-12-11

- Added 74 subtitles across eight more cinematics, including the Belfast hangar reveal, the Aden launch, and the jungle withdrawal. Eleven cockpit subtitles fit inside the original masks.
- Expanded the Federation opening to 25 dialogue cues and four separately placed card fragments. Radio dialogue can appear above the date and terrain captions.
- Verified the original audio, frame count, and sequence timestamps for all nine rebuilt movies.
- Identified the credits textures and drafted 92 English role and company labels, 18 named cast entries, and ten additional voice credits. Credits artwork remains in review.

## 0.1.28 - 2026-12-11

- Added 52 English cues to eight cinematics, including Belfast, the Odessa and jungle cockpit exchanges, and the Zeon ending.
- Positioned 19 cues inside the visible cockpit panels of three masked cinematics. Verified that each rendered cue and its outline fit within the original mask.
- Verified the rebuilt movie archives, including all eight new payloads and the unchanged entries. Each rebuilt clip preserves the source frame count, sequence timestamps, and audio.
- Confirmed that the Belfast clip displays its closing dialogue and returns to the title in muted RPCS3 through a separate autoplay diagnostic.

## 0.1.27 - 2026-12-11

- Translated controller and sound settings, loadout and upgrade prompts, roster names, HUD labels, and network messages.
- Localized all 65 lines in the reused Phantom Sweep dialogue table using the reviewed lines from its matching scenes.
- Replaced 162 regional placeholders by matching the original game keys. Translated differing Japanese entries from their regional wording and retained existing ASCII status values.
- Verified 2,101 newly localized references across nine JP, KR and US tables. Each locale has 15 Japanese XMB references remaining, comprising three spacing records and twelve caption slots marked unused by the game.
- Verified Reset Settings, all three sound labels and the shortened radar control label in muted RPCS3. The radar label ends 24 px before the L2 icon.

## 0.1.26 - 2026-12-11

- Completed the mission tables with English briefings, objectives, mission titles, maps, weather, enemy lineups and command descriptions. Preserved regional differences in briefing orders, map labels and enemy information.
- Translated eight General Setting labels that appeared in Japanese above the English help footer.
- Confirmed that all eight labels render within their column in RPCS3 with Japanese system language.
- Verified 2,916 new translations across JP, KR and US. The JP tables contain 727 remaining Japanese references.

## 0.1.25 - 2026-12-11

- Completed the equipment and menu help tables, including mobile suit, weapon, shield and part descriptions, options prompts, and movie gallery titles.
- Verified 1,874 new strings across JP, KR and US. Preserved regional differences in sniping notes, shield guard grades and menu instructions.
- Added equipment stat terminology to the glossary. The JP text tables have 1,699 Japanese references remaining.
- Verified two new English camera help prompts in the RPCS3 options footer. Settings names on that screen still use Japanese from a separate table.

## 0.1.24 - 2026-12-11

- Translated all 81 remaining notices linked by turn events, including command unlocks, pilot assignments, promotion rewards, equipment availability and scenario completion bonuses.
- Matched 26 command labels and nine mission titles to the notices. Added command names to the glossary and matched the KR and US Coordinated Attack labels to their unlock notice.
- Verified all 348 new entries across JP, KR and US. The JP tables have 2,325 Japanese references remaining.
- Restored the disc's Joliet filenames during packaging to prevent a startup crash in RPCS3 when building from the uppercase ISO 9660 extraction.

## 0.1.23 - 2026-12-11

- Finished the Zeon between-mission scenes and the Free Mission introductions. All 465 between-mission text events have reviewed English across JP, KR and US.
- Localized 369 JP inventory labels for weapons, shields, modification parts, built-in armament and rewards. Reviewed 48 alternate KR and US entries for each locale against their own source names.
- Added glossary entries for the GM Desert Type, the Nacht Blade, Delaz Fleet and related names. Added an optional Qt pilot-name dialog to the project emulator launcher for testing.
- Verified 1,770 new regional entries. The build contains 6,777 authored XMB rows and 19,797 localized references across 417 tables.
- Booted the build in muted RPCS3 with Japanese system language, accepted the English pilot-name dialog and reached the new-save selector in Free Mission. The save selector still needs a working host controller input for the introduction and equipment checks.

## 0.1.22 - 2026-12-11

- Finished the shared character radio table. Archive readback confirmed English on all 886 cues in JP, KR and US.
- Rechecked all 5,643 CAP cues with Japanese text links. Verified 5,631 distinct English references and twelve original unused-slot values, plus three stock ellipses in the story tables.
- Translated all 212 Federation between-mission events and began the Zeon opening, including equipment and squad setup prompts. The build contains 232 distinct intermission translations used by 244 events.
- Matched the Belfast and lunar equipment names to the item lists across all three locales. Localized the KR and US radar repair line using their air-defense wording.
- Verified 1,923 new regional entries. The 720p estimator found zero overlaps across 5,216 mission and shared radio rows. The build contains 6,091 authored XMB rows and 18,027 localized references across 417 tables.

## 0.1.21 - 2026-12-11

- Finished the linked Free Mission dialogue through the last shared operations. Verified 921 translated references across 930 cues in JP, KR and US. Twelve source entries marked unused remain as supplied.
- Added English for 321 shared character radio lines and three pilot-name labels. Corrected seven older barks that exceeded the estimated HUD width.
- Added scene-order extraction for 465 between-mission text events. Extended the caption checker to estimate shared radio rows using the measured mission HUD width.
- Verified 1,899 new entries and 21 revised entries by archive readback. The build contains 5,444 authored XMB rows and 16,104 localized references across 417 tables.

## 0.1.20 - 2026-12-11

- Reviewed 400 Free Mission cues. Finished the remaining linked Zeon free sorties through `0184` and advanced through Federation and shared operations for convoy escort, Odessa, Augusta, radar defense, the Big Zam and Samson Trailer objectives.
- Translated 46 JP equipment labels and 60 explicit KR and US entries. Added the tutorial part names, regional variants and Samson Trailer to the glossary.
- Verified 1,794 new regional references by archive readback. The 720p estimator found zero overlaps across 4,092 mission rows. Twelve slots marked unused in the source retain their original text pending a runtime check.
- Booted the build in RPCS3 and checked the Free Mission faction selection. Identified two Japanese strings in the pilot-name overlay for a later UI pass.
- The build contains 4,809 authored XMB rows and 14,205 localized references across 369 tables.

## 0.1.19 - 2026-12-11

- Completed the linked Zeon story captions through the mass driver finale. Verified all 3,287 linked Federation and Zeon story cues across JP, KR and US, including the shared duel wording. Preserved three original timed ellipses.
- Translated all 276 tutorial cues, eight training descriptions and eight command labels. Added the first set of Zeon free-mission broadcasts and reused common briefing wording across the applicable missions.
- Verified 1,854 new regional entries by archive readback. The 720p checker found zero estimated overlaps across 3,614 mission rows.
- The build contains 4,151 authored XMB rows and 12,411 localized references across 255 tables.

## 0.1.18 - 2026-12-11

- Reviewed 400 Zeon cues across the Augusta strike, the retreat and launch at Aden, and the approach to the lunar mass driver.
- Matched the shared Aden dialogue to its Federation counterpart and used the same closing line in 13 mission briefings.
- Verified 1,236 new regional entries by archive readback. The 720p estimator found zero overlaps across 3,049 translated mission rows.
- The build contains 3,533 authored XMB rows and 10,557 localized references across 225 tables.

## 0.1.17 - 2026-12-11

- Reviewed 400 Zeon cues covering the jungle ambush and evacuation, radar attack, island communications stations and urban diversion. Translated 399 XMB rows and preserved one timed ellipsis.
- Matched shared ambush dialogue to the Federation campaign. Added the Gaw attack carrier and Colonel Larry Hughes to the glossary, with Hughes's spelling marked provisional.
- Translated both faction descriptions in Free Mission. Verified all 1,203 new regional entries by archive readback.
- The build contains 3,121 authored XMB rows and 9,321 localized references across 177 tables. The 720p estimator found zero overlaps in 2,668 mission rows.

## 0.1.16 - 2026-12-11

- Reviewed 400 Zeon cues covering the canyon counterattack, the Efreet Nacht recovery at Odessa, the Atlantic supply recovery and the jungle breakthrough.
- Applied two shared briefing lines across their matching mission tables and added glossary entries for Tatiana, four amphibious mobile suits and three Federation companies.
- Verified all 1,224 new regional copies by archive readback. The calibrated 720p checker found zero estimated overlaps across 2,295 translated mission rows.
- The build contains 2,720 authored XMB rows and 8,118 localized references across 162 tables.

## 0.1.15 - 2026-12-11

- Reviewed 400 cues covering the Federation lunar finale, free missions and the beginning of the Zeon campaign. All 1,689 linked Federation story cues now have English.
- Applied consistent English to nine briefings shared across 15 free-mission tables. Added Zeon remnants and the short form of Varuna's Tears to the glossary.
- Translated the Invisible Knights campaign description on the faction selection screen.
- Revised the remaining 85 mission captions flagged by the 720p width checker. The updated scan found zero estimated overlaps across 1,920 mission rows.
- The build contains 2,312 authored XMB rows and 6,894 localized references across 135 tables.

## 0.1.14 - 2026-12-11

- Added 400 reviewed Federation cues covering the radar-base defense, Augusta, Aden, and the lunar Musai engagement.
- Shortened the 26 widest flagged radio captions while preserving source line breaks and controls. The number of older captions flagged by the width checker dropped from 111 to 85.
- Verified the widest revised caption in the 720p RPCS3 radio box.
- Added glossary entries for HLV, Musai, Bigro, the mass driver and the regional commands.
- The build contains 1,911 authored XMB rows and 5,691 localized references across 75 tables.

## 0.1.13 - 2026-12-11

- Added 400 reviewed Federation cues from the end of the air-support mission through the jungle fighting, New Yark and the radar-base defense. Localized the two distinct regional copies of a defense line.
- Added Southeast Asia Command, the 04th Company, and the battlefield nicknames for the Efreet and Phantom Sweep to the glossary.
- Added a caption-width checker using the measured 720p radio HUD. Shortened a repeated withdrawal line in both scenes where it appears.
- The build contains 1,511 authored XMB rows and 4,491 localized references across 63 tables.

## 0.1.12 - 2026-12-11

- Added 239 English rows from 240 reviewed Federation cues, covering the end of the Odessa pursuit, the Belfast defense, the underwater pursuit, the island supply caches, and the opening of the air support mission. Preserved one timed ellipsis from the original.
- Added Operation 41, Grublo, and Minovsky particles to the glossary.
- Added cropped framebuffer captures to the debugger. Used a 720p radio diagnostic to identify captions that extended over the ammo HUD and tightened the affected translations.
- Retained the subtitled Federation opening. The build has 1,109 authored text rows and 3,291 localized references across 54 tables.

## 0.1.11 - 2026-12-11

- Added 80 reviewed Odessa pursuit cues, bringing the build to 870 authored XMB rows and 2,574 localized references across 42 tables.
- Added a subtitle pilot for the Federation desert introduction. It includes English captions for the two title cards and 18 timed dialogue cues matched to the game script. The original audio stream survives the remux byte for byte.
- Added support for repacking a movie archive in its original 2,048-byte sector layout and including the replacement clip in the build manifest.
- Verified the rebuilt opening and its transition to the first Federation mission in RPCS3.

## 0.1.10 - 2026-12-11

- Added 80 reviewed Odessa defense cues, bringing the build to 790 authored XMB rows and 2,334 localized references across 39 tables.
- Fixed the blank wingmate labels by rebuilding the main JP, KR, and US XMB string pools in their original order with two-byte terminators. Verified both English pilot names in the first playable Federation mission using the same JP table payload.

## 0.1.9 - 2026-12-11

- Reviewed 80 Federation cues covering the convoy withdrawal and Odessa. The build contains 706 authored XMB rows and 2,088 localized references across 39 tables.
- Added Efreet to the glossary alongside Efreet Nacht using Bandai Namco's English spelling.
- Updated the debugger to acknowledge pending stop packets before requesting another interruption.

## 0.1.8 - 2026-12-11

- Reviewed six region-specific storage and opening-movie strings against their KR and US source records.
- Restored the original wingmate labels while investigating how the HUD renders character names. Retained the English faction prompt, shorter first-mission radio call, and all 80 reviewed Federation cues from 0.1.7.

## 0.1.7 - 2026-12-11

- Reviewed 80 Federation cues across the Operation Desert Wind opening and transport rescue. Added 80 English rows across the two scenes. The build contains 624 authored rows and 1,848 localized XMB references across 36 tables.
- Translated the faction selector footer and the two wingmate names observed in the first playable Federation mission. Preserved the shorter name forms used by the KR table and fixed the builder to combine regional edits with shared translations.
- Shortened the first playable Federation radio call after measuring its clearance from the ammunition HUD.
- Added the 831st and 901st Mobile Suit Companies and the 104th Transport Regiment to the glossary.
- Extended Lua review to recognize multi-argument debug print calls. The report classifies 538 Japanese constants as direct debug output, leaving 79 for review.
- Verified the faction selector and revised radio layout in RPCS3. The wingmate HUD did not render the ASCII names, including six-letter names in a separate diagnostic build.

## 0.1.6 - 2026-12-11

- Reviewed 80 cues around Forward Command's withdrawal. Added 79 English lines and verified the timed silence cue in the original XMB. The build has 539 reviewed XMB rows and 1,599 localized references across 33 tables.
- Added an archive lookup for caption cues outside the Japanese text catalog and an option to include current reviewed text in review slices.
- Verified the first playable Federation radio call in RPCS3 and captured the text, wingmate HUD, and opening movie title card for layout checks.

## 0.1.5 - 2026-12-11

- Added 80 reviewed Federation sortie cues, including the canyon passage, the Big Zam encounter, and the first set of Phantom Sweep radio exchanges. The build has 460 reviewed XMB rows and 1,362 localized references across 33 tables.
- Added Big Zam and the mega particle cannon to the glossary and linked both names to Bandai Namco's English terminology.
- Added a source-to-build XMB coverage report and a Lua usage report that links extracted constants to their decompiled call context.

## 0.1.4 - 2026-12-11

- Reviewed 80 Federation operation cues, including 54 that share their Japanese source with the first mission. The English build contains 380 XMB rows and 1,122 localized references across 27 regional tables, plus 44 executable strings.
- Corrected the direction of Carmona's acknowledgment and the reaction to approaching reinforcements in both copies of the base-defense scene.
- Localized the PS3 game-list title and verified the updated `PARAM.SFO` fields. Added per-command pad poll counts for precise menu navigation.
- Verified the English Scenario menu and executable installation prompt in RPCS3 with the console language set to Japanese.
- Verified subtitle remuxing on Dolby Digital and stereo LPCM samples. Corrected the speech extraction path for LPCM tracks that already have a WAV header.
- Added a draft mode that keeps original line breaks and runtime format tokens outside the model response.

## 0.1.3 - 2026-12-11

- Added 80 reviewed Zeon radio lines, for 300 English XMB rows and 882 replacements across 18 regional tables.
- Added 44 English strings to the executable for save data, game data installation, storage, trophies, and network errors. The build validates the original string slots, format tokens, and line breaks before writing.
- Added a UI texture inventory and PNG decoder. Decoded all 786 pages in 31 top-level interface and loading assets and reused the decoder for both font previews.
- Tested rendering a subtitle into an MPEG-2 movie and remuxing it to PAMF. The rebuilt clip retained the exact Dolby Digital audio bytes. The pilot remains outside the game build.

## 0.1.2 - 2026-12-11

- Added 79 reviewed field-radio lines for a total of 220 English rows and 642 replacements across 18 regional tables. The builder accepts multiple reviewed files and rejects conflicting entries for the same text node.
- Captured the translated Scenario and difficulty menus. Added a savestate reader and verified it against the pad instruction and a 720p framebuffer from the saved difficulty menu.
- Added read-only PPU halt inspection and extended function traces with pointer argument samples. An unreadable stack range still leaves the halt unverified for code writes.
- Extracted one audio track from each of the 82 PAMF movie clips. Added local Japanese transcription with speech detection for subtitle review.
- Staged a further 80 reviewed Zeon radio lines for the next build.

## 0.1.1 - 2026-12-11

- Expanded the English test build to 141 authored XMB rows, including main-menu help and first-mission briefing text. Mirrored exact text matches into the other regional tables for 405 replacements across 15 files.
- Enabled the game's native per-glyph width path for printable ASCII and adjusted spacing in matching measure and draw paths. The same 720p menu prompt occupied 202 px with the font change and 254 px in 0.1.0.
- Exported 39 Japanese trophy records alongside the English text shipped on the disc.
- Added an interactive debugger session and a local draft tool for reviewing the remaining translation in scene order.

## 0.1.0 - 2026-12-11

- Added read-only PS3 disc identification and file inventory with an optional expected title ID check.
- Preserved Joliet names and joined the ISO's split file extents during extraction.
- Parsed 548 XMB assets and exported 27,011 Japanese references across the regional tables. Added extraction for 617 Japanese Lua constants and linked 5,646 timed caption cues to XMB lookup keys.
- Added the initial glossary and 114 English strings across 12 tables. The build relocates the replacement strings and updates their references.
- Added a muted portable RPCS3 launcher, GDB tools, an in-game pad hook, and direct two-buffer 720p capture. Verified the English main-menu footer in RPCS3.
- Decoded the two stock font atlases and added an offline proportional layout preview for measuring and comparing glyph bounds.
