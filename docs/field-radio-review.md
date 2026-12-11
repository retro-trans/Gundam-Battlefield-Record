# Field radio text review

Examined 80 of 80 cues in the first `caption0000.cap` review batch. Source IDs are in `work/source/caption-text.json` and fixes are in `work/translation/en/field-radio.json`. The batch contains dispatches, formation commands, status reports, and individual pilot acknowledgments. Most of these are short event responses. Nearby entries help establish who is issuing an order, but the order of independent events during a battle can change.

## Accuracy

Reviewed the English against the source and against each cue's neighbors. Left node `1572` unresolved because the label does not establish whether the speaker can look after their own subordinates or is commenting on the listener's ability. Nodes `1492`, `1228`, `1244`, and `1296` have weak subject evidence. `1492` is treated as self-directed because the same pilot's surrounding lines report damage and retreat. The other three keep the subject generic or collective when appropriate. Node `1260` keeps the brief resupply order and supplies the English imperative verb.

- Fixed direction or action at `1564`, `1548`, `1552`, `1200`, `1180`, `1220`, `1280`, `1256`, `1260`, `1264`, `1296`, and `1300`.
- Kept the possibility of an attack at `2860` and identified enemy machines without implying aircraft at `1508`, `3024`, `3036`, `3048`, `3052`, `3016`, and `3020`.
- Promoted known call signs and ranks across `1520`, `1168`, `2864`–`2892`, and `3016`–`3052`. Short spoken forms use Lieutenant and the surname. Full reports use Second Lieutenant and the verified English name where it is spoken.

## Editorial review

Read formation commands, pilot acknowledgments, and dispatches in their event context. Tightened the first-person returns at `1520` and `1168`, the resupply and damage calls at `1524`, `1488`–`1500`, and the informal reactions at `1232`, `1236`, `1248`, `1276`, and `3032`. Kept the controller's more precise register in the safety calls `2856`–`2892`. Runtime speaker attribution remains to be checked.

## Proofreading

Checked 79 English rows for spelling, glossary names, punctuation, whole words, and line boundaries. The three source multiline rows keep their original newline counts. These rows are included in 0.1.2. Display fit and playback timing are pending.

## Second batch, Zeon field radio

Examined 80 of 80 consecutive cues after the unresolved `ur0104_f`, from `zr0172` (node `1308`) through `zr0135` (node `1448`). The English is in `work/translation/en/zeon-field-radio.en.json`. Battle events can play independently, so adjacent cues establish the reporting conventions without requiring the player to hear them in that order.

**Accuracy.** Used first person for the units initiating an engagement at `1308` and `1436`, and for the wing pilot's ammunition at `1320`. At `2236`, the following resupply cue supports the warning being directed at the captain. At `2308` and `1416`, the source leaves the attacker unnamed. The target is the listener as in the adjacent directed notifications at `2312` and `1420`. At `2340` the controller's surprise makes the second clause a rhetorical question. `1352` and `1356` use Lieutenant Ahrens to match the earlier rank and surname convention. `2252` and `2256` distinguish estimated strength still active from the units already neutralized.

**Editorial review.** Retained concise controller diction in the countdowns `2212`–`2232` and more relaxed pilot reactions in `1312`–`1324`, `1340`, and `1424`. `2204` keeps the plea to win, `1292` responds directly to the concern about running out of ammunition, and `1412` preserves the pilot's understatement. The English uses full `mobile suit` when identifying a unit type and the shorter `suit` for repeated radio calls when the type is already clear.

**Proofreading.** Checked all 80 rows for punctuation, glossary names, complete phrases, and alignment with the source cue. Nodes `2256`, `2296`, and `1428` keep their original line breaks. The builder validated every original Japanese reference and control token. The build preview includes 240 regional replacements for this batch. Rendered width, runtime speaker attribution, and timing still need in-game playback.

## Third batch, Federation operations

Examined 80 of 80 cues across `caption0020.cap`, `caption0021.cap`, and the opening cue of `caption0022.cap`. `caption0020.cap` contains 54 exact Japanese matches to mission-one lines already in `starter.en.json`. The overlapping exchanges retain the same English in both sets. The other 26 cues received new translations. The next three cues in `caption0022.cap` establish that the squad is forcing a passage through obstructed terrain.

**Accuracy.** In the repeated base-defense scene, the pilot at `0020:196` accepts that the pilot must be careful. The earlier translation read like advice to the commander. `0020:144` reacts to the arrival of more enemies, with the enemy machine only identified in the next cue. Both changes were carried back to the matching mission-one lines. `0021:88` starts a sweep and states the platoon's objective. `0021:60` keeps the MS-15 as the primary target while allowing the squad to engage enemy units that obstruct it. `0022:40` gives both the objective of forcing a passage and the need to keep the Zeon remnants in check.

**Editorial review.** Preserved the 101st Special Operations Platoon designation from the earlier dialogue. Control's requests at `0021:16`, `0021:40`, and `0021:44` use direct tactical phrasing. The captain's request and Control's acknowledgment at `0021:76`, `0021:72`, and `0021:68` form a short exchange. The final lines at `0021:32` and `0021:36` preserve the unresolved threat across two cues.

**Proofreading.** Checked all 80 cues for spelling, machine IDs, line boundaries, and English consistency with the shared base-defense scene. The translated cues are staged in `federation-operations.en.json`. Display fit and speaker attribution remain open.

## Fourth batch, Federation sorties

Examined 80 of 80 cues, covering the remaining 17 in `caption0022.cap`, all 22 in `caption0023.cap`, and the first 41 in `caption0100.cap`. The new English is in `federation-sorties.en.json`. The first two cues after the batch were checked as context for the withdrawal exchange.

**Accuracy.** Kept the enemy positions east and west of the route at `0022:12` and the Dom's approach from behind at `0022:60`. `0023:64` specifically warns against moving in front of the Big Zam. The rearguard call at `0100:160` supports reading `0100:156` as a pursuit of the enemy command. `0100:532` keeps the speaker's concern about dying or losing an unfamiliar teammate. `0100:112` preserves the interruption within the appeal for help. The attribution of `0100:180` remains uncertain. English keeps it as a speaker's immediate effort to refocus.

**Editorial review.** Kept Carter's hostility toward the brass distinct from the captain's direct orders and Control's concise status reports. `0100:564` asks what landed Cherie in this assignment, and `0100:536` gives her own account in a measured tone. Preserved the reference to Solomon and the Big Zam's established English name. [Bandai Namco](https://gget.ggame.jp/en/titles/detail.php?t=xl8qjaza)

**Proofreading.** Checked all 80 rows for names, repeated radio phrases, placeholder safety, and row boundaries. Four rows carry their original newline. The build preview validated all 80 source nodes and found 240 new localized references across the regional copies. In-game speaker and display checks are pending.

## Fifth batch, the withdrawal

Examined 80 of 80 cues in `caption0100.cap`, from `$cpt_0100_0122` through `$cpt_0100_0068`, including nearby calls on both sides of the range. The reviewed English for 79 cues is in `federation-withdrawal.en.json`. The FNV-1 key for `$cpt_0100_0081` resolves to XMB node `588`. The source uses a timed ellipsis for the beat after the question about Courand.

**Accuracy.** Node `172` reports trouble shaking the pursuers. Node `128` orders the troops to stop the opposing withdrawal. Node `316` is the pilot's angry defense of speaking up. Node `44` understands Courand's restraint as awareness that another person is in the cockpit. Node `500` addresses a Major. The call at `92` reads as a reaction from the side pursuing headquarters based on the units discussed in nearby calls. The exact speaker at `528` still needs checking. The line retains the refusal without supplying its subject matter.

**Editorial review.** Preserved the clipped distinction between Forward Command's instructions, the squad's reactions and the Zeon calls. Kept the existing Courand and Phantom Sweep Corps spellings. Node `320` repeats the line at `556` verbatim. Rechecked the incomplete clauses at `28`, `380` and `476` against the source and nearby cues.

**Proofreading.** Matched all 79 entries to their XMB nodes and checked their punctuation and original line breaks. The build preview validated their control codes and reported 237 regional replacements. In-mission speaker attribution and layout still need checking for this batch.

## Sixth batch, Desert Wind and the transport rescue

Examined 80 of 80 cues from `caption0100.cap/$cpt_0100_0064` through `caption0101.cap/$cpt_0101_0025`, with two additional cues on each side. The 80 reviewed entries are in `federation-transport.en.json`.

**Accuracy.** `0100:516` asks whether contact with Command has been restored. `0100:260` holds position until the operation starts. `0100:348` reads as the captain giving a collective return-fire order to Two and Three, with speaker attribution still to confirm in play. `0101:252` is a Zeon order to attack before the Federation units link up. `0101:224` orders destruction of the whole machine if its cargo is about to fall into Zeon hands. The source leaves the specific vehicle unstated. `0101:96` is a report addressed to Major Mao.

**Editorial review.** Kept the Company and Regiment designations, Carter's sarcasm about the late main force at `0100:288`, and the reflective cadence at `0101:188`. The exact speaker at `0100:492` remains to be confirmed. Its anger is directed at the late group. `0101:220` preserves the transport crew's unfinished reaction to reinforcements being so close.

**Proofreading.** Verified one English row per cue, all source line breaks, control tokens, and glossary references. The build preview validates the two source tables and their 240 regional replacements. Longer orders, briefing copy, and the two inferred speaker attributions need runtime checks.

## Seventh batch, convoy withdrawal and Odessa

Examined 80 of 80 cues from `caption0101.cap/$cpt_0101_0026` through `caption0102.cap/$cpt_0102_0078`, plus two context cues at either end. `federation-odessa.en.json` contains the reviewed rows.

**Accuracy.** `0101:88` asks for thanks, and the following exchange concerns taking that thanks while it is still available. `0101:112` reads Zeon's persistence as a sign of its own supply shortage. `0102:212` reverses the draft's escape direction: the Efreet got away and the squad suspects the pilot let them go. `0102:452` recognizes the opposing pilot's skill. `0102:460` keeps the second half of the pilot's dilemma open-ended. The attribution of the pursuit order at `0102:272` and the implied speaker in `0102:340` still need playback confirmation.

**Editorial review.** Kept distinct voices for Command, the transport crew and Phantom Sweep. Retained the established 104th Transport Regiment and Odessa spellings. `0102:208` uses the spoken short name Efreet. [Bandai Namco's Efreet reference](https://gget.ggame.jp/en/titles/detail.php?t=n2ts4d91)

**Proofreading.** Matched the 80 source nodes and original line breaks, checked glossary and control tokens, and retained the fragmented calls and pauses. In-mission fit and branch coverage remain open.

## Eighth batch, the defense of Odessa

Examined 80 of 80 cues from `caption0102.cap/$cpt_0102_0079` through `$cpt_0102_0000`, with two neighboring cues on both sides. `federation-odessa-defense.en.json` contains the reviewed text.

**Accuracy.** `0102:60` identifies the suit in the present fight as one captured when Odessa Base was retaken. `0102:72` asks how the enemy has it now. `0102:372` is the attacking side asking about the base's gun emplacements. `0102:444` keeps the character's thought about avoiding cockpits unfinished. It follows the earlier scene about Courand's restraint. `0102:12` uses a neutral referent while the speaker and the person who noticed remain uncertain.

**Editorial review.** Retained the distinction between Federation defense orders and Zeon's reaction to the base fire. Preserved the fragmented reaction at `0102:56`, the nervous laugh at `0102:196`, and Carter's resentment about the military cuts. Efreet, Odessa and Captain Courand follow the glossary.

**Proofreading.** Checked all 80 node identities, original line breaks, controls and interruptions. Longer radio calls and the briefing still need layout checks in play.

## Ninth batch, the Odessa pursuit

Examined 80 of 80 cues from `caption0102.cap/$cpt_0102_0003` through `caption0103.cap/$cpt_0103_0096`, including adjacent calls at each end. The English build input is `federation-odessa-pursuit.en.json`.

**Accuracy.** `0103:384` is the squad's inference that the Efreet may be with whatever the rearguard is protecting. `0103:332` acknowledges that the squad has no good way to resolve the uncertainty if the suit stays off radar. `0103:216` is the pursuers' assessment that the rearguard is prepared to die and take the pursuers with them. The exact speaker at `0103:232` and the subject implied in `0103:124` need checking in play. The latter leaves the destination as the speaker's current position.

**Editorial review.** Kept the defending and pursuing sides distinct. Retained the troops' nickname for the spiked suit, and reproduced the return order identically at `0103:288` and `0103:312`. Kept the trailing thoughts at `0103:212`, `0103:304` and `0103:344` open.

**Proofreading.** Confirmed all 80 source identities, line-break counts and runtime tokens. The new pursuit briefing and longest calls still need a display check.

## Tenth batch, the end of the pursuit and the Belfast attack

Examined 80 of 80 cues from `caption0103.cap/$cpt_0103_0097` through `caption0104.cap/$cpt_0104_0044`, with two context cues on both sides. The build reads `federation-belfast.en.json`.

**Accuracy.** `0103:60` reacts to the unit's effectiveness. The adjoining Zeon remarks concern the unexpected Federation unit and its absence from their records. `0104:48` contrasts Courand's observed piloting ability with rumors about his reputation. `0104:60` attributes the instrument damage to the preceding fight. `0104:68` sends Two and Three back to resupply while Courand pursues the stolen supplies. The speaker at `0104:112` recognizes the regional force's movements but cannot identify the reinforcing unit. Its faction and the speaker at `0104:404` still need confirmation. The Belfast order of events matches the contemporary scenario description. [Dengeki Online](https://dengekionline.com/elem/000/000/175/175887/)

**Editorial review.** Preserved the difference between the command reports and the pilots' complaints about the hazard pay and back-to-back fights. Kept the hesitation at `0103:188` and `0104:348`. Used Operation 41 consistently with the earlier withdrawal exchange and kept Godwin's and Courand's ranks distinct.

**Proofreading.** Checked all 80 XMB node identities, line boundaries and runtime tokens, including the ordinals for Two and Three and all nine cues with explicit line breaks.

## Eleventh batch, the Belfast defense and underwater pursuit

Examined 80 of 80 cues from `caption0104.cap/$cpt_0104_0052` through `caption0105.cap/$cpt_0105_0010`, with two context cues on both sides. `federation-belfast-underwater.en.json` contains 79 localized rows. The source cue `$cpt_0104_0065` resolves to an ellipsis at node `216` and keeps its original timing and text.

**Accuracy.** `0104:204` denies retreat because the city depends on the port. `0104:16` assigns the pilot on standby to guard the hangar as a precaution. `0104:376` draws on underwater test experience, with pilot attribution pending. `0105:16` reads as a refusal to send a damaged suit that would slow Courand down, based on the decision about resupply around it. The exact speaker still needs confirmation.

**Editorial review.** Kept the allusion to Operation 41 across `0104:208` and `0104:220` as two separate beats. Preserved the hesitation at `0104:212` and `0104:288`. Used Grublo for the underwater mobile armor at `0105:28`. [Gundam Wiki's Grublo entry](https://gundam.wiki.cre.jp/wiki/グラブロ) · [Operation 41 reference](https://gundam.wiki.cre.jp/wiki/戦闘・作戦#41号作戦)

**Proofreading.** Checked the 79 English rows against their source identities, line breaks, interruptions, runtime tokens and glossary spellings. The briefing and individual Belfast branches still need in-game layout and speaker checks.

## Twelfth batch, the island supply caches and air support

Examined 80 of 80 cues from `caption0106.cap/$cpt_0106_0040` through `caption0107.cap/$cpt_0107_0001`, with two context cues on both sides. The reviewed text is in `federation-island-operations.en.json`.

**Accuracy.** `0106:136` and `0106:100` give the same withdrawal order in two result branches. `0106:132` reports that only the bare minimum of supplies was recovered. `0106:104` acknowledges trouble coordinating with the regional forces. The speaker and allegiance implied at `0106:192` remain uncertain. `0107:4` leaves the timing of the airstrike request to Courand after the enemy is located. The location report and coordinates at `0107:128` support reading the source verb as acquisition of an enemy contact.

**Editorial review.** Kept the pun about getting out of depth at `0106:76`, the speaker's self-reproach at `0106:88` and the sarcasm at `0107:144`. Preserved the unfinished thought at `0107:140`. Distinguished battlefield calls from the briefings and retained the established spelling of Minovsky particles. [Minovsky terminology](https://www.gundamunofficial.com/archive/entertainmentbible01.html)

**Proofreading.** Verified all 80 node identities, source line breaks, glossary terms, runtime tokens, and the repeated withdrawal order. The longer briefing cues and branch-specific speaker attributions still need in-game checks.

## Thirteenth batch, air support and crossed radio traffic

Examined 80 of 80 cues from `caption0107.cap/$cpt_0107_0002` through `caption0108.cap/$cpt_0108_0176`, plus two context cues on either side. The build reads `federation-crossed-radio.en.json`.

**Accuracy.** `0107:68` gives the squad its spotting job for the air wing. `0108:424` is the Zeon side's concern that the Federation heard its traffic. `0108:356` distinguishes what the enemy can see from what the squad can see. `0108:404` keeps the order to minimize losses without naming its speaker. The exact speakers at `0108:264` and `0108:280` still need playback confirmation.

**Editorial review.** Preserved the cut-off references to Varuna's Tears at `0108:412` and `0108:436`, the pause at `0108:288`, and the nickname for the Efreet. Kept the opposing voices separate across the radio interference.

**Proofreading.** Verified all 80 source nodes, line breaks and controls. Estimated mission-caption widths against the observed 720p radio screen.

## Fourteenth batch, the jungle rendezvous and Operation 41 flashback

Examined 80 of 80 cues from `caption0108.cap/$cpt_0108_0177` through `$cpt_0108_0050`, with two context cues on each side. The English is in `federation-jungle-rendezvous.en.json`.

**Accuracy.** `0108:572` connects the name Varuna's Tears with the shooting-star story from `0108:596`. `0108:100` uses Courand's rank at the time of Operation 41. `0108:24` names Bob Rock and describes the power cutoff arranged by command. `0108:492` preserves the implication that Cherie has reason to shoot Courand. The speaker's exact motive remains unstated.

**Editorial review.** Kept Courand's apologies and Cherie's responses as separate beats. Used 04th Company and Southeast Asia Command consistently. Shortened the repeated panic call at `0108:672` and `0100:400` identically to fit the measured radio width.

**Proofreading.** Matched the 80 source nodes, interruptions and line boundaries. The briefing with the long rendezvous instruction still needs its own display check.

## Fifteenth batch, jungle counterattack and New Yark briefing

Examined 80 of 80 cues from `caption0108.cap/$cpt_0108_0051` through `caption0109.cap/$brief_rm0748`, with neighboring cues on both sides. The build reads `federation-jungle-counterattack.en.json`.

**Accuracy.** `0108:560` points to the report from the unit sent to Britain. `0108:796` calls for stopping whatever has turned the battle against the speaker's side. `0109:452` makes the urgency of the New Yark mission the reason for deploying without the regional forces. The speaker of `0108:216` still needs playback confirmation.

**Editorial review.** Left the thoughts at `0108:540`, `0108:748` and `0108:824` unfinished and kept the repeated warning to Cherie identical.

**Proofreading.** Verified all 80 rows, the repeated enemy-force confirmation, and the New Yark spelling.

## Sixteenth batch, New Yark

Examined 80 of 80 cues from `caption0109.cap/$cpt_0109_0088` through `$cpt_0109_0016`, with context cues on both sides. The build reads `federation-new-yark.en.json`.

**Accuracy.** `0109:64` addresses Lieutenant Hugh Carter. `0109:380` has Courand take responsibility for letting his guard down. `0109:32` reports that the uprising is simultaneous and extends beyond New Yark. `0109:240` places the second supply drop at a different location. The speaker at `0109:196` still needs in-game confirmation. [New Yark scenario reference](https://gundam.m.wiki.cre.jp/wiki/ニューヤーク)

**Editorial review.** Kept the squad's jokes before the next mission distinct from Courand's response to Carter's death. Preserved the open ends at `0109:336`, `0109:396` and `0109:152`, and retained the Zeon troops' nickname for Phantom Sweep.

**Proofreading.** Checked all 80 cues, source breaks, ranks and runtime controls. Screened the mission lines with the 720p caption estimator.

## Seventeenth batch, the New Yark ambush and radar defense

Examined 80 of 80 cues from `caption0109.cap/$cpt_0109_0017` through `caption0110.cap/$cpt_0110_0023`, plus nearby cues. The English is in `federation-radar-defense.en.json`.

**Accuracy.** `0109:192` identifies the ambush calls as open-channel traffic. `0110:20` and `0110:24` issue related scramble orders. `0110:336` identifies the base command room as the speaker. `0110:392` refers to a defensive battle in JP and a defensive line in KR and US. All three readings are translated.

**Editorial review.** Kept the urgency of the base crew and the pilots' dry remarks distinct. Preserved the interrupted question at `0110:276` and the half-finished thought at `0110:124`.

**Proofreading.** Confirmed the 80 source cues and the two direct locale rows. All five batches total 383 estimated mission-caption widths and 17 briefing rows that need their own layout checks.

## Eighteenth batch, radar relief and the opening at Augusta

Examined 80 of 80 cues from `caption0110.cap/$cpt_0110_0024` through `caption0111.cap/$cpt_0111_0025`, with two neighboring cues on either side. The build reads `federation-radar-augusta.en.json`.

**Accuracy.** `0110:188` asks why the attackers want the radar down, while `0110:216` voices the opposing concern about repairs. `0110:228` compares the new arrivals with a unit's report. `0111:156` asks whether the test pilot has deployed. The exact speakers at `0110:196` and `0111:52` still need playback confirmation. [Federation mission reference](https://wikiwiki.jp/ps3-gundam/連邦軍シナリオモード)

**Editorial review.** Kept the pay complaint, the support crew's alarm and the attacker's frustration distinct. Preserved the ghost-hunter wordplay at `0111:268` and `0111:100`.

**Proofreading.** Matched all 80 source nodes, line breaks, briefings and interrupted cues.

## Nineteenth batch, the defense and evacuation at Augusta

Examined 80 of 80 cues from `caption0111.cap/$cpt_0111_0026` through `caption0112.cap/$cpt_0112_0037`, with two context cues on each side. The build reads `federation-augusta-defense.en.json`.

**Accuracy.** `0111:220` sends Kamal and Jaime directly to an assigned position. `0111:296` describes the uncertainty over the suspected nuclear weapon. `0111:412` responds to Courand saying that he's alive at `0111:408`. The response speaker still needs confirmation.

**Editorial review.** Preserved the unfinished warning at `0111:392` and Cherie's stars refrain at `0111:360`. Distinguished the defenders' repeated status reports from the personal exchanges. Kept Kamal and Jaime's distinct ranks.

**Proofreading.** Confirmed all 80 source identities and the repeated warning pairs at `0111:316/336` and `0111:328/332`.

## Twentieth batch, the approach to Aden and Cherie's promise

Examined 80 of 80 cues from `caption0112.cap/$cpt_0112_0030` through `caption0113.cap/$cpt_0113_0122`, with two context cues on either side. The build reads `federation-aden-approach.en.json`.

**Accuracy.** `0112:84` orders the defense to delay the attackers and does not require shootdowns. `0113:44` distinguishes the people attempting the launch from those trying to stop it. `0113:460` calls back to Courand trusting Cherie to cover him. `0113:364` distinguishes Africa Command from South Asia Command.

**Editorial review.** Kept Cherie's third-person self-reference at `0113:68`, the distinction between thanks and apology at `0113:8/12`, and the unfinished thought at `0113:512`. The exact speakers at `0113:344` and `0113:432) need in-game confirmation.

**Proofreading.** Checked all 80 rows against their archive identities and controls. Kept the HLV abbreviation used by the game.

## Twenty-first batch, the HLV launches at Aden

Examined 80 of 80 cues from `caption0113.cap/$cpt_0113_0121` through `$brief_rm0985`, with two adjacent cues on both sides. The build reads `federation-aden-launch.en.json`.

**Accuracy.** `0113:368` addresses the HLV crew through another speaker. `0113:252` explains the commander's debt to the people buying time. `0113:192` and `0113:196` are separate launch-count updates. The speaker in the brief reflection at `0113:320` needs playback confirmation.

**Editorial review.** Preserved the Zeon terms Spacenoids and hyenas, and the unfinished threat at `0113:104`. Retained Operation Varuna's Tears in the debrief.

**Proofreading.** Checked all 80 cues for node identity, rank, line breaks, and consistent rendering of HLV.

## Twenty-second batch, the lunar briefing and Musai engagement

Examined 80 of 80 cues from `caption0113.cap/$brief_rm0986` through `caption0115.cap/$cpt_0115_0039`, with adjacent context cues on both sides. The build reads `federation-lunar-sortie.en.json`.

**Accuracy.** `0113:520` keeps the estimate of how many major sites are within range of the lunar mass driver. `0115:24` explains where pursuing aboard the Thoroughbred would lead to a battle. `0115:176` separates intelligence support from covering fire. `0115:80` reports that the Musai is past the interception limit. [Musai classification](https://www.gundam-the-origin.net/en/mechanical/0102.html) · [Bandai Namco's Bigro reference](https://gget.ggame.jp/en/titles/detail.php?t=c5b32jfb)

**Editorial review.** Kept the Zeon bridge crew's escalating alarm distinct from the Federation mechanic's report. Used the established 7th Gundam, Musai and Bigro names. The speaker at `0115:144` still needs playback confirmation.

**Proofreading.** Matched all 80 rows and retained the original line breaks, controls and brief interjections.

## 0.1.14 radio fit review

Reviewed the 26 older mission rows estimated at 850 px or wider. Tightened the English against the Japanese and the existing reviewed context, preserving the cue boundaries and runtime tokens. The revised estimates range from 560 to 723 px. A further 85 older mission rows remain above the 734 px estimate.

- `0001:124`, `0020:212`, `0021:84`, `0022:40`.
- `0100:32`, `0100:40`, `0100:128`, `0100:224`, `0100:264`, `0100:280`, `0100:288`, `0100:460`, `0100:584`, `0100:592`.
- `0101:84`, `0101:204`.
- `0102:28`, `0102:240`, `0102:332`, `0102:476`, `0102:496`, `0102:504`.
- `0103:112`, `0103:116`, `0103:156`, `0103:364`.

## Twenty-third batch, the lunar breakthrough

Examined 80 of 80 cues from `caption0115.cap/$cpt_0115_0038` through `caption0116.cap/$cpt_0116_0045`. The build reads `federation-lunar-breakthrough.en.json`.

**Accuracy.** `0116:200/204` report that Lunar Command reinforcements have arrived and additional units are coming. `0116:208` asks about the fate of the first wave. `0116:260` expresses Zeon's hopes for the Invisible Knights. The readings John and Rat in `0116:172` are provisional romanizations.

**Editorial review.** Kept the bridge crew's alarm distinct from the pilots' personal concern. Preserved the cutoff at `0116:276`.

**Proofreading.** Matched all 80 source identities, line breaks and controls.

## Twenty-fourth batch, the approach to the mass driver

Examined 80 of 80 cues from `caption0116.cap/$cpt_0116_0042` through `caption0117.cap/$cpt_0117_0050`. The build reads `federation-mass-driver-approach.en.json`.

**Accuracy.** `0117:448` refers back to Cherie's telling of Varuna's Tears at `0108:668`. `0117:436` refers to those who gave their lives for the operation. The first-person reading at `0117:48` preserves the resolve to live and end the fighting. The speaker still needs playback confirmation.

**Editorial review.** Kept repeated references to Earth's shooting stars and the unfinished expressions of grief at `0117:80/84`.

**Proofreading.** Matched all 80 rows and checked the Varuna's Tears reference and Fritz's name.

## Twenty-fifth batch, the mass-driver finale and free missions

Examined 80 of 80 cues from `caption0117.cap/$cpt_0117_0051` through `caption0124.cap/$cpt_0124_0001`. The build reads `federation-mass-driver-finale.en.json`.

**Accuracy.** `0117:8` refers to Augusta Base being targeted again. `0117:328` makes destroying the cannon a last resort. `0117:460/464` distinguishes the two sides of the duel. The independent sorties begin at `caption0119.cap`.

**Editorial review.** Kept the shift from the duel and the pilots' farewells to direct mission instructions. Used one wording for each of the nine identical free-mission briefings shared across 15 XMB tables.

**Proofreading.** Checked 50 story rows, 12 free-mission radio rows and 45 distinct XMB rows for the nine shared briefings. All 1,689 linked Federation story cues in `caption0100.cap` through `caption0117.cap` now have English. Two timed ellipses retain their original content.

## Twenty-sixth batch, free missions and the Zeon opening

Examined 80 of 80 cues from `caption0125.cap/$cpt_0125_0001` through `caption0150.cap/$cpt_0150_0047`. The build reads `free-missions-zeon-opening.en.json`.

**Accuracy.** Checked the source identity of each reused briefing. `0150:104` tells the support vehicle to check for a changed escape route after the pilots run their own numbers.

**Editorial review.** Kept Ailos's sarcasm distinct from the alarm of the Federation defenders. Shared repeated defense calls with the Federation wording where the source and situation match.

**Proofreading.** Matched 53 new rows. Twenty-seven briefing cues refer to 135 already reviewed copies of the nine briefings.

## Twenty-seventh batch, the Invisible Knights take the field

Examined 80 of 80 cues from `caption0150.cap/$cpt_0150_0048` through `caption0151.cap/$cpt_0151_0075`. The build reads `zeon-operation-opening.en.json`.

**Accuracy.** `0150:52` has the commander protect the pilots while they seize the suits. `0150:224` puts Erik at the rear with Ailos and Fritz ahead. `0150:164/168` link the operation's promise to the shame of being made to survive. `0151:24/32` keep the Federation breakout orders and the pilots' uncertainty distinct.

**Editorial review.** Retained Estelle's stammer, the speech before deployment, the unfinished Federation calls at `0150:328/332` and the pilot's mounting panic at `0151:20`. `0151:256` reads as a threat directed at the enemy. The exact speaker still needs playback confirmation.

**Proofreading.** Matched all 80 rows and verified the established spellings Ailos Bade, Fritz Bauer and Estelle Firine.

## 0.1.15 radio fit review

Revised all 85 older rows flagged by the 0.1.14 estimate. Checked each against the original to retain direction, repeated lines, interruptions and control characters. The estimate measured 1,920 translated mission rows against the 734 px radio width and reported zero overlaps. The 58 new authored rows outside mission groups need separate screen checks.

- 0001 nodes 100, 180, 196, 200, 212, 220, 228.
- 0020 nodes 28, 44, 152, 160, 180, 192, 204.
- 0021 nodes 12, 16, 48, 60, 88, 92.
- 0022 nodes 12, 36, 72.
- 0023 nodes 40, 64, 76, 80, 88.
- 0100 nodes 4, 28, 44, 52, 68, 80, 144, 188, 232, 276, 296, 408, 444, 472, 484, 508, 564.
- 0101 nodes 16, 52, 100, 108, 168, 196, 212, 252, 272, 292.
- 0102 nodes 4, 36, 56, 68, 92, 148, 156, 228, 232, 328, 392, 400, 420, 436, 440, 448, 472.
- 0103 nodes 48, 84, 92, 96, 124, 132, 200, 212, 220, 236, 288, 312, 332.

## Twenty-eighth batch, the canyon counterattack

Examined 80 of 80 cues from `caption0151.cap/$cpt_0151_0074` through `caption0151.cap/$cpt_0151_0035`. The build reads `zeon-canyon-counterattack.en.json`.

**Accuracy.** `0151:176` reads the turnabout as a report from the allies being pursued. They turn back to complete the pincer. `0151:180` explains that a drop below half strength will let the enemy break through. Kept the separate 10, 30 and 40 percent loss calls and the failure beyond 50 percent.

**Editorial review.** Distinguished the unit retreating toward Odessa from the Zeon pilots arriving behind it. Preserved the interruption at `0151:292` and the exchange about fighting from behind at `0151:212/224/220`.

**Proofreading.** Matched all 80 source identities and their line breaks. The exact speaker in `0151:176` still needs playback confirmation.

## Twenty-ninth batch, taking the Efreet Nacht

Examined 80 of 80 cues from `caption0152.cap/$brief_zm0117` through `caption0153.cap/$cpt_0153_0027`. The build reads `zeon-efreet-infiltration.en.json`.

**Accuracy.** `0152:4` sends Erik into the test area alone after the diversion thins its guard. `0152:192` tells Estelle to support Erik while the speaker handles intelligence for the diversion team. `0153:328/324` concern holding back around Tatiana without giving her away.

**Editorial review.** Preserved Erik's familiarity with the Nacht, Fritz's impatience and the defenders' alarm. `0152:200` reads as Fritz's retort to Ailos. The voice still needs confirmation.

**Proofreading.** Matched 84 XMB rows. The garrison briefing at `$brief_zm0119` uses identical source text across five tables.

## Thirtieth batch, the Odessa withdrawal

Examined 80 of 80 cues from `caption0153.cap/$cpt_0153_0028` through `caption0154.cap/$cpt_0154_0019`. The build reads `zeon-odessa-withdrawal.en.json`.

**Accuracy.** `0153:308` directs the pilots to aim away from cockpits. `0153:60/64` describe the other pilot's opposing obligation to survive and keep fighting. Kept Tatiana in the Invisible Knights' calls and retained the established undercover name wherever the Federation uses it.

**Editorial review.** Retained the contrast between Fritz's frustration and Ailos's composure. `0153:260` identifies the voice just heard as the basis of the recognition.

**Proofreading.** Matched 84 XMB rows, including the five occurrences of the shared caution instruction at `$brief_zm0192`. The glossary follows Christo Doerr's surname for Tatiana, with the game character reference supporting their sibling relationship. [Zeon character profiles](https://wikiwiki.jp/ps3-gundam/ジオン軍キャラクター)

## Thirty-first batch, the Atlantic supply recovery

Examined 80 of 80 cues from `caption0154.cap/$cpt_0154_0012` through `caption0155.cap/$cpt_0155_0028`. The build reads `zeon-atlantic-recovery.en.json`.

**Accuracy.** `0154:104/120` distinguish the rear guard's goal of delaying the enemy from the reverse outcome. `0155:176` asks whether the main enemy force is holding back. `0155:116` covers the branch with no cargo recovered and the need to save the team.

**Editorial review.** Kept the Federation's shock at reinforcements, the rear guard's relief and the Zeon pilot's anger at the captured Z'Gok distinct. `0154:12` reads as a taunt from a nearby opponent. The exact speaker still needs playback confirmation.

**Proofreading.** Checked all 80 rows, including the five recovery sites and the progression from four remaining containers to zero. Verified the four mobile suit names against the glossary. [Mobile suit encyclopedia](https://gundamunofficial.com/archive/msencyclopedia.html)

## Thirty-second batch, the jungle breakthrough

Examined 80 of 80 cues from `caption0155.cap/$cpt_0155_0029` through `caption0156.cap/$cpt_0156_0013`. The build reads `zeon-jungle-breakthrough.en.json`.

**Accuracy.** `0156:196/248/296` distinguish the 301st, 306th and 302nd companies. `0156:212` asks where the Invisible Knights can break through the enemy position. `0156:76` has the pilot offer to take the risk on the commander's behalf.

**Editorial review.** Retained the impatience of the underwater exchange and the growing fear of running out of ammunition. Kept the unfinished warning at `0156:168`.

**Proofreading.** Matched all 80 source rows. The 375 new mission-caption rows across all five batches pass the calibrated width estimate. The other 33 authored rows need their own layout checks.

## Thirty-third batch, the ambush at the jungle base

Examined 80 of 80 cues from `caption0156.cap/$cpt_0156_0014` through `caption0157.cap/$cpt_0157_0161`. The build reads `zeon-jungle-ambush.en.json`.

**Accuracy.** Matched the ambush exchanges in `0157:300/304/308/312/328/724/740/744/748/752/760/776` to their counterparts in the Federation's `0108` table. Kept the name Cherie in the shared encounter and Tatiana in the subsequent Invisible Knights exchange. `0157:248` asks whether Fritz was taken down. It preserves the speaker's uncertainty.

**Editorial review.** Kept the sudden explosion and confusion distinct from the orders to cover the retreat. `0157:384` treats the Earth's magnetic field as a possible cause of radio interference.

**Proofreading.** Checked all 80 rows and matched the shared battle calls to the reviewed Federation wording where the sources agree. [Zeon scenario reference](https://wikiwiki.jp/ps3-gundam/ジオン軍シナリオモード)

## Thirty-fourth batch, evacuation and Tatiana's farewell

Examined 80 of 80 cues from `caption0157.cap/$cpt_0157_0162` through `caption0157.cap/$cpt_0157_0167`. The build reads `zeon-jungle-evacuation.en.json`.

**Accuracy.** `0157:456` has the rear guard question whether they can shake the pursuit before accepting the need to do it. `0157:16/20` identify what the Nacht's jammer does to enemy radar. `0157:28/32` distinguish the wingmates' support suits from Erik's Nacht.

**Editorial review.** Preserved the apparent third-person detachment when Tatiana uses both her names at `0157:584/592`. `0157:580` conveys that Erik sees her as an older sister. `0157:192` retains the pilot's uncertain realization after firing.

**Proofreading.** Checked 79 translated rows and verified the untouched four-ellipsis cue `$cpt_0157_0176` at node 120 in all three regional tables.

## Thirty-fifth batch, Fritz's aftermath and the radar attack

Examined 80 of 80 cues from `caption0157.cap/$cpt_0157_0170` through `caption0158.cap/$cpt_0158_0019`. The build reads `zeon-fritz-aftermath.en.json`.

**Accuracy.** The retreat dialogue and the earlier clearing of the encirclement appear in separate groups. At `0157:504/620`, the command to take units one at a time refers to the divided Federation units. `0158:144` keeps the radar station as the primary objective while acknowledging the enemy suits.

**Editorial review.** Preserved the falling-tears image at `0158:224` and the different tone of Erik's addresses to Fritz and Tatiana. The exact tone and addressee of `0158:216` still need playback confirmation.

**Proofreading.** Checked all 80 cues. The cross-campaign responses at `0157:96/108` share the established wording.

## Thirty-sixth batch, the Gaw raid and island stations

Examined 80 of 80 cues from `caption0158.cap/$cpt_0158_0020` through `caption0159.cap/$cpt_0159_0023`. The build reads `zeon-radar-and-islands.en.json`.

**Accuracy.** `0158:240/232` establish the sequence of disabling radar-linked air defenses, clearing the skies and beginning the Gaw raid. `0159:160` requires both defending captured sites and taking the last communications station.

**Editorial review.** Preserved Gustavo's self-introduction, the Federation defenders' confusion and the repeated island status calls. Larry Hughes at `0159:208` is a provisional English spelling based on the source. [Gaw listing](https://fr.gundam-official.com/mecha/b31q3t71xhdndzwdgjgr1x07)

**Proofreading.** Matched all 80 cues. All six island-secured calls and four facility-recapture prompts use consistent wording across triggers.

## Thirty-seventh batch, the urban diversion

Examined 80 of 80 cues from `caption0159.cap/$cpt_0159_0020` through `caption0161.cap/$cpt_0161_0006`. The build reads `zeon-islands-and-diversion.en.json`.

**Accuracy.** Kept the original area names and order in the mission instructions. `0160:16` refers to avoiding contamination by destroying only the cockpit. `0161:260` refers to the Knights' stated aim of negotiating on equal terms.

**Editorial review.** Distinguished the defenders' concern for their rebuilt city from their argument over risking damage to end the battle. Preserved Gustavo's worry about burdening the team and the reminder of Fritz.

**Proofreading.** Checked all 80 cues and the five area labels. Across these batches, the 373 new mission rows pass the calibrated 720p estimate. The other 26 caption rows need separate layout checks.

## Thirty-eighth batch, the Augusta strike countdown

Examined 80 of 80 cues from `caption0161.cap/$cpt_0161_0005` through `caption0161.cap/$cpt_0161_0035`. The build reads `zeon-augusta-strike.en.json`.

**Accuracy.** `0161:640` keeps the intended impact at 1800 and the Moon team's fixed launch commitment. `0161:644/668` retain the evacuation sequence and the cutoff for rescue. `0161:244/248` keep the imagery of forcing the Federation to look upward and the claim about who holds power. `0161:564/580/584` read the absent person as Tatiana.

**Editorial review.** Kept the clipped calls as the last defense site appears and the failed impact is realized. Preserved the two separately timed offers to go at `0161:356/360`. The exact speakers of those two offers still need playback confirmation.

**Proofreading.** Checked all 80 cues. The closing line at `$brief_zm0717` uses the same English in all 13 tables where its source is identical. [Zeon mission sequence](https://wikiwiki.jp/ps3-gundam/ジオン軍シナリオモード)

## Thirty-ninth batch, the advance on Augusta

Examined 80 of 80 cues from `caption0161.cap/$cpt_0161_0034` through `caption0162.cap/$cpt_0162_0059`. The build reads `zeon-augusta-advance.en.json`.

**Accuracy.** `0161:36` raises the earlier uprising as a possible diversion for the base attack. `0161:220` in the preceding batch and `0161:232/460/468` in this one preserve the conflict over asking comrades to risk their lives. `0161:88` reads as reassurance to another pilot, pending speaker confirmation.

**Editorial review.** Kept the Federation emergency orders blunt and separated the defense crews' confusion from the Knights' insistence on finishing the operation. Preserved the unfinished thought at `0161:104`.

**Proofreading.** Matched all 80 source rows and kept the reference to Block B7 in the preceding batch distinct from Blocks Two and Four.

## Fortieth batch, the retreat to Aden

Examined 80 of 80 cues from `caption0162.cap/$cpt_0162_0054` through `caption0163.cap/$cpt_0163_0069`. The build reads `zeon-retreat-to-aden.en.json`.

**Accuracy.** `0162:28/32` give the retreating team a route to Aden and an HLV. `0162:40/4` turn the Knights back to face the pursuers so they cannot follow them to the base. `0162:56/80` preserve the warning and separate failure outcome for the enemy main force.

**Editorial review.** Kept the relief on learning that the force ahead is friendly and the incomplete fears at `0162:104/112` and `0162:76`. The line at `0162:156` leaves the pilot's shaking hands unexplained, as in the source.

**Proofreading.** Matched all 80 cues, the HLV abbreviation and the distinction between Aden and Augusta.

## Forty-first batch, the HLV defense

Examined 80 of 80 cues from `caption0163.cap/$cpt_0163_0068` through `caption0163.cap/$cpt_0163_0004`. The build reads `zeon-aden-defense.en.json`.

**Accuracy.** `0163:44/48` preserve the two sides' reactions in the shared scene. `0163:144/148/156` keep the badly damaged HLV warning, HLV destruction report and third HLV failure distinct. `0163:300` asks about suits being used as shields.

**Editorial review.** Matched shared action dialogue to the Federation's `0113` table and kept the guilt, urgency and intimidation attached to their original calls. The exact speaker on the base-destruction conjecture at `0163:360` still needs playback confirmation.

**Proofreading.** Verified all 80 identities, the launch countdown and the separate three- and five-minute calls.

## Forty-second batch, from Aden to the lunar plain

Examined 80 of 80 cues from `caption0163.cap/$cpt_0163_0003` through `caption0165.cap/$cpt_0165_0067`. The build reads `zeon-lunar-approach.en.json`.

**Accuracy.** `0163:388` leaves Hilde and Rolf on alert until launch. `0164:4/152` distinguish the objective of clearing an approach from the report that the Musai's route is secure. `0164:80` keeps the Zeon codename Trojan Horse. The dialogue leaves the ship identification to context. [English nickname reference](https://gundamunofficial.com/archive/zetagundamnovels.html)

**Editorial review.** Retained the hyena and carrion exchange, tension over returning to low gravity, and the older pilots' promise to cover the retreat. Kept the loss of support at Aden as the motivation for reaching the mass driver.

**Proofreading.** Checked all 80 entries. Across the five batches, the 381 new mission rows pass the 720p estimate. Another 31 authored rows need their own layout checks, including the 12 additional copies of the shared briefing line.

## Forty-third batch, movement and combat tutorials

Examined 80 of 80 cues from `caption0350.cap/$cpt_0350_0030` through `caption0352.cap/$cpt_0352_0001`. The reviewed English is in `tutorial-movement-and-combat.en.json` for the next build.

**Accuracy.** `0350:64/60` distinguish forward sustained boost from the short evasive boost in other directions. `0351:24/40/96` cover starting, timing and interrupting resupply. `0355:116/112` distinguish the outcomes of blocking level 1 and level 2 charged melee attacks.

**Editorial review.** Used the default controller button names Cross, Circle, Triangle and Square. Kept the nearby HUD references and the difference between a target just at maximum range and a target out of range.

**Proofreading.** Matched 109 XMB rows to 80 cue labels. Twenty-nine cue labels in `caption0351.cap` have distinct readings in `0351` and `0355` for different exercises. Checked line breaks and the 720p estimates. The English tutorial instructions still need an in-game check.

## Forty-fourth batch, the Musai diversion

Examined 80 of 80 cues from `caption0165.cap/$cpt_0165_0066` through `caption0166.cap/$cpt_0166_0057`. The build reads `zeon-musai-and-mass-driver.en.json`.

**Accuracy.** `0165:200` distinguishes the defending suits from the force that could pursue the Knights. `0165:100/168/232` keep the sinking of the diversion ship, the identification of the Federation unit and Estelle's report distinct. `0165:92/112` distinguish the deadline estimate from the moment reinforcements arrive.

**Editorial review.** Kept Estelle's stutter and interrupted contact separate from the short orders to abandon the interception. `0165:280` preserves the speaker's jab at the pursuers' persistence. The exact speaker still needs playback confirmation.

**Proofreading.** Matched all 80 source rows and checked Side 3, Estelle Firine, Musai and mass driver against the glossary. [Zeon mission reference](https://wikiwiki.jp/ps3-gundam/ジオン軍シナリオモード)

## Forty-fifth batch, the mass driver's fortifications

Examined 80 of 80 cues from `caption0166.cap/$cpt_0166_0058` through `caption0167.cap/$cpt_0167_0001`. The build reads `zeon-mass-driver-fortifications.en.json`.

**Accuracy.** `0166:280/284` state that the Knights must take the facility alone after the Musai's loss. `0166:200` retains the instruction to keep the mass driver behind the defenders when firing. `0167:540/544` preserve twelve minutes of preparation and twenty minutes to the scheduled firing.

**Editorial review.** Kept the defenders' panic and the Knights' exhaustion distinct. Preserved the address to Fritz, Eichmann and Christo before the attack on the emplacements.

**Proofreading.** Checked all 80 entries and the separate objectives to defeat the suits, destroy the guns and prepare the projectile.

## Forty-sixth batch, the duel and epilogue

Examined 80 of 80 cues from `caption0167.cap/$cpt_0167_0002` through `caption0167.cap/$cpt_0167_0034`. The build reads `zeon-mass-driver-defense.en.json`.

**Accuracy.** `0167:184` concerns reaching launch position. `0167:124/156/160` retain separate firing and preparation times. `0167:64/68` have Ailos address Erik by name before asking him to survive. The speaker of the epilogue remains to be confirmed in playback.

**Editorial review.** Matched the duel with the Federation's `0117` table, including the two different views of loss. Preserved the fake shooting star and the epilogue's contrast between the sky and the living.

**Proofreading.** Matched all 80 rows, the precise identities of the duelists and the four separately timed epilogue statements after its opening line.

## Forty-seventh batch, the Zeon finale and free missions

Examined 80 of 80 cues from `caption0167.cap/$cpt_0167_0025` through `caption0175.cap/$cpt_0175_0000`. The build reads `zeon-finale-and-free-missions.en.json`.

**Accuracy.** Kept the shared references to Cherie's wish and the cost of the war consistent with the reviewed Federation lines. `0167:276/312` preserve the rumor about the Red Comet's opponent and the speaker's response about the different pilot.

**Editorial review.** Preserved the unfinished thoughts in the combat calls and the change to procedural orders in the free missions. Reused approved wording in the sorties when the source was identical.

**Proofreading.** Matched 86 new XMB rows, verified 72 already translated references and collapsed 32 repeated occurrences to their existing source identities. Both story campaigns now have English for every linked CAP cue. [Red Comet character reference](https://en.gundam-official.com/character/ce43fcjrql8kmbu6ez691z79)

## Forty-eighth batch, ranged weapons and sniping

Examined 80 of 80 cues from `caption0352.cap/$cpt_0352_0002` through `caption0354.cap/$cpt_0354_0021`. The build reads `tutorial-weapons-and-sniping.en.json`.

**Accuracy.** Retained the separate effects of charge level, shot grouping and blast radius. `0353:112/88` distinguish radar coverage and lock-on range from a sniper weapon's reach. `0354:92` preserves the Heat Hawk's double damage at half charge and 3.5x damage at full charge.

**Editorial review.** Used the same wording for repeated resupply, field practice and control instructions. Kept each weapon's effects beside the button that triggers them.

**Proofreading.** Checked all 80 rows, exact button labels, timing and multipliers. [GM Sniper reference](https://en.gundam-official.com/news/pscrbpngr7xnr27g7cjh2qx1) · [Heat Hawk reference](https://en.gundam-official.com/news/i/news/goods/02_1263)

## Forty-ninth batch, defense and customization

Examined 80 of 80 cues from `caption0354.cap/$cpt_0354_0022` through `caption0357.cap/$cpt_0357_0003`. The build reads `tutorial-defense-and-customization.en.json`.

**Accuracy.** `0354:4/8` preserve the second- and third-hit bonuses. `0355:88` explains that boosting as the damage lands can prevent a stagger or knockdown. `0356:72/92` connect the twin rifle setup to giving up the shield.

**Editorial review.** Kept the benefits and limitations of each setup together, including the follow-up Spike Shield strike at `0356:12`. Terms in the tutorial follow the Japanese item labels. Thirty matching inventory keys use alternate part labels in KR and US, including Reactive Armor for the JP Shooting Booster key and Shock Absorber for the JP Melee Booster key. Those item labels need a separate locale review.

**Proofreading.** Matched 51 new rows and confirmed 58 already reviewed readings in the shared shooting and shield training sequences.

## Fiftieth batch, squad commands

Examined all 36 cues from `caption0357.cap/$cpt_0357_0004` to the end of the tutorial CAP tables at `$cpt_0357_0038`. The build reads `tutorial-squad-commands.en.json`.

**Accuracy.** `0357:116` specifies holding L1 to switch palettes. `0357:56/48` retain which side of the leader the wingmates occupy in each formation. `0357:20` distinguishes holding position from clearing the hold with Allied Fire.

**Editorial review.** Used consistent D-pad directions and command names. Kept independent wingmate orders distinct from those that apply to allied units or both groups.

**Proofreading.** Checked all 36 cues and matched eight names to their English menu labels in `tutorial-command-menu.en.json`. All 276 linked tutorial cues now have reviewed English.

## Fifty-first batch, Zeon free sorties and Federation defense

Examined all 80 cues from `caption0175.cap/$cpt_0175_0001` through `caption0252.cap/$cpt_0252_0004`. The build reads `zeon-free-and-federation-operations.en.json`.

**Accuracy.** Finished the remaining linked Zeon free-mission text through `0184`. At `0250:20`, troops close in from four directions. The supply depot breach at `0251:24` ends the operation. At `0252:16`, the convoy reaching its goal leaves an active combat objective.

**Editorial review.** Used the same warning wording where the same source and situation recur. Kept the city's damage report and the depot's breach distinct.

**Proofreading.** Matched 54 new XMB rows and 200 references with existing English.

## Fifty-second batch, convoy escort, Odessa and HLV defense

Examined all 80 cues from `caption0252.cap/$cpt_0252_0005` through `caption0257.cap/$cpt_0257_0005`. The build reads `federation-base-defense-and-pursuit.en.json`.

**Accuracy.** The `0253` briefing covers the Odessa research facility and resource tanks. The same labels in `0293` and `0343` refer to the weapons development and supply sectors. The `0256` briefing describes a timed canyon pursuit, and the shared labels in `0294` and `0344` describe a sweep.

**Editorial review.** Preserved the three outcome levels in HLV defense and the jump from the fleeing raiders to the elite reinforcements in `0254`.

**Proofreading.** Matched 138 new XMB rows. Twelve rows marked as unused slots retain the source pending confirmation of their runtime reachability.

## Fifty-third batch, radar stations and the Big Zam

Examined all 80 cues from `caption0257.cap/$cpt_0257_0004` through `caption0262.cap/$brief_rf0068`. The build reads `federation-radar-and-jungle-operations.en.json`.

**Accuracy.** Checked the summit and island radar outcomes separately. The main force and decoy convoy have distinct roles in `0258`. The Big Zam warning in `0262:20/8` retains the distinction between beam, solid-round and melee weapons.

**Editorial review.** Kept the patrol's first contact uncertain through the sea-search briefing. The surprise at the Big Zam reveal leads into the officer's Battle of Solomon account.

**Proofreading.** Matched 80 new XMB rows, preserving hard breaks and the Big Zam glossary spelling.

## Fifty-fourth batch, lunar sorties, Augusta and allied units

Examined all 80 cues from `caption0263.cap/$cpt_0263_0004` through `caption0272.cap/$cpt_0272_0003`. The build reads `federation-lunar-and-coop-operations.en.json`.

**Accuracy.** At `0264:4`, the gun emplacements around the mass driver are the first targets. At `0265:52/48`, enemy units shell the base from outside while the defenders stay inside to protect the radar. The allied-unit dispatches preserve both strength thresholds and the order to consolidate scattered units.

**Editorial review.** Used the same concise operator voice across the corresponding `0269–0272` and `0319–0322` readings. Augusta retains the more urgent voice in its radio calls.

**Proofreading.** Matched 140 new XMB rows including cross-mission uses of the same captions. Checked all countdowns and percentage thresholds.

## Fifty-fifth batch, city defense and Samson Trailers

Examined all 80 cues from `caption0272.cap/$cpt_0272_0012` through `caption0292.cap/$cpt_0292_0017`. The build reads `free-mission-defense-and-trailers.en.json`.

**Accuracy.** The city operation asks the player to survive until the main force arrives and has a separate reaction if the defenders destroy the enemy force first. The bay briefing puts the protected supplies in the industrial district. The Samson Trailer objective asks the player to destroy all four as close together as possible while engaging as few escorts as possible.

**Editorial review.** Preserved connected sentences across the city and convoy briefing cues. Read `0292:52` and `0342:52` as the commander's reaction to the player destroying too many escorts, following the warnings and the simultaneous enemy retreat.

**Proofreading.** Matched 140 new XMB rows and 60 previously translated references. Resume at `caption0292.cap/$cpt_0292_0000` in `work/source/review-0292-cooperative-free-missions.json`.

## Fifty-sixth batch, the Samson Trailer cargo and Zeon diversion

Examined all 80 cues from `caption0292.cap/$cpt_0292_0000` through `caption0301.cap/$brief_zf0017`. The build reads `free-mission-trailers-and-zeon-operations.en.json`.

**Accuracy.** The four trucks carry separate portions of the same stolen mobile suit parts. At `0294:104`, the 30-second warning concerns the main enemy force's withdrawal. The `0300` city diversion is intended to force the Federation to commit troops to the area.

**Editorial review.** Kept the stolen-parts briefing connected across its timed fragments. Preserved the officer's change in tone when addressing the player after the diversion.

**Proofreading.** Matched 76 new XMB rows and 93 reviewed references. The same 12 unused slots identified in the fifty-second batch reappear through shared CAP labels.

## Fifty-seventh batch, the classified disks and Aden

Examined all 80 cues from `caption0301.cap/$cpt_0301_0005` through `caption0306.cap/$cpt_0306_0010`. The build reads `zeon-port-data-and-aden-operations.en.json`.

**Accuracy.** The second convoy carries four classified data disks in separate vehicles. Its brief asks for attacks as close together as possible and warns the player to limit fire on the escorts. At Aden, the three HLVs are distinct targets, and a mobile suit escapes from one of the destroyed vehicles.

**Editorial review.** Kept the partial success and full success outcomes separate. The Odessa withdrawal and canyon pursuit use concise status calls to convey different objectives.

**Proofreading.** Matched all 80 new XMB rows, including the 30%, 50% and 80% thresholds.

## Fifty-eighth batch, radar, underwater salvage and island facilities

Examined all 80 cues from `caption0307.cap/$brief_zf0040` through `caption0311.cap/$cpt_0311_0014`. The build reads `zeon-radar-salvage-and-island-operations.en.json`.

**Accuracy.** The radar briefing calls for a ground assault through the foothills. The underwater contacts are first identified as Z'Goks, then as Federation captures from their IFF. The player must hold captured island sites while securing the others.

**Editorial review.** Kept the salvage operator's initial uncertainty and correction across the two timed cues. The retreat calls distinguish recovering enough containers from withdrawing without any.

**Proofreading.** Matched 80 JP rows and two explicit regional copies. The mountain artillery warning has a source typo in KR and US and the same clear meaning in all three tables.

## Fifty-ninth batch, the lunar operation and Augusta

Examined all 80 cues from `caption0311.cap/$cpt_0311_0013` through `caption0319.cap/$cpt_0269_0003`. The build reads `zeon-lunar-and-augusta-operations.en.json`.

**Accuracy.** The lunar attack pins the Federation Space Force and provides neither support nor resupply. The mass-driver approach warns of pursuit from the mountain force. Augusta's advance unit takes out the radar domes and anti-aircraft guns.

**Editorial review.** Matched the countdown across the separate operations and kept the air-defense objective distinct from destroying the base.

**Proofreading.** Matched 73 new XMB rows and 14 already reviewed references. The remaining shared Free Mission cues reuse reviewed readings or the 12 unused slots.

## Sixtieth batch, shared Federation leadership cue

Examined all 80 cues from `caption0000.cap/$cpt_ur0104_f` through `$cpt_zr0173`. Compared `ur0104_f` to `ur0104` and the adjacent address to Hugues, which establishes that the speaker is addressing the field commander. The shorter variant omits the name. Matched one new row in `shared-radio-squad-leadership.en.json` and 79 previously reviewed rows.

## Sixty-first batch, formation orders and Rolf

Examined all 80 cues from `caption0000.cap/$cpt_zr0134` through `$cpt_zr0309`. The build reads `shared-radio-orders-and-rolf.en.json`.

**Accuracy.** The formation and volley calls instruct the squad directly. The separate command calls to Estelle include all units, and artillery and bombing support have distinct orders. The resupply and damage calls distinguish the speaker's status from the captain's.

**Editorial review.** Preserved Rolf's dry comments on ammo and the risk of being chewed out by Christo. Used the existing English glossary for Estelle and the formation names.

**Proofreading.** Matched all 80 XMB rows and checked explicit line breaks and squad names.

## Sixty-second batch, Invisible Knights at the mass driver

Examined all 80 cues from `caption0000.cap/$cpt_zr0410` through `$cpt_zr0278`. The build reads `shared-radio-invisible-knights-at-the-mass-driver.en.json`.

**Accuracy.** The sequence at `zr0418` recalls the academy, the squad and Tatiana before the renewed commitment to Varuna's Tears. Hilde addresses herself in `zr0403` and the captain in `zr0406`. The opposing troops call their adversaries the ghosts of Zeon at `zr0371`.

**Editorial review.** Preserved the "path through thorns" image and the hesitation in the resupply and cover calls. Kept changes in speaker and perspective across the short standalone barks.

**Proofreading.** Matched 80 rows and verified the existing glossary spellings for Hilde, the Invisible Knights, Side 3 and the hyenas.

## Sixty-third batch, Hilde and Fritz

Examined all 80 cues from `caption0000.cap/$cpt_zr0279` through `$cpt_zr0229`. The build reads `shared-radio-hilde-and-fritz.en.json`.

**Accuracy.** Kept emergency ejection distinct from the pilot falling back. In the memorial sequence, the request to put up a grave for Fritz follows the objective of realizing Varuna's Tears.

**Editorial review.** Preserved Hilde's concern about holding the captain back and the quiet humor in the promise to visit Fritz. The damaged-pilot barks keep their interrupted reactions.

**Proofreading.** Matched all 80 rows and checked the glossary spellings for Erik Blanke, Hilde Nietzsche and Fritz Bauer.

## Sixty-fourth batch, Gustavo and Federation control

Examined all 80 cues from `caption0000.cap/$cpt_zr0228` through `$cpt_ur0176`. The build reads `shared-radio-reinforcements-and-federation-control.en.json`.

**Accuracy.** Fritz jokes about standby duty as Federation forces approach. Gustavo's reply after resupply uses his full rank and name. Federation control calls Two and Three and gives the remaining unit counts and time separately.

**Editorial review.** Preserved Fritz's bravado against the matter-of-fact Federation instructions. The game's briefing and combat call signs use the same English forms.

**Proofreading.** Matched all 80 rows. The shared-radio width pass also flagged seven older barks at nodes `1244`, `1296`, `2320`, `2332`, `2340`, `2360` and `2876`. Revised their wording against the source and rechecked the final width. Resume at `caption0000.cap/$cpt_ur0177` in `work/source/review-0000-shared-dialogue-0480.json`.

## Sixty-fifth batch, Federation orders and Hugh Carter

Examined all 80 cues from `caption0000.cap/$cpt_ur0177` through `$cpt_ur0137` in `shared-radio-federation-orders-and-carter.en.json`.

**Accuracy.** The attack, hold and defense orders addressed to the major apply to all units. The other order variants address the squad in the field. Carter's return follows resupply.

**Editorial review.** Retained Carter's brusque tone and kept formation, volley and support terminology consistent with the Zeon calls.

**Proofreading.** Matched all 80 rows and rechecked the combat order language and call signs.

## Sixty-sixth batch, Federation damage calls and Cherie

Examined all 80 cues from `caption0000.cap/$cpt_ur0130` through `$cpt_ur0414` in `shared-radio-federation-wingmates.en.json`.

**Accuracy.** Checked the opponent lock-on and ammunition warnings separately. Cherie's question in `ur0408` is about why Hugues stayed on the battlefield after the war. Hugues answers her more personal question with an order to focus.

**Editorial review.** Preserved the shift from Carter's usual joking to reassurance about Hugues's former squad. Read the spoken sequences in CAP group order.

**Proofreading.** Matched all 80 rows with hard breaks, deliberate trailing lines and established spellings intact.

## Sixty-seventh batch, Cherie, Rob and Jaime

Examined all 80 cues from `caption0000.cap/$cpt_ur0415` through `$cpt_ur0448` in `shared-radio-cherie-rob-and-jaime.en.json`.

**Accuracy.** Matched the last lines of Cherie's reflection to the preceding cues. Kept Rob's jokes about younger superiors and his familiarity with Hugues distinct from Jaime's complaints about hazard pay.

**Editorial review.** Preserved the rougher register of the pilots alongside the direct orders from their superiors. The term `hyenas` follows the story glossary.

**Proofreading.** Matched all 80 rows and retained the timed sentence breaks.

## Sixty-eighth batch, Phantom Sweep replies and resupply

Examined all 80 cues from `caption0000.cap/$cpt_ur0441` through `$cpt_ur0274` in `shared-radio-phantom-sweep-responses.en.json`.

**Accuracy.** Jaime intends to pay off the debt and stay with Phantom Sweep because of Hugues. Cherie's low-ammo alternatives and the wingmates' return, damage and withdrawal messages have separate actions.

**Editorial review.** Read Cherie's hesitation in `ur0199` as a question to herself. Kept the damaged-suit lines distinct from replies to squad orders.

**Proofreading.** Matched 80 rows using 74 distinct Japanese readings, including the recurring acknowledgments.

## Sixty-ninth batch, combat and supply calls

Examined all 80 cues from `caption0000.cap/$cpt_ur0273` through `$cpt_ur0324` in `shared-radio-federation-combat-and-resupply.en.json`.

**Accuracy.** Retained the difference between a damaged pilot withdrawing and a pilot ejecting. Resupply warnings specify the risks of taking fire during the procedure or letting ammunition run out.

**Editorial review.** Kept Rob's understated comments separate from the more direct engagement calls.

**Proofreading.** Matched all 80 rows. Rechecked the spoken complaints and short acknowledgments against adjacent barks.

## Seventieth batch, final shared Federation calls

Examined the 80-cue slice from `caption0000.cap/$cpt_ur0327` through `caption0020.cap/$cpt_0020_0101`. The six final shared radio lines use `shared-radio-final-federation-calls.en.json`. The remaining 74 references already had English. Checked the advice to resupply and the unfinished reaction to the captain's suit going down. Archive readback verified English on all 886 shared cue references.

## Between-mission review, events 0 through 79

Examined 80 of 80 events from `Inter_mission_evt_sr000` through the first two lines of `sr013` in `federation-intermission-desert-wind-to-belfast.en.json`.

**Accuracy.** The after-action report describes an intelligence leak after Desert Wind. Kept Bob Rock's supply and refit discussion distinct from the unvoiced settings instructions. The customization panels retain the generator limit, purchase, sale, skill and AP recovery rules.

**Editorial review.** Checked the portraits and voice cues when assigning dialogue to Mao, Godwin, Bob and Rob. Used the button labels as displayed and matched Underwater Combat Gear and Propellant Tank +2 in the reward panel.

**Proofreading.** Matched 80 distinct text rows and one equipment label. Preserved line breaks and kept the bracketed English panel titles out of the control-token syntax.

## Between-mission review, events 80 through 159

Examined 80 of 80 events from the last line of `sr013` through the first line of `sr030` in `federation-intermission-caribbean-to-augusta.en.json`.

**Accuracy.** Retained the separate South Asian and Southeast Asian theater references. The RX-81 sortie instructions constrain the machine and Cherie's participation and leave the third slot to the captain. The script reports the nuclear threat before the later finding at the Gaw wreck.

**Editorial review.** Used distinct registers for Kamal's formal introduction, Jaime's hazard-pay joke and Carter's request to defend New Yark.

**Proofreading.** Matched 80 JP rows and two explicit KR and US copies of the radar repair line. The regional source specifies air defenses.

## Between-mission review, events 160 through 239

Examined 80 of 80 events from `sr030` through the first line of `sz001` in `intermission-augusta-moon-and-zeon-opening.en.json`.

**Accuracy.** Distinguished the Augusta diversion and the lunar attack from the mass driver threat. The debrief presents Cherie's detention, the crew's reaction to her last sortie and the 7th Gundam's test data in separate events. Christo and Erik refer to the Doerrs as family in their opening conversation.

**Editorial review.** Checked speaker changes against the active portraits. Matched the two RX-81 modification names to the inventory and retained the distinct family relationship terms.

**Proofreading.** Matched 72 new rows, eight reused help panel events and six regional equipment entries. Four later events reuse earlier help text. All 212 Federation intermission events have reviewed English. Resume at row 240 in `work/source/review-intermission-0240.json`. Direct intermission layout measurements remain open.

## Between-mission review, events 240 through 319

Examined all 80 events from `Inter_mission_evt_sz001` through the first help panel in `sz013` in `zeon-intermission-odessa-to-jungle.en.json`.

**Accuracy.** Eichmann gives separate orders for the canyon rescue and the Efreet Nacht recovery. The infiltration briefing identifies the captured GM Desert Type as Erik's mobile suit and limits its loadout to Federation weapons. Christo relates Tatiana's piloting talent to her earlier time with the Zeon unit.

**Editorial review.** Preserved Christo's familiarity with Erik and concern about Tatiana. Matched Estelle's reports to her active portrait and kept the jungle base relief instructions in the order they are issued.

**Proofreading.** Checked 76 new text references and four reused help panels. Matched Colonel M'Quve and GM Desert Type to the glossary.

## Between-mission review, events 320 through 399

Examined all 80 events from the last help panel in `sz013` through the first line of `sz027` in `zeon-intermission-jungle-to-augusta.en.json`.

**Accuracy.** The jungle base is lost and the unit's losses are limited. Christo asks Erik to understand what Tatiana gave up when she shot Fritz. Eichmann distinguishes the diversion, communications recovery and the strike on Augusta. The projectile briefing retains the August 4 deadline at 1800 hours.

**Editorial review.** Preserved the pause before Christo's admission about Fritz and Estelle's surprise that the unit has come this far. Used the same name for the operation throughout all the timed panels.

**Proofreading.** Matched 80 new references. Checked the timing and the airborne and ground objectives against the prior mission dialogue.

## Between-mission review, events 400 through 464

Examined the final 65 of 65 events from `sz027` through `fz003` in `zeon-intermission-aden-moon-and-free-mission.en.json`.

**Accuracy.** Eichmann's message instructs Erik to continue via Aden if the ground operation fails. Delaz sends equipment and explains that he cannot commit troops. The last four lines of the Zeon story briefing precede the mass-driver interception. The two factions have different introductions for regular forces and mercenaries.

**Editorial review.** Kept Christo's personal goodbye distinct from the formal gift message that Rolf reads. Preserved Estelle's inexperience and Mao's reserve in their Free Mission introductions.

**Proofreading.** Matched all 65 references, including the four lines in event `e6af7c0b`. Checked the established names for Delaz Fleet, Gelgoog, Gato and Estelle Firine. All 465 between-mission events have reviewed English.
