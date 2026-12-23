# Handoff

Read `CLAUDE.md` first: it covers branches, where changes go, Docker, and the client folder.

# Where things stand (2026-12-23)
- **Step 2 (proofreading and names) is finished** except for the user's in-game checks and the client scan, both listed
  under step 2. NPC names, quest titles, the last item names and two quest data errors were settled on 2026-12-20; the
  outcomes are under "Open" in step 2.
- **The client kit moved into this repo (2026-12-21):** `tools/metaling/client_kit/` (its `README.md`). A clean clone
  plus a fresh client reproduces the installed client; details in "Client kit move" below. The relocated build is
  installed and the old `translation_kit/` is deleted (user, 2026-12-21).
- **Moved to a Mac (2026-12-23):** the workspace is a fresh clone on macOS with Docker Desktop (arm64); the old machine
  ran Linux with Podman. Mac fixes: 2ad8263 (kit shell tools), 69bb5f2 (Python venv), ca5d00e (no machine paths),
  06089e3 (`install.py` looked for the client in `/proc`). The server builds and loads cleanly here (24,169 NPCs, 4,824
  quests), and `install.py --check` finds the game identical to the repo build. **The old machine's gitignored work did
  not move:** the wave reports in `tools/metaling/questnav/work/reports/` and the kit's `out/installed_before/` backups
  named below exist only there. The game folder came with its `new.grf.bak*` files. An upstream rathena checkout on the
  Mac used the same container names and database volume; its containers were removed (user, 2026-12-23).
- **Milestone step 4, quest guidance: all waves are done (2026-12-22).** 2,120 quests have guide lines, every unlinked
  step was reviewed, and the client is installed. The user checked the Malaya links in game: they work; nothing later was
  tested in game. **The collected script bugs are fixed (2026-12-22)**, see "Script bug fixes" below. **The solo access
  wave is done (2026-12-23)**, see "Solo access wave" below; social and PvP activities stay multi-player (parked item).
  **Item requirements: all 10 waves are done (2026-12-23)**, see "Item requirements" below. The
  other points under "Still open from the assessment" wait. The user wanted sessions kept short to manage context (2026-12-21). Step 3 (easier dialog navigation) is not
  started; the user chose step 4 first. The approach proposed for step 3: survey how the scripts handle menus, `next`
  and `close`, agree on rules, then pilot one small file. The rule in `CLAUDE.md` comes first: an early close must
  never skip a variable or item change that a later step needs.
- **Pushed:** everything up to this handoff went to `origin/metaling` on 2026-12-23 at the user's request (before that,
  2026-12-20). Later commits stay local until the user asks again.
- **Nothing from 2026-12-20 was tested in game.** The map server loads cleanly (24,169 NPCs, no script errors).
- **Lessons from the name work:**
  - Renaming an NPC means its header, speaker tags and every quoted reference. `stringdiff.py` reports the header lines as
    "code changed"; that is expected.
  - `\b` misses a name right after a color code (`^0000cdThomas`). Search again without it afterwards.
  - Do a dry run with expected counts. "Youth" was both a wrong spelling of Yus and part of real villagers' names.
  - `changequest` fails without a visible sign if the player doesn't hold the first quest; the map log shows "doesn't have quest".
  - The server never shows `quest_db` titles. Players read the client's quest text.
  - Client: `tools/metaling/client_kit/build_all.sh`, then the checks in its README (`regress.lua OLD NEW`, `hangul.lua FILE`),
    then `install.py` (it keeps backups) only while the client is closed.

# Client kit move (done 2026-12-21)
The kit that builds the client (English `System/*.lub`, the `new.grf` changes) moved from `translation_kit/` in the
game folder to `tools/metaling/client_kit/`. Workflow, rules and file list: its `README.md`. Commits: abfe93c (the
files as they were), then the changes.
- **Reproducible:** `setup.sh` (compilers built from `patches/`, ROenglishRE fetched at commit `0684edd` with every file
  checked against `upstream_manifest.tsv`, `System_KR_backup/`, untouched `new.grf`, skill sources extracted from it),
  `build_all.sh` (generators, `System/` build, `new.grf` rebuilt from the download) and `install.py` (compares, backs
  up, installs; refuses while the client runs). The game folder comes from the gitignored `client.conf`
  (`NEW_GRF_ORIG` is `new.grf.bak` on this machine).
- **Not committed:** compilers, ROenglishRE's files (fetched), `grf_src/` (extracted), `forced/` (generated),
  `out/`, the client's message table (`msgstringtable_fill.tsv` holds only the 3 keys we filled).
  `extra/itemnames.lua` is committed (generated once on 2026-12-10; regenerating it needs a special build, see README).
- **Found on the way:** `new.grf`'s `clientinfo.xml` login address had been changed from 192.168.1.112 to 127.0.0.1
  (by hand, between 2026-12-08 and 12-14). Now the `SERVER_ADDRESS` setting.
- **Changed on purpose:** `luac` stored the old kit's absolute path in every `.lub`. `rebuild.sh` now compiles with
  relative names (`@tipbox.lua`), so builds are identical wherever the kit lives (checked: two locations, 20 of 20
  files byte-identical). `MsgString50.lua` is now generated into `out/`. `hangul.lua` without a file name now stops
  instead of waiting for input.
- **Proof (2026-12-21):** a clean clone of `metaling` plus a simulated fresh client (Korean `System/`, `new.grf.bak`):
  after `setup.sh`, `build_all.sh` and `install.py`, its `new.grf` matches the installed one entry by entry, every
  `System/` file the kit doesn't build is byte-identical, `LuaFiles514/MsgString.lub` is byte-identical, and the other 14
  `.lub` files differ only in the source name (same header and bytecode). In between, every generated input
  (`forced/*`, the merged `out/*.lua`, `out/grf/skill*.lub`) was byte-identical to the old kit's, except CR line
  endings in three `funcs/` files (the repo stores LF; the bytecode is the same).
- **Installed 2026-12-21** (user's go-ahead): the 14 files, so the game matches the repo build exactly
  (`install.py --check`: nothing to install). Previous copies: `tools/metaling/client_kit/out/installed_before/2026-12-21_193306/`.
- **The old `translation_kit/` was deleted** (user, 2026-12-21), with its `out/` backups. Every `translation_kit/out/...`
  backup named elsewhere in this file is gone; `new.grf.bak*` in the game folder remain. `SystemEN/CLAUDE.md` and
  `SystemEN/HANDOFF.md` there are history and point here.

# Parked decisions (need the user)

Rule, by the user (2026-12-19): every parked decision is kept in this file. Add it here when it is parked; when it
is settled, remove it here and record the outcome with the details below.

- **Rewards of social and PvP activities a solo player can't reach** (deferred by the user, 2026-12-23: think about how
  to address them later). These stay multi-player on purpose: Okolnir (WoE guild quest, 16-20 members; Valkyrie's Gift),
  the Izlude arena's party mode (parties of 5; arena points), Poring War (10 players; Poring Coins, figures), the
  battlegrounds Tierra, Flavius and KvM (badges for their gear), Party Relay (tickets passed between six job classes,
  10-14 players around Lospii; Gift Boxes, Old Blue and Violet Boxes, a chance at Sabbath, Slaughter or Quadrille, exp),
  Guild Relay (castle-owning guild, 12 second-class jobs, parties of exactly 6, 8 or 10; Soul items, Yggdrasil items)
  and Hugel Bingo (5 players; Prize Medals). Marriage stays two-player, with no reward question.

The "Parked in wave N" lists in step 2 have the line numbers and the smaller items.

# Step 4: quest guidance

## Assessment (2026-12-21)
Tool: `tools/metaling/questnav/assess.py` (run from the repo root after the proofread `mkref.py`). Output goes to
`tools/metaling/questnav/work/` (gitignored): `quests.tsv` (one row per quest ID with its client link state, the NPC
that ends the step and link problems), `files.tsv` (per script) and `no_quest_log.tsv`.
- **Three places can guide a player:** the client quest window (`OngoingQuestInfoList_True`: `<NAVI>` links in the
  description, or the `NpcNavi`/`NpcPosX`/`NpcPosY` fields), `<NAVI>` links in NPC dialog, and `navigateto`, which
  opens the route when the script runs it. The client text also supports `<ITEM>name<INFO>id</INFO></ITEM>` tooltip
  links (73 quests use them); that is relevant to item requirements.
- **Quest log quests:** the loaded scripts use 3,409 quest IDs. Every one in `quest_db` has client quest text. Of the
  2,972 real steps (cooldown markers set aside), 896 have a client link and 2,076 have none. For 1,666 of the unlinked
  steps exactly one placed NPC ends the step (`changequest`/`completequest`/`erasequest`), so a link target can be
  derived from the script. 123 have several NPCs, 42 only floating NPCs or functions and 245 are never ended by a
  literal ID. Biggest gaps: `quests_16_1` (131), `quests_eclage` (128), `quests_malaya` (106, none linked),
  `quests_16_2` (88), illusion dungeons (85), Lasagna (80, none linked), `quests_dicastes`, `academy`, Eden, Hugel.
- **Server-side guidance is rare:** only 13 loaded files call `navigateto` and 15 have `<NAVI>` dialog links, mostly
  episode 16-18, Lasagna and the academy.
- **Older quests without a quest log:** 115 quest and job files (59,894 `mes` lines) never call `setquest`. The Sign,
  Kiel Hyre, the four seals, party/guild relay, headgear quests 2004-2006, the level 4 weapons, Comodo, Bard, Eye of
  Hellion, the skill quests and the first-class tutorials among them. They have no quest window entry at all.
- **Existing client links:** 42 point more than 5 cells from any NPC (mostly field spots, some suspect: `quests_13_1`
  10065-10072 Keshibien 14 cells off, Moscovia 18060-18063, Monster Society 8664), and 58 to maps with no NPC
  (hunting grounds, so probably fine).
- **Quest IDs used but missing from `quest_db`:** 3465 (`illusion_investigation.txt` sets it: the log entry fails like
  14564 did), 14577 and 14578 (Lasagna meal box delivery, set and checked), 5265 and 5270 (`quests_15_1` 6215/6217,
  `isbegin_quest` checks only).
- **Item and kill requirements:** 379 of the 2,972 steps have `Targets` in `quest_db`, and 2,593 have none. They are not
  yet split into kill steps, item steps and plain errands.

- **"Finding" quests** (asked by the user 2026-12-21; `tools/metaling/questnav/hidden_objects.py`): quest, job and
  instance scripts have about 450 invisible objects the player must find and click (sprite 111/139/844), and about 660
  invisible walk-in triggers. Inside buildings they usually sit on furniture drawn on the map (drawers, shelves). On
  fields and dungeon floors they are a real search: Thanatos Tower's five keys (`thana_quest.txt`: Rune Devices on
  `tha_t03` 67,70 and `tha_t04` 195,195, statues on `tha_t05` and `tha_t06`, the sword on `tha_t06`), Kiel Hyre, Gonryun,
  the Trace of Battle on `moc_fild12`, Malaya's Black Bamboo. The official design gives an area clue in the text ("search
  the 3rd floor") and, for 18 objects only, a sparkle when the player comes within a few cells (`OnTouch` with
  `specialeffect EF_LEVEL99_4` while the quest is active). The Thanatos keys also need a level 4 weapon or a Taekwon,
  which nothing tells the player beforehand. If one NPC ends the step, `assess.py` picks it, even when it is a hidden object,
  so generated links would give away the exact spot.

## Decisions (user, 2026-12-21)
- Guidance goes into the **client quest window** first: links to where each step is done, generated from reviewed guide
  files. `navigateto` for older quests without a quest log comes later.
- **Hidden objects are linked like NPCs** (maps are large, cluttered and full of monsters). Each link also carries an
  area in words, in case the user reverts that (`gen_client.py --no-hidden-links`).
- Invisible click objects get the **sparkle** when approached during their step, and **hidden requirements** are
  written into the quest text.
- Rules and the per-region workflow: `tools/metaling/questnav/README.md`.

## Pilot: Port Malaya (2026-12-21)
- `tools/metaling/questnav/guides/malaya.tsv`: 117 quest IDs from `quests_malaya.txt`, 100 of them now carry guide lines
  in the quest window (verbs such as "Talk to:", "Report to:", "Search:", plus "Requires:" and "Note:" lines in dark
  green, `^1d6b3a`). The other 17 are cooldown markers, "delivered" markers, or already had links.
- Server: the Hospital Door and the Bushes (Nurse quest) and Totoy's Drawer (Secret in the Woods) sparkle during their
  steps. The map server loads cleanly.
- Client: `translation_kit/forced/OngoingQuestInfoList_True.lua` and `OngoingQuestInfoList.lua` (generated), rebuilt and
  installed. Only those two `.lub` files changed; no original string was lost. Backup:
  `translation_kit/out/before_questnav_malaya/`.
- **In game (user, 2026-12-21): the links work.** Not reported yet: readability and the sparkle.
- **In-game check for the user:**
  - Open the quest window on a Malaya quest. The green lines appear under the description, and clicking a link starts
    navigation, also to another map (e.g. the Lost Child in Baryo Mahiwaga) and to an invisible target (the Bushes,
    a Black Bamboo). The navigation window may show Korean names: that data is still untranslated.
  - Is the text readable and not too long? Imelda's materials quest (7366) has the longest lines.
  - The sparkle: `@set malaya_bang 13`, then walk near the Bushes at `malaya 53 68`; `@set malaya_buwaya 3`, then
    `@warp ma_in01 44 102` for the drawer. Reset the variables afterwards.
- Not done in the pilot: walk-in triggers get no sparkle (the link leads onto them). The pilot only covers quests that
  have a quest log entry.

## Region 2: Lasagna (2026-12-21)
- `guides/lasagna.tsv`: 80 quests from `lasagna_npcs.txt` (Doram start, Vigilante Corp, the Con-Chliina, Dragon Nest,
  Kahlugna milk, recorder interviews, the field errands). No script changes: its one invisible search object (Thorny
  Vine's Thorn) already glows. Client rebuilt and installed with Malaya's 100 (180 quests in all); backup
  `translation_kit/out/before_questnav_lasagna/`. Not checked in game.
- Places a draft can't know, found by reading the scripts: the Vigilante prison is only reached through Chief Peperoncino
  in town ("Way in" lines); the Adventurer's Club diner door is a hidden spot at `lasagna 56,186` that only opens during
  the recorder quest; steps that start in Dragon Nest need "Board the ship with: Eggling"; the cooking quests
  14154-14157 end at the Sous Chef (Doram) or at Dacquoise in the academy (humans).

## Wave 1: Dewata, Louyang, Brasilis (2026-12-21, 3 Sonnet agents)
- Guides: `guides/dewata.tsv` (31 quests), `louyang.tsv` (28), `brasilis.tsv` (30); 83 quests got lines, 263 in all.
  Agent reports: `tools/metaling/questnav/work/reports/wave1_*.md` (gitignored). Each agent took 3-5 minutes.
- **Checked by the orchestrator:** every line read; requirements, counts and conditions checked against the scripts.
  One error found and fixed: Lero's weight check `MaxWeight - Weight < 15000` is 1,500 weight, not 15,000 (weights are
  in tenths; now in `instructions.md`). Everything else held.
- **Sparkle added** (`SELF`, only during the step): Dewata's 40 palm trees (template `DewataPalm` plus `,3,3` on each
  copy), Louyang's 5 Supply Stacks, the crack in the castle wall and Bai Long's drink bottle, Brasilis's Monkey, Water
  lily, the five Art Museum bathroom objects, the Open Manhole and the Pipe. Malaya's three now use `SELF` too. The map
  server loads cleanly (24,169 NPCs). Not checked in game.
- Client rebuilt and installed (only the two quest files changed, nothing lost). Backup `translation_kit/out/before_questnav_wave1/`.
- **Script bugs reported by the agents, checked, not fixed (need the user):**
  - `quests_louyang.txt` 4352: on the poisoning branch, quest 11077 is set and never ended, so it stays in the log.
    2133 `checkquest(.@i < 2)` is a typo but harmless (it evaluates `checkquest(0)`, -1, which is true).
  - `quests_brasilis.txt` (from the agent's report, not yet checked line by line): the Curator sets `brazil_ghost = 2`
    even when the player is further along; the Open Manhole warps anyone with no quest check; Brasilis Girl gives the
    hat without checking for the Lotus Flower; the Recluse checks for 10 Bananas but never takes them (the Water lily
    does later).
- **Client quest text problems** (for the client scan): Dewata "Oil Palm Fruit" (item: Palm Oil Fruit) and "Comodo
  Dragon" (mob: Comodo); Brasilis 2201 never mentions going to Jasira after Marta, 2203 says "admire" where the player
  must click the Water lily and give bananas, 2206 doesn't mention the flower.

## Wave 2 (2026-12-22, 8 Sonnet agents)
- Guides (quests in the file / quests given lines): `ep16_1` 179/133, `eclage` 194/104, `ep16_2` 134/81, `illusion`
  158/89 (also `illusion_investigation.txt`), `dicastes` 100/62, `academy` 83/44, `eden` 74/70 (`eden_quests` and
  `eden_tutorial` only), `hugel` 58/58, `mora` 91/56. 697 quests got lines, 960 in all. Unlinked steps: 1,813 -> 1,146.
  Reports: `tools/metaling/questnav/work/reports/wave2_*.md` (gitignored). Agents took 4-13 minutes each.
- **Tool fixes found on the way:**
  - `npcscan.py` read only `db/map_cache.dat`. The renewal server loads `db/import`, `db/re`, then `db/map_cache.dat` and
    keeps the first copy, so Prontera, Alberta and `prt_in` were "not in the map cache". Fixed.
  - **The client navigation only knows 690 maps** (`data.grf` `navi_map_krpri.lub`): most instances (`1@mist`, `1@mir`...),
    `ecl_in04` (the Laphine residence, Hiel's workshop, the prison), `new_1-3` (academy garden), `que_bingo`, `que_hugel`
    are missing. The official quest text never links into an instance. `navi_maps.py` extracts the list into the committed
    `navi_maps.txt`; `gen_client.py` writes links to other maps as plain text and `--validate` lists them (48 now). Their
    `area` says how to get there. **Unverified in game**: whether such a link would have worked after all.
  - Links of one line that share an area now print it once, after the last of them.
- **Checked by the orchestrator:** every printed line read; requirements, counts, drop rates, item names and timers checked
  against the scripts and databases. Changed: Mora's daily note ("removed at the 04:00 reset" -> "finish it before 04:00,
  when it expires": `TimeLimit: 4h` is a time of day) and a Parus note (they only live in the Hazy Forest instance);
  Illusion's "Defeat: [Zeith]" -> "Break the ice around" (they are frozen); ep16_1 "Luxurious Dishes" -> "High-Class
  Dishes" (server name); academy 2296 got the way into the garden (Adept Adventurer).
- **Sparkle added** (`SELF`, only during the step): Dicastes' 30 crack spots; Mora's 6 bushes, 4 puddles (only the
  player's own), Black Shadow and the 10 remains in the Hazy Forest instance; ep16_1's 19 prison torches; ep16_2's two
  village benches; Eclage's four burglary clues (only the next one), the Residence entrance, Monthly Eclage, Hiel's rift
  device (states 19/36/38/43; the report said 18) and the Etran rift spot (through its walk-in trigger); Hugel's Burupu's
  notebook and the Suspicious Barrel. Illusion's candidates were skipped: they are cloaked visible NPCs that a walk-in
  trigger reveals, not invisible objects. The map server loads cleanly (24,169 NPCs). Not checked in game.
- Client rebuilt and installed (only the two quest files changed; no original string lost, the 5 lost strings are older
  guide lines rewritten by the shared-area change). Backup `tools/metaling/client_kit/out/installed_before/2026-12-22_163345/`.
- **Script bugs reported by the agents (need the user; not fixed):**
  - `quests_16_2.txt:14123` (checked): case 16025 (30 Pitman, Gun Powder) does `setquest 16026`, so 16025 can never be set
    and the player gets the Venomous/Noxious quest instead. `:14040`: 16022 is never offered. `:14348` `.@r == 3` is
    unreachable; `:14258` mixes up the loop variable (works by accident).
  - `quests_dicastes.txt:4319, 4408, 4480`: `checkquest(...) >= -1` is always true. After Cheshire's delivery the crack
    spots give nothing unless daily 7201 is on, so a player who gave Cheshire exactly 10 of each can't get Doha's spares.
  - Academy: 2299 has no Fire Egg spawned (still finishable); 5158 sends the player to Izlude's armor shop, which doesn't
    sell the Cotton Shirt (guide links Prontera's); 12306's vending machine doesn't exist; 12307, 13101, 14142, 9266 are
    never ended and stay in the log; 4268 names "Hono O", who doesn't exist; 7117-7127 (old training ground) can't start.
  - Quest 3465 is commented out in `quest_db`, so Terrian (`illusion_investigation.txt:1320`) gives nothing visible (known).
  - Eden: Instructor Ur (`eden_quests.txt:2852`) mentions a Cat Paw Agent in HQ who doesn't exist, so 7233 has no stated
    way to the Midgard Expedition Camp. Hugel: Burupu's notebook (`quests_hugel.txt:7504`) erases 12042 before the milking.
    Hugel 8047: Eukran only talks after a Bingo round, which seems to need 5 players (solo players may be stuck).
  - Mora: Hotcha (`:4515`) gives no exp for Base > 99 with Job >= 50; the Commodities Dealer (`:4903`) uses `< 99`.
- **Client text problems** (for the client scan): Dicastes 7201 points at `dic_fild02,71,357` (the crack spots are at
  x 171-269, y 29-119), "Shai" for Shay (7192, 7194), Bouy "north-west" (he is east); Eclage 9225-9239 and 9262 show a
  literal `# Note_0N` summary, 4256 "worn-out bookshelf" (Worn Out Pages), 12281 "Grape Extract Herb Tea" (Grape Juice
  Herbal Tea), 12286 "Dark Debris" (Fragment of Darkness), 14141 lists 5 of 6 items and other names, 13056 "Rossi"
  (Rosi), 11315 Glaces "near the entrance" (far north); Illusion 3460 links `tur_d03_i,125,86` (Orian is at 125,186), the
  Turtle texts 16101-16113 describe another quest, 11565 mentions items for a plain hunt, "Defeaet" in 3417; ep16_1
  "Lowenburg" for Roegenburg (7682, 14495); ep16_2 11459 says report to Lazy (Larcis ends it), 7737 sends the player to
  the Einbroch station, "Bolkova"/"Est" for Volkova/Erst; academy 12307's NAVI link `alberta_in,75 48` is malformed; Eden
  12040-12043 carry another quest's titles ("Benkaistein's Journal"), 9169 sends the player to South Prontera (the
  Catalog Magician is in Eden HQ), 7238 "Toren" (Thorn); Mora 12233 says three Rotten Bandages (the script takes 1).

## Waves 3 and 4 (2026-12-22, 16 Sonnet agents)
- Guides (quests in the file / quests given lines). Wave 3: `nameless` 49/49, `malangdo` 116/35, `rachel` 52/40, `veins`
  42/38, `rockridge` 79/45, `ep13` 159/58, `ep15` 125/63, `lighthalzen` 81/73. Wave 4: `misc` 108/51, `instances` 116/44,
  `ep14_18` 496/68, `eden_levels` 236/164, `old_towns` 144/125, `jobs_first_21` 114/95, `jobs_22` 120/105, `jobs_third`
  120/107. 2,120 quests in all. 215 steps still have no link: all but one (18003, a "done" marker) are in a guide, as
  `skip` or as text only. Reports: `tools/metaling/questnav/work/reports/wave{3,4}_*.md` (gitignored).
- **New: `link_fixes.tsv`** corrects 16 wrong links in the client's own quest text (Sikaiz, Bard Lalo, Kaci, Monster
  Society 8664, Dicastes 7201, Illusion 3460...).
- **New: `rewrites.tsv`** replaces title, summary and text of 63 client entries that describe another quest. kRO gave
  their IDs to newer quests: 18060-18079 and 18100-18121 (Moscovia; the client had Shadow Cross, Abyss Chaser and Lime
  Evenor texts), 16078-16080 (Rockridge coyotes), 16101-16117 (Turtle illusion), 12040-12043 (Burupu in Hugel). All quests
  the scripts use were compared by title and text; no other block looked wrong. If kRO's newer quests are ever added to
  this server, those IDs clash.
- **Generator fix:** entries with a cooldown flag were skipped silently (their first field is not `Description`). Symbols
  the client can't draw (Windows-1252 leftovers like the "angle" sign) are replaced in guided quests only.
- **Checked by the orchestrator:** every printed line and cited requirement; the hunting grounds of `eden_levels` and `misc`
  against the spawns, and item drops of the job, Eden and old town guides against `mob_db`, both by script.
- **Sparkle added** (`SELF`, only during the step): wave 3 in 13 files, wave 4 in 19 files (Turtle Island, Ayothaya slates,
  Moscovia, third job tests, magic book essences, Temple of the Demon God...). Skipped: Ayothaya's bloodstains, which
  already have a touch trigger. The map server loads cleanly (24,169 NPCs).
- Client checks: no string lost except the rewritten entries and fixed links. Backups:
  `tools/metaling/client_kit/out/installed_before/2026-12-22_212233/` and `..._212349/`.
- **To check in game:** a Moscovia quest (18060 or 18100: text, link, no cooldown mark), one job change, one Eden board hunt,
  a sparkle (Fire pot in Gallina's house), and whether links into the dance school and across Turtle Island's floors route.

### Script bugs collected in waves 3 and 4 (not fixed; "checked" = the orchestrator read the code)
Blocks a quest or loses something:
- `quests_15_2.txt:5459-5495` (checked): the bunker journeys (5341-5370) can't be started. The Mysterious Device only warps
  to `un_bk_q` when a journey quest is active, and those are only given inside `un_bk_q`.
- `quests_rockridge.txt:2601-2607` (checked): sand mounds rremef06-14 never appear (wrong NPC name); `:2509, :2536` the last
  mound gives nothing after 30 Coyotes, so 16078 can become impossible. `:759-763` (checked) a lost Purple Ore Crate can't
  be replaced. Minor: `:2545, :2736, :2879` duplicates never uncloaked, `:1848` unreachable.
- `quests_13_2.txt:4491` a lost jewel can't be dug up again (8246); `:6533-6536, 6614-6617` three of Bazett's four spots
  don't exist. `quests_13_1.txt:1819-1824` the test timer is never stopped and can reset a player who passed.
- `npc/jobs/2-2/sage.txt:544-567` (checked): Metheus takes the items and 30,000 zeny, then says "not ready" and leaves the
  log on 2043-2045; the last item of each list is never checked (array size minus 1).
- `npc/jobs/2-2/crusader.txt:764-766` (checked): after a failed quiz 3013-3015 never appear (log stays on 3012).
- `tu_merchant.txt:477`: Enlarge Weight Limit at exactly 10 ends the tutorial. `tu_sword.txt:986` 8214 is never completed;
  `:203, :171, :393, :435, :567, :573` leave 8217, 8218 or 8227 in the log.
- `2-2/monk.txt:2050, 2096` (checked): 30 of one mushroom and none of the other doesn't pass. `2-2/bard.txt:450` talking to
  Lalo again restarts the Lutie errand. `2-1/blacksmith.txt:357, 501` one miss is promised, only 100 points pass; `:208`
  Altiregen has a state without a close button.
- `SkyFortress.txt:71-170`: Doyeon completes 9418 without a kill check, and only the leader can report (checked).
- `thana_quest.txt:542`: the 3rd floor gate needs 5 players by the guide (official, but blocks solo players: decide).
Leaves the quest log wrong:
- `quests_lighthalzen.txt:1526` (191, 573) 12014 stays forever if the Permit is used before returning to Fishbone;
  `quests_nameless.txt:6031` 3115 stays for Rogues, `:3562-3570` a lost Debt Note; `quests_niflheim.txt:731` 11041 stays
  (wrong first ID); `quests_ayothaya.txt:976, 1139` and `:1467-1654` 12032 and 12036-12038 run ahead or behind;
  `quests_moscovia.txt:789-830` the second voyage's `changequest` fails; `quests_malangdo.txt:5966` sets 7250 twice;
  `gdevent_aru.txt:160, 293, 436` (and `gdevent_sch.txt`) 2144 is erased only for the leader;
  `quests_rachel.txt:5348` (checked) High Priest Zhed changes 17007 to 17008, IDs that episode 17.1 uses (a leftover of
  the old Nameless Island IDs).
Small:
- `quests_nameless.txt:6484-6511` (checked) level 70 exactly is ignored; `quests_rachel.txt:2664` (checked) missing `close;`,
  `:1379` dead branches; `quests_ein.txt:6365` needs exactly one Violin; `2012_headgears.txt:43` blank crystal name;
  `magic_books.txt:601-682` finished essences can be found again; `SealedShrine.txt:266` `> 990000` should be `>=`;
  `quest_db.yml` 11124 (Hornet) waits `+1d`, its neighbours reset at 04:00; 10084 has no hunt target; Royal Guard digging
  spots 06 and 07 share a cell (`royal_guard.txt:482-483`); Genetic 2217 needs 11 shards, the text says 10.
- `quests_15_2.txt:4839, 4857` Ebrik names Mugeosi, but Al takes the grapes. `quests_17_2.txt:3815` Rookie says a Heart
  Hunter scout drops Fluorescent Liquid (Rhyncho, Phylla, Plaga do).

### Client text problems of waves 3 and 4 (for the client scan; guide lines give the right facts where it matters)
- Wrong amounts: 9013 (3 gemstones, needs 10), 2020, 2021, 2045, 3006-3008, 3017, 7001-7003, 6021, 2217, 13071, 13141,
  7268, 12343, 12344. Wrong step: 6016, 6018, 11145, 10107-10123 (NPCs that don't exist), 12003, 12004, 12014, 2123-2128
  (Thor Volcano, one step off), 10077, 8199. Passwords to type: 5367, 12003, 3122.
- Names: Jaina/Jeyna, Solti/Salty, Pierrot Piel/Pier, Ismael/Ishmael, Crooks/Crux, Yggdrasilberry/Fresh Fruit, High Purity
  Energy Crystal/High Energy Crystal, Mana Crystallines/Mana Crystal, Ore Box/Purple Ore Crate, "Farmiliar" (11121),
  Molgenstein/Morgenstein, 12532's broken item link. The rest is in the reports.

## Script bug fixes (2026-12-22)
Commits ddca28d-4b0d298. The lists under waves 1-4 above are settled by this section. The map server loads cleanly (24,169
NPCs, 4,824 quests). Nothing was tested in game. Guide notes that warned about a fixed bug were removed or reworded, and the
client was rebuilt and installed (the two quest files; backup `tools/metaling/client_kit/out/installed_before/2026-12-22_230417/`).
- **Decisions (user, 2026-12-22):**
  - **Solo players must be able to do every quest, instance and access.** Multi-player gates are lowered to one player or
    get a solo path, without asking again (also in `CLAUDE.md`).
  - Bunker journeys: with no journey active, the Mysterious Device takes the player to Bunker Sayhu (day 1).
  - Thanatos: Burled opens the 3rd floor gate for one player. Hugel 8047: the Arcade Owner takes the player to Eukran.
  - Sky Fortress: Doyeon checks the kill (Stefan.J.E.Wolf, quest 9418) and opens the warp again until it is done;
    reporting stays leader-only.
- **Fixed:** everything in the lists above except the items below. Ayothaya's Shaman quest IDs were realigned with their
  client texts (12035 first materials, 12036 slates, 12037 second materials, 12038 comrade, 12039 report), guarded so
  players already in the quest end up on the right entry. The Swordsman tutorial's log goes through one helper,
  `F_tu_sword_log`. The academy's job quests (9266, 12307, 14142, 13101) are completed in `Job_Change`
  (`Global_Functions.txt`). `quest_db` got 14577 and 14578. Also found and fixed on the way: Sage's signature line, Rock Ridge
  sand mound IDs that clashed with 16085/16087/16088, Jasira's lost Lotus Flower, the librarian's third menu (16.2).
- **Not fixed, on purpose:**
  - 3465 (Terrian): the Illusion of Labyrinth is unfinished upstream. Its monsters are commented out in `mob_db` and nothing
    spawns on `prt_mz03_i`, so the `quest_db` entry stays commented out.
  - Missing content, no quest blocked: Bazett's three other investigation spots (`quests_13_2.txt`, fewer Manuk Coins), the
    academy's Fire Eggs (2299), vending machine (12306), "Hono O" (4268) and the old training ground (7117-7127).
  - Not bugs: the Eden Cat Paw Agent exists (`quests_dicastes.txt:7451`, same room as Instructor Ur; 50,000 zeny and Base
    Level 70 the first time; the 7233 guide now shows the route). Brasilis' Open Manhole is only reachable after the quest
    gate; the Recluse checking the Bananas that the Water lily takes later is the design. Hotcha gives no Job exp at Base 100+
    and Job 50+, like the other Mora dealers.
  - Needs an official value: 10084 has no hunt target (Wild Rose, count unknown; the guide says no hunt is needed), and Royal
    Guard digging spots 06 and 07 share a cell.
  - Story text: Rookie's Fluorescent Liquid source (`quests_17_2.txt:3815`).
  - Harmless dead code: `quests_rockridge.txt` second `rock_main_quest == 20` (Concave Rock), `quests_rachel.txt:1379`, Hotcha's
    second `.@playtime == 2` (`quests_mora.txt`).
- **To check in game:** pull the bunker's Mysterious Device (`un_bunker 103,95`) with no journey; Rock Ridge sand mounds during
  16078 (mounds and cacti visible, effects shown, the Coyote encounters still happen); Burled's gate alone (`tha_t02 231,161`,
  `thana_tower` > 0); the Arcade Owner at Hugel's bingo arcade with `hg_ma1` 6; a Sky Fortress run left before the boss; the
  Swordsman tutorial's quest log.

## Solo access wave (2026-12-23)
Commits a47956c-7b6416d. The map server loads cleanly (24,169 NPCs). Client rebuilt and installed (the two quest files;
backup `tools/metaling/client_kit/out/installed_before/2026-12-23_085429/`). Nothing was tested in game.
- **Searched** in the loaded scripts: `$@partymembercount` comparisons, `instance_check_party` amounts, `getmapusers` and
  `getareausers` comparisons, waiting room triggers above 1, and dialog that states a party or player count. Most
  `getmapusers` calls only check that a room is empty (one player at a time), or are seat limits (Malaya's Jeepney).
  "Only the leader" steps work with a party of one.
- **Rule used:** where a party was required, a party of one now works (instances need one anyway); the guides say "a party
  of one works".
- **Fixed:** Orc's Memory, Endless Tower, the Sealed Shrine and Nidhoggur's Nest (2 online members -> 1); Old Glast Heim's
  text ("more than 1 person"; its check always took one); Morocc's Continental Guard at `moc_fild20` (2 online members -> a
  party of one; the Rift fields of 3053 and the Eden board's 13155-13159); the Nameless Island treasure chest (party of 2
  -> 1). Louyang's revolution got a solo path (user's choice: no cart needed): a lone leader tells Sun Mao "I'll carry out
  the mission alone" at any recruiting stage, gets all 8 sets disguised (the soldiers let them and the Gunpowder pass),
  and Hao Chenryu makes all 8 Gunpowder at once; a recruit with no party is told to form one.
- **Also fixed:** `old_towns.tsv` still told players that the Thanatos 3rd floor gate needs 5 players (7048-7052), after
  871c390 opened it for one.
- **Left multi-player** (user, 2026-12-23): Okolnir, the arena's party mode, Poring War, the battlegrounds, Party Relay,
  Guild Relay, Hugel Bingo and marriage. Their rewards are a parked item.
- **To check in game:** Endless Tower with a party of one (`e_tower 81,105`); the Continental Guard at `moc_fild20 354,183`
  with a party of one (`@set rebirth_moc_edq 8` and a Continental Guard Paper, item 7826); Louyang: talk to Sun Mao
  (`lou_in02 77,37`) as the leader of a party of one, take the solo path at Base Level 50 or more, pass the soldier into
  the government office (`lou_in01 82,139`), make the Gunpowder with Hao Chenryu, walk out past the other soldier and
  report back.

## Item requirements (2026-12-23)
The user chose this point of "Still open" first (2026-12-23), and a `Bring:` line on every step that takes items, out of
three ways (that, only filling gaps, rewriting the quest text). Rules and workflow: `tools/metaling/questnav/README.md`
("Rules", "Item rows for one guide").
- **Kill counters were nearly complete:** 178 of the 192 guided hunting steps have `Targets`. The other 14 are scripted
  fights (job-change test rooms, ambushes, monsters the script spawns and counts itself); a quest window counter would
  count the wrong thing there, so they keep their notes. Rockridge 9460 (ore fragments) is an item
  step and has a `Bring:` line; the Devil's Tower 7569 (the injured) only waits for the kills of 7570, which has `Targets`.
- **Items as counters:** not possible when these waves were done (`Targets` counted kills only); possible since
  2026-12-23, see "Item counter test: Jellopy". About half of the quest texts name every item a
  step takes; the rest say nothing, or call it something else ("Patrol Journal" for the Patrol Log). The `Bring:` line
  gives the item DB's name as a tooltip link and the count the script takes, and leaves the text alone.
- **Tools:** `item` rows in `gen_client.py` (33ca6d5); `items.py` drafts them (8e286fa, 861c23d, 5ca208a).
- **Wave 1, the pilot: Dewata and Brasilis, done.** 22 quests got a `Bring:` line (Dewata 15, Brasilis 7); drafts
  deb468c and 0f8946d, review 0675c24. The first scan missed steps that end with `erasequest` (Dewata's Keris, 5053 and
  5054; Brasilis' Iara potion, 4133) and the Palm Oil repeatables 5046-5051, whose quest IDs and counts come from a
  table (added by hand). Fixed on the way: Brasilis 2202 said "Deliver to" for Jasi, who only looks at the Bananas;
  2203's note; 9028 now says that a caught Hydra becomes a Mystic Leaf Cat Ball. Client rebuilt and installed (the two
  quest files; backup `tools/metaling/client_kit/out/installed_before/2026-12-23_092456/`). Nothing tested in game.
- **To check in game:** a `Bring:` line's item link (Dewata 5039: `Bring: 60 [Palm Oil Fruit]`) shows the item when
  clicked or hovered, like the client's own `<ITEM>` links.
- **Wave 2: Eclage, Hugel, Louyang, Malangdo, Mora, done** (935b852-f8777ef). 60 quests got a `Bring:` line. Scanner
  fixes on the way (e74557f, ce5de7c): the walk past the ender stopped
  only at `close`, so a branch ending in `}` gave its quest the next state's items (Eclage 11312, 11313, 11321); quests a
  guide lists only as `skip` (most were linked in the client already) were never scanned, though their items are as
  unwritten as anyone's. That second fix also re-scanned wave 1 (Brasilis 4134, dropped). Found by hand: Hugel 12047 (the
  Suspicious Barrel takes the Steamed Crab Nippers with no quest change) and Louyang 11075 (Song Zhi Du takes every
  poison material you carry, and 7 tries in 10 fail and use them up; now a note). Dropped as not requirements: Malangdo
  7251-7256 (piece trackers erased with 7250), Mora 1112 (takes whatever clues you carry), Malangdo's Full Pail (used
  per brushing spot), Eclage 1518 (a Dustball-to-Candle swap). Rican (Malangdo 11217) only checks the Fresh Fruit, like
  Jasi's Bananas. Eight notes that only repeated the new line were removed. Client rebuilt and installed (backup
  `tools/metaling/client_kit/out/installed_before/2026-12-23_095721/`). Nothing tested in game.
- **Wave 3: ep13 and ep15, done** (24fc725-0e2b701). 56 quests got a `Bring:` line (ep13 39, ep15 17). The scan's
  usual blind spot was the biggest source of misses: the NPC takes the items, and the quest only changes on the next
  talk or with a bare `setquest` (ep13 7038, 7039, 7064, 8197, 8203; ep15 5359, 7648, 7650, 7652). Snorren (ep13 7064)
  took every Yggdrasil Berry you carried; he now takes the 6 the quest gives (user, 2026-12-23, `// metaling:`).
  Counts follow the scripts where the client text differs (Taab's feed jobs, 7043-7046, take 30 where the text says
  10). Quests no guide listed because their IDs are computed (`setquest 2179+...`, `changequest 7031+...`) were added
  to `ep13.tsv`: Dr. Lifeguard's daily ore runs 2179-2181 (with item rows) and 7031-7033 (skip). Dropped: Lugen's
  Supply Box check-ins (11092, 11094, 11096), the Record Fragments that 7652/7655 hand out. Client rebuilt and
  installed (backup `tools/metaling/client_kit/out/installed_before/2026-12-23_101648/`). Nothing tested in game.
- **Wave 4: ep14_18 and misc, done** (draft 0390b32, script fix b9eae81, review 11cd4e7). 42 quests have a `Bring:` line
  or a note. **NPCs that took the whole stack now take the count the step asks for** (user, 2026-12-23, `// metaling:`):
  Jarute (7579, 10 Bradium Boxes), Avant (7583, 3 Mana Crystals), Tasty (17335, 1 Communication Chip), Elena (18013,
  5 Cores of a Broken Doll) and Eruin's trap dailies (8688, 8690, 5 catches in any mix; that fix added 14 lines to
  `quests_18.txt`, and the guide's evidence lines were moved with it). Left as they are: Seihyu's Gardener's Cookie
  (16435; you can only hold one), cleanups of items that became useless (`quests_14_3_bis.txt` 850-852, `homun_s.txt`,
  the Guild Dungeon papers). Misses added by hand: the Half Flower dailies 5938-5941, the Gardener's Cookie (16435, in
  `ep14_18.tsv`; `instances.tsv` lists the quest too, so leave it out there), the Water Filter (8692, 8696), and a note
  that hidden ambush spots around the Flame Basin Scout take 2-3 Patrol Logs each (1266). Dropped: 5936's Half Flower and
  Dien's envelope (taken only if carried), Gudra's Recording Note (she hands a new one over), the Freezing Traps,
  Tamarin's Yummy Stem check (11357; 11359 takes them). Not requirements: the Juno Monster Society sodas (cooldown
  resets, teleports), the illusion enchant and biolab entry fees. Client rebuilt and installed (backup
  `tools/metaling/client_kit/out/installed_before/2026-12-23_103829/`). Nothing tested in game.
- **Whole-stack takers in waves 1-3, fixed** (7536e81, user, 2026-12-23): Song Zhi Du (Louyang 11074, 11075; the note
  now only warns that 7 tries in 10 fail), Sun Mao (8 Gunpowder), ep15's Operation Control Devices (7615, 20) and Fresh
  Grapes (5359, 30), Dr. Lifeguard's ore dailies (ep13 2179-2181, 10 or 5 Rough Minerals). Left as they are: cleanups
  of quest-only items (ep13's Tracing Log and Valdes, ep15's Reward Coordinator, Piffs and the memory portal, Malangdo's
  Picture Fragments, Lifeguard's Stone Fragments), Hibba swapping the Expedition Reports for a new set, the Token of
  Destruction 1:1 exchange, Mora 1112 (already capped at 30), the debug helper at `verus04,3,3`. Seen on the way, not
  fixed: the Reward Coordinator (`quests_15_1.txt`, about line 6211) checks the Wood count before deleting the Ropes.
  Client rebuilt and installed (backup `tools/metaling/client_kit/out/installed_before/2026-12-23_105115/`). Nothing tested in game.
- **Wave 5: ep16_1 and illusion, done** (draft 5427887, script fix 98a8be4, review 4b3faff). 50 quests have a `Bring:`
  line or a note. **Whole-stack takers fixed** (`// metaling:`): the Wigner quests' Stone That Contained Sea (14487 takes
  10, Mary's 14490 and daily 14493 take 15; the stones can't be stored, so spares were lost for the next daily). Left as
  it is: Narin's Shell Fragment (`quests_illusion_dungeons.txt` 6134, a story item the knight handed over). Settled: the
  prisoner's flower steps (5442 any one of nine flowers; the repeat 5444 takes the first one carried in list order, with
  a chance per kind, both in notes), the cleaning umbrella 14479 (its spot quests 14480-14482 list the items; the Maid
  gives 3 Poring Scourers, one per spot), the paired food hunts (16101/16102, 16111/16112: one handover of 10 Rotten Meat
  ends both, so only part 1 lists it, and the old `req` rows that said the same were removed). Dropped: Searud's Fishing
  Rod (3407, taken only if carried). `--unclaimed` found no misses: the rest are Honor Token shops, the Rune Magic Powder
  and Jellopy exchanges, the Worn-Out Belt mount and heal services, and the Banquet Invitation taken if carried. Client
  rebuilt and installed (backup `tools/metaling/client_kit/out/installed_before/2026-12-23_105904/`). Nothing tested in
  game.
- **Wave 6: ep16_2, dicastes, instances, eden_levels, done** (draft 5be13df2d, review f6c6798d7). 63 quests have a `Bring:` line. **No whole-stack fixes were needed:** every
  `delitem X, countitem(X)` in these scripts clears an instance-only item (Sealed Shrine's Token of Apostle and Essence
  of Fire, Lost Farm's Pitaya tails, the Heart Hunter base's Antique Gunpowder) or counts the whole hand-in on purpose
  (Silk's tails, where 20 or more give a better reward). Fixed rows: BK takes 2 Proofs Of Sapha's Honor over two talks
  (7191); Doha's final report 7203 ends with 7202, so only 7202 lists the evidence; the Crispy Anchovy (16044) and the
  Boss Pitaya Tail (8588, now in the note: it adds 2 to the reward) are only taken if carried. Misses added by hand:
  Cheshire's trace daily (7201, 10 of each), Rachel's material dailies (16038-16040, quest from `rand`), the flower girl's
  Slick Paper (16046, 16051), and **eden_levels' mission boards** (the scan found 1 quest: the rest end through
  `callsub`): 56-70's 3250-3263 (3250's text says 20 Rotten Bandages, the script takes 30), 71-85's Festival Masks (5057),
  Mingmin's gathering (13079, 13091, 13099). Spike's 11116/11119/11123 and the 26-40 board link their items already.
  Not requirements: the Temple of Demon God souls, the Villa hard-mode key, Gelkah's Courtesy Ticket prizes. Client
  rebuilt and installed (backup `tools/metaling/client_kit/out/installed_before/2026-12-23_111519/`). Nothing tested
  in game.
- **Wave 7: malaya and lasagna, done** (draft 438d46ca3, script fix 794cca2de, review 2956b8d60). 48 quests have a `Bring:` line.
  **Whole-stack takers fixed** (`// metaling:`): Woeon (7391, 30 Jejellopy), Kiko (7406, 10 Evil Spirit Bones), Eggling
  (14540, 3 Basilac Clams), the Boatswain (14558, 5 Basilac Clams; he still says "Give me all you have"). Left as it is: the Kid and the
  Tool Merchant (7716) take every Delivery Box, a cleanup of spares from extra Eggrings that nothing later needs (user). Moved: Malaya's holy item deliveries 7359-7364 are set and completed at once, so 7351 lists the 6
  Blue Gemstones and 6 Holy Waters. Misses added by hand: Totoy's Green Potion (2272), the nurse's Rotten Bandages
  (11284), the flowers for Diwata's repeat bouquet (7402), and the daily lunchbox run (14577, 14578), which no guide
  listed and now has links too. Only shown, so a note: the Delivery Box at Aglio (7715), Haru's Red Herb (7718). Sloth
  (7719) checks 2 Red Herbs and takes 1. Dropped: the Boarding Pass (14545, set and completed at once). Not requirements:
  the agimat and belt crafting, the refiner and tattooist, the Pintados dyestuff donations, Doram Token shops. Client rebuilt and
  installed (backup `tools/metaling/client_kit/out/installed_before/2026-12-23_112328/`). Nothing tested in game.
- **The Boatswain's dailies fixed** (user, 2026-12-23, `// metaling:`): 14560, 14561 and 14562 had the item check the
  wrong way round, so players with the items were refused and players without them hit a failing `delitem`. Not tested in game.
- **Wave 8: old_towns, lighthalzen and nameless, done** (draft d8590aae5, script fix 61f764d35, review a97bbbdf3). 63 quests have a
  `Bring:` line. Misses added by hand: the Drunken Man's 100 Apples (2076, now with a link to him), the Glass Bead (2090), the
  Old Pendant (2093), the Friend's Diary (12005), Fishbone's Jellopy (12014), the files for the Secret Wing (12019, 12021,
  12022, 12027), Ayothaya's Shaman, White Potion and Red Chile (12034, 12035, 12037, 8126), Moscovia's magic dust, gourd
  bottle and GUSLI materials (18071, 18072, 18077, 18117), Valdes' wine (3121) and Gooho Ahn's materials (3130). Satra
  takes 30 Coal over three visits (8084). Dropped: the fox's Holy Water, Bear's Footskin and Tiger Skin (8134; they only
  improve the odds), the Debt Note at the dryer (3108), and items that are only looked at (Old Pendant 2092, Friend's Diary
  12004; now notes). The Juperos plates (11019-11022, any new one of four kinds) and Baba Yaga's diamond (any of three)
  stay in words. `req` rows and notes that repeated the new line were removed. Client rebuilt and installed (backup
  `tools/metaling/client_kit/out/installed_before/2026-12-23_113835/`). Nothing tested in game.
- **Wave 9: jobs_22, jobs_first_21 and jobs_third, done** (draft b1712e57f, review 49e0735ae). 68 quests have a `Bring:`
  line. Misses added by hand: Mr. Smith's lists (2018, 2019), the Alchemist and Sage application items (2028-2030, 2043,
  2044), Bain's parts (2038), Uncle Hairy's (3002), the Crusader lists (3006-3008) and Holy Water (3013), the Blacksmith
  material and delivery steps (2003-2012, 2015), all seven Hunter lists (4002-4008), Sir Andrew's second list (9002) and
  Cheehee's stars (7010). The client text is wrong in 2003, 2005-2007, 3006-3008, 4002 and 7001-7003; a note says so.
  Only checked, so notes: Lucius' items (2053-2059) and Aile's (7001-7003, she takes only the 10,000 Zeny). Dropped:
  the Illusion Flower (2033, an optional shortcut, now a note), the Maneater Blossom (3001, Lalo refuses it), rows on
  quests set and completed at once (2016, 8008), the Monk mushrooms (either kind, 3027), and test items that are handed
  out or cleaned up. No whole-stack taker needed fixing (audit below). Client rebuilt and installed (backup
  `tools/metaling/client_kit/out/installed_before/2026-12-23_114500/`). Nothing tested in game.
  - Fixed on the way (user, 2026-12-23, `// metaling:`): the Crusader recruiter (`crusader.txt`) takes a Chivalry Emblem and
    a Hand of God instead of his item list, but left the quest window on the list. It now moves on to 3009.
- **Wave 10: rockridge, rachel, veins, academy, eden and unlisted quests, done** (draft 6c0e1d5d4, script fix 2edde99e4,
  review 875339baf). 41 quests have a `Bring:` line. **Whole-stack taker fixed** (`// metaling:`): Rock Ridge's Crouched
  Horse (9460, a daily) took every Fragment of Purple Ore; he now takes 10. The audit below had missed it. Misses added by
  hand: the Rock Ridge food deliveries (12383-12388), the pope's 40 Glacial Hearts (8100), each camel feeding (3071-3075),
  Subino's hunts (11339-11344), Thorn's Used Iron Plate (7239). Only checked, so notes: Ivory's soap ingredients (3065),
  Lockenlock's Steel (3081), Leonie's Red Potion (1238), the Novice Poring Egg (2296), the thermometer and folder at Thor
  Volcano (2117-2119). Dropped: quests set and completed at once (7809, 9457, 16082-16088), the Thief Manual (cleanup
  when a course is cancelled), Vicente's Stone and Lumin's Red Herb (not taken), the Tutorial Mantles (9172, just handed out).
  - **Quests no guide lists:** 105 of the 3,409 quest IDs named literally in scripts are in no guide. Three of them have
    item steps the scan can see, now in `jobs_third.tsv`: the Shadow Chaser keys and brush (7178, 7179) and the Spirit Handler's Strawberry
    (11779, which nothing in the quest window mentioned). The Faceworm's Nest finds only start a cooldown.
  - Client rebuilt and installed (backup `tools/metaling/client_kit/out/installed_before/2026-12-23_115019/`). The map
    server loads cleanly. Nothing tested in game.
- **Whole-stack takers, all loaded scripts checked (2026-12-23)**, and rescanned in wave 10. The search was
  `grep -rnE 'delitem[ (]*[^,;]+, *countitem' npc` plus counts read into a variable first.
  - Fixed (`// metaling:`): the Drunken Man (`quests_ein.txt`, 100 Apples), Rock Ridge's Demon (14672, 10 Deadly Poison
    Powder and 1 Explosive Powder), the Orc Warrior (`2004_headgears.txt`, only the vouchers missing to 10,000), Librarian
    Jekan (`megingard_seal.txt`, 1 Lantern), Alberta's Tourist (`obb_quest.txt`, 1 Well-baked Cookie; his line now says one).
  - Left, cleanup of quest or test items: the third job tests, Rebellion's artifacts and Tiny Flame, Monk mushrooms,
    `the_sign_quest`, `eye_of_hellion`, `dandelion_request`, Morocc's written requests, Okolnir's key, Rock Ridge's Violet
    Stone, the TE missions' stolen goods.
  - Left, the player agrees to hand over or sell everything: Thanatos' Liei, Kafra Passes, Glacial Hearts (Rachel), Stems
    (`tu_archer`), Ei'felle's medals, the coin and ammo exchanges.
  - Left, other: Riott (`bard_skills.txt`) takes your Eggs only when you have fewer than the 5 he wants; the Ranger test
    confiscates every Bomb Poring Box, so none can be used in the test.
  - Fixed on the way (user, 2026-12-23, `// metaling:`): the TE item missions (`te_mission_main.txt`) ask for 10, 20 or 30
    items but accepted 10 at every level; they now need the full count. Not tested in game.
- **Finding misses (step 3 of the README workflow):** `items.py --unclaimed GUIDE...` lists the `delitem` lines of the
  guides' scripts that no item row's evidence names, with the quest command next to each and the guides that list it
  (lines whose quest text links the item already are left out). Most are shops, enchants, crafting, cleanup or
  cooldown dailies; the rest are real misses. In wave 3 it listed about 40 lines per guide, 9 of them real.

## Older quests without a quest log (2026-12-23, pilot)
- **User's decision (2026-12-23):** pilot the long quests with quest window entries first, then judge the effort.
  Still undecided: `navigateto` only, quest log entries for everything, or a mix (entries for long quests, `navigateto`
  for short ones).
- **Survey:** 114 files. By a script count of the values of the main progress variable: 22 long (10 or more), 18 short (3-9),
  47 very short (0-2), 10 not guidance material (relays, Okolnir, WoE TE, shared functions, repair), 17 without dialog.
  `quests_comodo`, `doomed_swords_quest` and `quests_yuno` share `dmdswrd_Q`: treat them together. The 22 long files
  have about 535 progress values in all; Eye of Hellion has 35.
- **Pilot: The Eye of Hellion** (`npc/quests/eye_of_hellion.txt`, `HELLIONQ`): 28 entries, IDs 65000-65027. How it works
  and the steps for the next quest: `tools/metaling/questnav/README.md`, "A quest without a quest log". The six invisible
  click objects sparkle. Map server loads cleanly (24,170 NPCs, 4,852 quests); client built and installed (only the two
  quest files differ: 28 entries added, none changed).
- **Not tested in game.** The open risk is whether the client shows entries with new IDs. To check: `@set HELLIONQ 36`
  and relog: "The Eye of Hellion" should appear and point to Clanux (`prontera 269,326`). Talk to him: the entry should change
  to the training dummy (`prontera 223,82`), which should sparkle. `@set HELLIONQ 0` and relog afterwards:
  the entry goes away.
- **For the user to judge:** the entry for Welshyun's question hints at the answer (Odin's silver-roofed hall) without
  giving it.

## Item counter test: Jellopy (2026-12-23, works in game)
- **Result (user, Linux machine, 2026-12-23): the label works.** The quest window shows "Jellopy 0/5", not "Poring". The
  title ("Raccoon Mansedan") and description are the client's own text for quest 4318. Not reported yet: the view after
  a relog, clicking the objective, handing the items over.
- **Heading (user's decision, 2026-12-23):** the subheading above the counters said "Monster"; it becomes "Objectives" for
  every quest (`MSI_RENEW_QUEST_DETAIL_MONSTER` in `new.grf`'s string table). It is a row in the kit's
  `msgstringtable_fill.tsv`, so every build applies it. Installed on the Linux machine and seen in game. Other machines:
  pull, `build_all.sh`, `install.py` (`new.grf` is in no git repo).
- **Live count works (user, in game, 2026-12-23).** `Targets` entries with `Id` now take `Item:` (aegis name): the count is
  the amount in the inventory (no rentals, like `countitem`), up and down, stopped at `Count`, and the label is the item's
  name. `quest_update_items()` in `src/map/quest.cpp`, called from `pc_additem`, `pc_delitem`, taking or changing a quest,
  login and database reload; documented in `doc/quest_db.txt`. It replaces the stage 2 idea below. A machine that pulls
  this must rebuild the map server. Faster than the builder's `make clean server`: from `tools/docker/`,
  `docker compose run --rm --no-deps -T builder sh -c 'cd /rathena && make -j5 map'` (2 minutes; only if the last build was
  made there with the same configure options).
- **Kills and items mix (user, in game, 2026-12-23):** a second throwaway quest (4314: 5 Poring, 5 Jellopy, 2 Sticky Mucus;
  `npc/custom/metaling_mixed_test.txt`, Linux machine only) worked. Its removal is like the first one's.
- **Pilot proposed:** Dewata and Brasilis, the 22 quests with `Bring:` lines. No script there calls `checkquest(..., HUNTING)`.
  5054 (Keris) takes 4 items, one more than fits. Waits for the user's go-ahead.
- **Before using it on real quests:** 3 objectives per quest, kills included; scripts that call `checkquest(..., HUNTING)` on
  the quest see the item counts too; decide whether a counted item keeps its `Bring:` line.
- The test quest's client text is an unused Korean event, 너구리 만세단 (IDs 4310-4325): "Raccoon Mansedan" is a half-translated
  group name (roughly "Raccoon Hurrah Troupe"), and "Bains Samdoli" is Samdoli, a member in Veins.
- **Question:** can the quest window show an item counter ("Jellopy 0/5")? `Targets` count kills only, but an objective
  written with `Id` and `MapName` instead of `Mob` is sent with Poring as the monster and `MapName` as its name
  (`clif_quest_string()` in `src/map/clif.cpp`). Unknown: whether the client shows that name or "Poring".
- **State:** stage 1 (display only) is set up on the Linux machine and loads cleanly.
- **The two test files are not in git and must stay out of it** (never `git add -A` while they exist). They exist on
  the Mac and the Linux machine; the commands below recreate them. There is no source change.
- **Expected in stage 1:** the count stays 0/5 even with Jellopy in the bag; nothing on the server raises it yet.

### Set up
From the repo root. First check that `db/import/quest_db.yml` exists and has no `Body:` yet; if it has one, add only the
4318 entry to it by hand.
```bash
cat >> db/import/quest_db.yml <<'EOF'

# metaling: throwaway quest window counter test. Remove from "Body:" down to undo.
Body:
  - Id: 4318
    Title: Jellopy counter test
    Targets:
      - Id: 1
        Count: 5
        Location: sec_pri   # jail map without monsters, so kills never count
        MapName: Jellopy    # sent to the client as the objective's label
EOF
cat > npc/custom/metaling_jellopy_test.txt <<'EOF'
//===== rAthena Script =======================================
//= THROWAWAY TEST, never commit: quest window item counter
//===== Description: =========================================
//= Gives quest 4318, whose objective is labelled "Jellopy" 0/5
//= (db/import/quest_db.yml), and takes 5 Jellopy to finish it.
//= Load in game: @loadnpc npc/custom/metaling_jellopy_test.txt
//============================================================

prontera,160,188,4	script	Jellopy Tester#mtl	4_BOARD3,{
	mes "[Jellopy Tester]";
	switch (isbegin_quest(4318)) {
	case 0:
		mes "Start the quest window counter test?";
		next;
		if (select("Start the test", "Cancel") == 2)
			close;
		setquest 4318;
		mes "[Jellopy Tester]";
		mes "Quest 4318 added. Open the quest window and look at its objective.";
		mes "Then bring me 5 " + getitemname(909) + ".";
		close;
	case 1:
		mes "You have " + countitem(909) + " of 5 " + getitemname(909) + ".";
		next;
		switch (select("Hand over 5 Jellopy", "Remove the quest", "Cancel")) {
		case 1:
			mes "[Jellopy Tester]";
			if (countitem(909) < 5) {
				mes "That isn't enough yet.";
				close;
			}
			delitem 909,5;
			completequest 4318;
			mes "Quest completed. Check the quest window again.";
			close;
		case 2:
			erasequest 4318;
			mes "[Jellopy Tester]";
			mes "Quest 4318 removed.";
			close;
		}
		close;
	case 2:
		mes "The test quest is completed. Remove it from your quest log?";
		next;
		if (select("Remove it", "Keep it") == 2)
			close;
		erasequest 4318;
		mes "[Jellopy Tester]";
		mes "Quest 4318 removed. Talk to me to start over.";
		close;
	}
	close;
}
EOF
```
Then `docker compose restart map` (from `tools/docker/`) and check its log for errors. Quest 4318 is used by no script;
the client already has text for it ("Let's bring 5 Jellopy to Bains Samdoli.").

### Next: run it (the user, GM character of group 99)
1. `@loadnpc npc/custom/metaling_jellopy_test.txt` (again after every map server restart), then `@warp prontera 160 186`.
   The NPC is a notice board, "Jellopy Tester", at `prontera 160,188`. Choose "Start the test".
2. In the quest window, and in the small tracker if it shows the quest, note:
   - the objective's name: Jellopy, Poring, something else, or no objective line;
   - the count: 0/5 or not;
   - whether the objective can be clicked and offers to navigate to a monster;
   - errors, garbled text or a crash.
3. Relog and look again: the login list is a different packet from the one sent when a quest is added.
4. `@item 909 5`, "Hand over 5 Jellopy": the quest completes. Talk again, "Remove it", to repeat.
- If the client crashes at login because of the quest, log out and run
  `docker exec rathena-db mariadb -uragnarok -pragnarok ragnarok -e "DELETE FROM quest WHERE quest_id=4318"`.

### Then decide
- **Shows "Jellopy 0/5":** ask the user whether to do stage 2, a temporary script command that sets an objective's count
  and sends `clif_quest_update_objective`. The NPC would set it to `countitem(909)` when talked to, which shows whether
  the client updates the number live. Needs a rebuild (about 10 minutes). Real use would also need the count to follow
  item pickup and loss, where nothing runs today.
- **Shows "Poring" or nothing:** drop stage 2 as planned; the `Bring:` lines stay the way to show item requirements.
- Record the result here and in "Item requirements" ("Items can't be counters").

### Remove (on each machine that has the files, the Mac included)
Remove the quest from every character that took it (the NPC's menu, or the database command above). Delete
`npc/custom/metaling_jellopy_test.txt` and everything from `# metaling: throwaway` down in `db/import/quest_db.yml`, then
restart the map server.

## Step 4: next
- **First:** decide which quests get item counters (`Item:` objectives, working in game), see "Item counter test: Jellopy".
- The other points under "Still open from the assessment".
- If the client data changes (`data.grf`), rerun `tools/metaling/questnav/navi_maps.py`.
- Before a wave, if `assess.py` fails because `work/files.tsv` of the proofreading is missing, rerun
  `tools/metaling/proofread/mkref.py`.
- Lines installed so far are not tested in game beyond Malaya; ask the user to spot-check a quest or two per wave.

## Still open from the assessment
- Quest IDs missing from `quest_db`: 14577 and 14578 were added (2026-12-22); 3465 cannot work (see "Script bug fixes").
- `navigateto` (or a quest log) for the older quest files without one: piloted, see "Older quests without a quest log".
- Kill and item requirements: done (2026-12-23), see "Item requirements".
- In game: does a quest window link to a map the navigation doesn't know (an instance, `ecl_in04`) do anything? If it
  works, `gen_client.py` can link them again.

# Step 2: proofreading NPC dialog (typos and names)

## State as of 2026-12-19 (proofreading complete, all 11 waves done)
- **All 499 loaded dialog files are proofread.** `plan.py` shows 0 files left. What remains of step 2 is for the user: the
  "Parked decisions" at the top of this file and the in-game checks below.
- **After pulling from upstream:** new or changed dialog is not proofread. Remove changed files from `done.txt`, rerun
  `mkref.py` and `plan.py`, and follow "One wave" in the proofread README. Lessons for running agents:
  - Give each agent an assignment file (`work/assign/wave10/` and `wave11/` have examples).
  - A usage limit stopped two agents in wave 11. Nothing was lost: they save after every file, and `SendMessage` to the
    same agent resumes it.
  - Merge by file, not only by batch: agents share a scratchpad, and rows of other batches turned up twice.
  - Check claims against the code. Several reported script bugs were harmless or misread.
  - If the map server never gets ready, look at `docker ps` first: after a reboot all containers are down (`docker compose
    up -d db login char map` in `tools/docker/`).
  - To wait for a restart, give `--since` a time zone: `T=$(date +%Y-%m-%dT%H:%M:%S%:z)` before it, then `docker logs
    --since $T rathena-map`.
- **Waiting for an in-game check by the user:** a failed refine with normal and HD ore, card separation, a failed
  enchant (Mora), the Sous Chef's Bun errand in Lasagna, and the "Swordsman" job name in the client. From wave 8:
  quitting the Monk mushroom test, Imelda's extra errand (Malaya), the Poison King quest (Louyang; no character
  had started it on 2026-12-20), and Lumin's second answer at the Arena board. From 2026-12-20: telling Nagash Arses about the
  plot in Poison King (one bottle, quest log moves on), the kill counts of Nidabehl Challenge 2, and the renamed NPCs and items
  (`@item 6757`, `6824`, `13423`, `13424`; `@warp lasagna 140 245`, `@warp ecl_in04 108 215`).
- **Later, by the user (2026-12-18): a full scan of the client** for text that is still Korean or does not match the
  server. Not part of wave 8. Known so far: navigation names (`data.grf` `navi_*_krpri.lub`) are Korean,
  monster names were never audited, and the refine window may still warn that gear can be destroyed.
- **Scope, by the user:** typos and names only (items, monsters, skills, NPCs, places, proper
  nouns). No rewording or style changes in this pass.
- **Method:** Sonnet agents read the scripts in batches and propose changes as TSV rows; they
  never edit. This session validates, merges and takes the unsure rows to the user, then applies and
  commits. Tooling, the full workflow and the user's precedents are in
  `tools/metaling/proofread/README.md`.
- **Done: the Eclage pilot** (commit 760131a). It covered `quests_eclage.txt`, `EclageInterior.txt`,
  `cities/eclage.txt` and `guides_eclage.txt`, and made 125 line changes: 92 typos, 28 item names, 2
  monster names and 5 NPC names. `tools/metaling/proofread/done.txt` lists the finished files.
- **Done: wave 1, episodes 13–15** (commits 98bc81f–d7c5dc3). 8 Sonnet agents (batches 001–007 and
  015 of the plan) covered `quests_13_1`, `quests_13_2`, `eden/11-25`, `quests_14_3`,
  `quests_14_3_bis`, `quests_15_1` and `quests_15_2`. They proposed 480 rows. After review: 493 fixes
  on 464 lines (274 typos, 128 item names, 29 proper nouns, 24 NPC names, 22 monster names, 16 place
  names). The user settled Hillslion and the rule that the DB name wins where the item is referred to
  as an item; both are in the README precedents. `namecheck.py` on these files found 10 candidates,
  all covered by the agents. A hunspell recall check on two ranges found nothing missed.
- **Done: wave 2, episodes 16–18** (commits 903b253–bbf5d43). 12 Sonnet agents covered
  `quests_16_1`, `16_2`, `17_1`, `17_2` and `18` (batches 001–012 of that plan). They proposed 918
  rows; 911 were applied plus 16 hand fixes, changing 891 lines (about 576 typos, 132 item, 106 NPC,
  47 monster, 31 proper-noun and 18 place names). Precedents settled everything, so no unsure row went
  to the user. The new spellings are in the README. Additions by the orchestrator: batch 002 ran
  out of budget before writing 9 rows (`Did yo get`, `soft cloth` → Soft Silk). Erst → Est was applied
  to 16.2, which no agent had flagged. Commit 903b253 makes `apply.py` keep the raw CP949 bytes that
  three of these files contain; without it the run would have crashed.
- **Done: wave 3, headgears to Archer** (commits f8b1c43–62244c7). 12 Sonnet agents covered batches
  001–012 of that plan: the headgear quests, the Criatura Academy, Eden 26–99, the Dungeon Signposts
  (`adven_boards.txt`), WoE `agit_main*`, Airship, Alberta, Alchemist, Aldebaran, Amatsu, Archbishop
  and Archer, 51 files. They proposed 766 rows. After review, 735 were applied plus 7 hand fixes, on
  720 lines (388 typos, 153 item, 115 monster, 32 NPC, 22 proper-noun, 19 skill and 6 place names).
  The user decided three questions: the item DB name 5048 "Cresent Hairpin" was fixed in place to
  "Crescent Hairpin" (`# metaling:` comment); the client name generator and `rebuild.sh` were rerun
  and `System/itemInfo_true.lub` reinstalled (only that file changed). The signposts' search keys and
  floor lists now use the DB monster names, since players type what they see over the monster. The
  Rare Poison Herb Collector (`3rd_trader.txt` 75) now takes Ment (708), as its menu says, instead of
  Anodyne (605).
- **Done: wave 4, arena to Dewata** (commits 8c7da85-fa679d3). 11 Sonnet agents covered 70 files:
  arenas, Assassin, Ayothaya, Bard, Bio 4 rewards, Blacksmith, `books.txt`, Brasilis, the
  Brisingamen seal, bulletin boards, shops, Comodo, the cooking quest, Crusader, Dancer, Devil Tower
  and Dewata. 749 rows plus 7 hand fixes changed 713 lines (302 typo, 244 item, 119 monster, 28 skill,
  23 proper-noun, 21 NPC and 12 place rows). `spell.sh` over every file found 5 misses. A map server
  load was clean; nothing was played through in game. The user had skill 531 renamed in the DB from
  "Cicada Skin Sheeding" to "Cicada Skin Shedding" (e38c0d0); the client skill names were rebuilt and
  installed in `new.grf` (backup `new.grf.bak-2026-12-18`).
- **Done: wave 5, Dicastes to Endless Tower** (commits 66fe77b-9cf04b0). 11 Sonnet agents covered 49
  files: El Dicastes, Dewata quest, doomed swords, dungeon warper, dye maker, Edda Half Moon, Eden
  100-140, Eden quests, tutorial and market, Einbech and Einbroch, the enchant NPCs, Endless Tower and
  the 175 quests. 700 rows were proposed; 699 lines changed. `spell.sh` over every range found 3
  misses. The user decided: item 6304 is "Proof Of Sapha's Honor" everywhere, and item DB names 6024
  "17 Carat Diamond", 11520 "Mora Mandarin" and 13310 "Eden Huuma Shuriken I" were fixed in place. 2844
  "Light Of El Dicastes" and 13112/13113 "Eden Revolver I/II" were fixed under the same rule. Client
  item names were rebuilt and installed (backup `translation_kit/out/itemInfo_true.before_2026-12-18.lub`).
  The map server load was clean; nothing was played through in game.
- **Done: wave 6, Eye of Hellion to Horror Toy Factory** (commits 3379e7b-5e2a4bf). 12 Sonnet agents
  covered 57 files: Hugel, the Illusion dungeons, Gonryun, the guild relay, Geffen, Genetic, Ghost Palace,
  the god items, Guillotine Cross, Gunslinger, Eye of Hellion, the fortune teller, the guild dungeon events
  and Hazy Forest to Horror Toy Factory. They proposed 596 rows; with the orchestrator's additions, 606 were applied, on 542 lines (313 typo,
  180 item, 49 monster, 35 proper-noun, 25 NPC and 4 place rows). `spell.sh` over every file found 1 miss
  ("Moroc Desert"). The user decided: mob 3750 is now "Matte Drainliar" and item 6010 "Pickaxe" (was "Hoe");
  6651 "Rusty Bracelet" was fixed under the same rule. Client item names were rebuilt and installed (backup
  `translation_kit/out/itemInfo_true.before_wave6.lub`). The map server load was clean; nothing was played
  through in game.
- **Done: wave 7, Hugel city to Lighthalzen** (commits cb86a7a-ec0c64e). 12 Sonnet agents covered 47
  files: Hugel, Hunter, Infinite Space, Izlude, Jawaii, the Juno monster society, Juperos, the Kafras, the
  Kiel Hyre quest, Kagerou and Oboro, Knight, KVM, Lasagna and Lighthalzen. They proposed 598 rows; with the
  orchestrator's additions, 603 were applied plus 1 hand fix, on 556 lines (267 typo, 148 item, 97 NPC, 38
  skill, 24 proper-noun, 17 monster and 12 place rows). `spell.sh` over every range found 2 misses
  ("descendents", "Lullabye"). `namecheck.py` found 11 candidates: the agents had covered the real ones.
  Precedents settled every unsure row. The map server load was clean; nothing was played through in game.
- **Done: wave 8, Lost Farm to Mora** (commits 3a6be4e-cef3ef5). 12 Sonnet agents covered 40 files: Lost Farm,
  Louyang, Lutie, the level 4 weapon quest, Mage, Malangdo, Port Malaya, marriage, Maze of Oz, Mechanic, the
  Megingjard and Mjolnir seals, Merchant, Minstrel, Monk, the monster museum, race and tamers, and Mora. 597 rows
  (70 by the orchestrator) plus 2 hand fixes, on 578 lines (325 typo, 134 item, 48 monster, 42 skill, 34 NPC, 13
  proper-noun and 1 place rows). `spell.sh` over every range found 1 miss ("drawed"). The user decided the item DB
  names 2907 "Buwaya Agimat Tattoo", 2910/15051/15052 "Bakonawa ...", 6502 "Silver Cross" and 6504 "Cast Iron
  Cauldron"; client item names were rebuilt and installed (backup
  `translation_kit/out/itemInfo_true.before_wave8.lub`). The map server load was clean; nothing was played
  through in game.
- **Done: wave 9, Mora quests to Payon castles** (commits bc7c069-925582d). 12 Sonnet agents covered 42 files: Mora and
  Morocc, Moscovia, Nameless Island, Morse Cave, Niflheim, Nightmare Biolab, Nightmarish Jitterbug, Ninja, the novice
  exchange, Nydhogg's Nest, Octopus Cave, Okolnir, Old Glast Heim, Orc's Memory, the party relay and the Payon
  castles. 598 rows (29 by the orchestrator), on 571 lines (303 typo, 211 item, 33 monster, 29 NPC, 13 proper-noun and 9
  skill rows). `spell.sh` over every range found about 5 misses, all at the end of batch 005; reading batch 003's
  range again found 11 more rows. Precedents settled all but one unsure row ("Mikatsuki", parked). The map server
  load was clean; nothing was played through in game.
- **Done: wave 10, Payon to Splendide** (commits 642613f-87fa396). 12 Sonnet agents covered 68 files: Payon, Poring War
  and Village, Priest, Prontera, Rachel, PvP, quivers, Ranger, Rebellion, refiners, renters, Regenschirm, Rock Ridge,
  Ritual of Blessing, Rogue, Royal Guard, Rune Knight, Sage, Sarah and Fenrir, Sara's Memory, the sealed instances, Shadow
  Chaser, Merchant skills, Sky Fortress, the Sleipnir seal, socket enchants, Sorcerer, Soul Linker, Spirit Handler and
  Splendide. 642 rows (59 by the orchestrator) plus 12 hand-fixed lines, on 635 lines (357 typo, 122 NPC, 96 item, 42
  skill, 11 proper-noun, 9 place and 5 monster rows). `spell.sh` over every range found 3 misses ("descendents",
  "knowledgable", "dont"); reading the last third of `quests_prontera.txt` found 2 more. `namecheck.py` found nothing real.
  Item DB names 6269 "A Master's Brush" (was Blush) and 2796/2797 "Magical Stone" (was Rocks) were fixed in place under the
  AegisName rule; client item names were rebuilt and installed (backup
  `translation_kit/out/itemInfo_true.before_wave10.lub`). The map server load was clean; nothing was played through in game.
- **Done: wave 11, Stalker to Juno** (commits e30fcbb-3fbd565), the last one. 14 Sonnet agents covered 59 files: Star
  Gladiator, Super Novice, Sura, Swordsman, The Sign, WoE TE, Temple of Demon God, Thanatos, Thief, Tierra Gorge, the
  training zone, the first class tutorials, Turbo Track, Twilight Garden, Umbala, Valkyrie, Veins, the two villas,
  Wanderer, Warlock, Water Garden, Wizard, Wolfchev's Laboratory, Wolves and Juno. 608 rows (28 by the orchestrator) plus 2
  hand fixes, on 593 lines (347 typo, 101 item, 54 skill, 37 monster, 37 proper-noun, 27 NPC and 5 place rows). `spell.sh`
  over every range found 1 miss ("Engoloria"); a scan for missing words found 5. `namecheck.py` found nothing real. Item DB
  names 6604 "Essence Of Rune" (was "Essence Rune Magic") and 22566 "Frost Crystal" (was "Last Year's Frost") were fixed in
  place under the AegisName rule; client item names were rebuilt and installed (backup
  `translation_kit/out/itemInfo_true.before_wave11.lub`). The map server load was clean; nothing was played through in game.
- **Pilot lessons:**
  - Agents must read every line. One pilot agent only spellchecked its range; the full-read rerun
    found 7 more real errors on the same lines.
  - Accuracy of `sure` rows was high. Spot checks found no wrong ones.
  - `unsure` rows need the user. Most can be settled by the precedents in the README.
- **Systematic name check** (`namecheck.py`): across all 499 dialog files it finds about 230
  candidates, roughly half noise. It only catches names next to an ID or color-highlighted, so it is
  a cross-check for the agents, not a replacement. Not yet triaged.

## Open
- **Garbled translation leftovers, parked** (need the Korean original or a guess):
  `quests_eclage.txt` 8320 "MalangdoX Records on refinementO", 9184 "rethe arrangements = but",
  9515 (a word missing before " should I really"), 9540 "= what" and 10258 "= try" (the
  run-together words on those lines were fixed). Add new ones here as waves find them.
  Wave 1: `quests_13_1.txt` 611 "You seemed a sore weak of a soul" and 4542 "5.....and check";
  `quests_13_2.txt` 1112 "....2.j..."; `quests_15_1.txt` 681 "The content of the Atnad archaeological
  group Pick it up. must be" and 3521 "I have taken away the herbs of your Gather the herb."
  Wave 2: `quests_16_1.txt` 1274 "Iwine.", 4713 "I am still glad that I is OK"; `quests_16_2.txt`
  612 `"I have " + strcharinfo(0) + " come to compensate"`, 1646 "we can feel buy tickets", 4588 "Are
  they it Mason and Milo", 9440/9444 (Grandma Lucy, "Adler's and that?"); `quests_17_1.txt` 1500 "The
  type that day to day!", 6822; `quests_17_2.txt` 7133 "dangerous ." (a word missing); `quests_18.txt`
  10183 "<B>Our</B>is in", 11650 "rearrangement.a person who does.", 12402–12404.
- **Untranslated Korean left in dialog (wave 2).** These are raw CP949 bytes, which the Korean client
  displays as Korean, so they need a translation, not a byte fix: `quests_17_2.txt` 320–323 (Alp's
  lines), the "Mansion Manager" header and speaker tags (655–1140, 8050–8460), and "Caution" at 4821
  and 4828; `quests_18.txt` NAVI labels at 4551 and 5054 (5054 is probably "Maze of Oz", as at 5069).
  Symbols such as the Cleaning Robot's `\xa5\xd8` (Ω), the `A1C6` degree signs at `quests_18` 12177
  and 12414, and the `A1E1` marks in `quests_16_1` 2717–2773 are correct CP949 and display fine.
- **Parked in wave 3:** garbled or unclear text: `alchemist_skills.txt` 1129 "The guy next / time",
  `academy.txt` 10835 "We I can tell", `2008_headgears.txt` 139 "That Pow is" (the reward is a Catfoot
  Hairpin), `archbishop.txt` 287 "the Word spring" (Urd's?). Names: `quests_airship.txt` 2693 "Gyver"
  vs 2698 "Guyver" (no other use); `2012_headgears.txt` 148 "Ground Petite" (DB: Petite); the
  signposts' tip text still says "Skel Workers", "Gopinch" and "Kiel" (only search keys and lists were
  changed); mobs 2088/2089 are both "Scaraba Egg" in the DB, so the board keeps "Uni-horn"/"Horn
  Scaraba Egg" as its keys. WoE spawns of mob 1270 keep the label "Tower Keeper" (deliberate). The
  `2012_headgears.txt` reward list at 497–525 is unreachable and was not edited.
- **Names parked in wave 2 (no header to settle them):** `quests_16_1` 9179/9221: the
  Bodyguard Jerad and Martin speaker tags look swapped between `Bodyguard#ep16_1_m` and `_g`.
  `quests_16_1` 18168 "Noyel! ... Noel." was left as written. Philofontes is called "[Tess]" about 104
  times, and Rookie "Lucky" about 17 times; both look like deliberate aliases. The Schwarzwald spellings
  ("Schwaltzvalt", "Schwartz") in `quests_16_2` were left as written; only `quests_17_1` 3086 "Schwartz
  Republic" was changed. The `quest_db` title of 7701 now says Ymir like the dialog.
- **Memory Record, settled 2026-12-20 (user's decision):** the item DB names were translation errors and now match the dialog:
  6757 "Memory Record" (was The Memory Recorder) and 6824 "Laboratory Memory Record" (was Experimental Dong Memory Record).
  Client item names rebuilt and installed (backup `translation_kit/out/itemInfo_true.before_memory_record.lub`).
- **Quest data fixed 2026-12-20 (user's go-ahead):**
  - Quest 7538 (Nidabehl Challenge 2) now counts Heavy Metaling and Cobalt Mineral, as in the dialog, the Korean client text
    and the Nidabehl spawns. It had Skeleton General and Am Mut, copied from 7535.
  - Poison King (`quests_louyang.txt`, Nagash Arses): needs 1 Poison Bottle, the one he takes (was 2). His step also swapped
    quest 11077, but the player holds 11076 there, so the quest log stayed stuck from then on. Characters already past it
    keep the old log entry; the quest itself runs on `ch_poison`.
  - Academy quiz (`academy.txt` 6880/6885, Thief gets two points, Archer none): left as it is (user's decision).
- **Quest titles and last names, settled 2026-12-20 (user's go-ahead):** 92 titles in `db/re/quest_db.yml` now use the names
  from the dialog and DBs, each with `# metaling: upstream has`. Besides the parked ones: "Lope & Euridi" (was Ropewa &
  Yuridi; "wa" is Korean for "and"), the Mora missing persons (as on their remains NPCs), Daora, Atnad, Verkhasel, Karacas
  and others. The server only loads these titles and never shows them: what players read is the client's quest text, which
  needs the same names in the client scan. Left: plain typos in titles ("Reseacher", "disounts", "Filty"), "Sweepy's
  request" (NPC "Sweep") and names that no loaded script settles (Doomk, Lyoda, Lared, Balaur, Ferrus).
  - "Eden Saber I/II" (13423, 13424, were Sabre; user's decision), like "Eden Saber III". Item DB, Eden shop text and client
    item names (installed, backup `translation_kit/out/itemInfo_true.before_eden_saber.lub`).
  - "Gyver" (Airship, was also Guyver). Lasagna's Captain Tomas is Malangdo's Village Chief "Tomas#mal": "Tomas", full name
    "Tomei Tomas" (was Thomas, Tomatomas, Tomei-Tomas). His ship is "Navi" like in Malangdo (was Butterfly; "navi" is Korean
    for butterfly). "The sensitive eldest" (was cut off at "ela") and "Supreme Electric Rope" (was Elec rope).
    "Giantaurus Butter" stays: no source settles it. All by user decision. The client's quest text was not checked for these.
  - "Kafragarten" (5 titles; the scripts already had it). "Novice Vending Machine" (was "Vending Machine for Nov").
  - Priest "Yus" (Yus Amal) in `quests_18.txt`: was also Yuseh, Yuse, and "Youth" on 6 lines. The villagers called "Angry
    Youth" and so on are other people.
- **NPC headers: misspellings fixed 2026-12-20.** All 6,101 display names in the loaded scripts were spellchecked and
  compared with their own speaker tags, with each other and (monster museum) with the mob DB. Headers, speaker tags and
  script references were changed together. Checked by a clean map server load only, not in game.
  - Misspelled: Hillslion (`#alba01`), Suspicious Dealer, Bizarre Sculpture, Splendide Soldier, Serious Venknick, Britoniah
    Training Instructor, Monstrous Man, Gaunt Prisoner, Food Distributor, Restaurateur, Concave Rock, Dark Machine TX100,
    Laphines' Conversation, and six monster museum exhibits (now the DB names).
  - "Awfully Suspious Dealer" is now "Truly Suspicious Dealer": with "Awfully" the corrected name is over 23 characters.
  - Same character, clear majority: "Nidhogg" (Hazy Forest, Eclage), "Elena Volkova" (17.2, and mob 3630 in the DB), "Hibba
    Agip" and "Abidal the Advisor" (16.1).
  - Recurring characters, approved by the user the same day. The item DB name wins: "Nihil", "Kaya Toss", "Shalosh",
    "Sarah Irene", "Bazett Teablack" (item 6074; was also Barget Tiblack and Bagette Teeblack). Otherwise the most common one: "Maggi", "Mark Esha" and "Alice Esha", "Alp Ocart". The castle
    is "Vidblainn" (`castle_db.yml`, flag, warper). Also changed: four `quest_db` titles, and the instance "Sarah's Memories"
    (`instance_db.yml` and `SaraMemory.txt` must match). Every quoted NPC reference in the changed files still resolves.
  - "Philopontess", short name "Tess" (user's choice: the double S makes the nickname obvious). Item DB cards 300494 "Tess Card"
    and 300495 "Secret Wing Philopontess Card" were changed to match; client item names were rebuilt and installed (backup
    `translation_kit/out/itemInfo_true.before_philopontess.lub`).
  - "Jarute HesLanta" and "Jarute Vyhannus" (14.3 had Jeruth Hesranta and Jeruth Vehanus). "Jarute" is a title, minister.
    "Diel" is the government building at the north end of El Dicastes.
  - "Marry Jae" (weekend dungeon) and "Marry Jay" (Friday dungeon) stay separate (user's decision).
  - For the client scan: `OngoingQuestInfoList_True.lub`, `tipbox.lub` and `mapInfo_true.lub` still have Britoria, Elena
    Bolkova, Nyhill, Kaya Tos, Philofontes, Barget Tiblack, Jeruth Hesranta and Sara's Memory.
- **Pilot row left as written, for a later look:** "Moroq's" (`quests_eclage.txt` 9530).
- **Content bugs: fixed 2026-12-17** (commits 671d286 and the one after it). `quests_18` 7869 quest
  1655 → 16555 (the Dinar route of the daily could not finish); `quests_14_3_bis` count checks 39/29 →
  40/30 to match `delitem`; `npctalk` targets in `quests_16_1` 5788/5790 (`#ep16_0` → `#ep16_01`, the
  NPC that scene uses) and `quests_17_1` 1810 (stray comma); `quests_eclage` 6486 speaker tag → Wandering
  Merchant; `quests_15_1` 2595 cut-off menu option; `quests_15_2` 2414 colon (harmless: the parser
  skips any one character after an assignment); `quests_17_2` 2323 literal tab. Found while fixing:
  Police Chief Kesler's repeat token exchange (`quests_15_1` 2611) gave 1–2 tokens 0 or negative
  envelopes; by the user's decision it now pays 1:1, like the first exchange. The 5 Doom Prayers spawned
  as mob 3157 are the ones that speak the "Doom Prayers Executive" lines, so the user had them renamed to
  "Doom Prayers Executive" (`quests_15_1` 6623).
- **Content bugs from wave 3: fixed 2026-12-18** (commit 48e214b). `academy.txt`: `.@count[i]`, four
  quiz answers that never scored, he/she in the quiz story, and the "Quite Trainee" header (now Quiet;
  no script refers to it, `SystemEN/Navi_Data.lub` still says "Quite", but the client never loads it).
  `eden/41-55.txt`: the Phen, Orc Skeleton, Zenorc and Mummy missions are in the menu.
  `archbishop.txt`: the `delitem` amount, and Dayan "in Umbala". `2004_headgears.txt`: speaker tag.
  `adven_boards.txt`: Anolian key (placeholder tip text) and Ghostring's description. Checked by a
  clean map server load only, not played through in game.
- **Content bugs from wave 4: fixed 2026-12-18** (commit 58a5b64, approved by the user).
  `brisingamen_seal.txt`: the snow mound menu (the orphaned puzzle cube remark was dropped, so "Cancel"
  no longer hurts) and `hideonnpc "Berling#1"`. `books.txt`: "Cancel" in three dungeon encyclopedias.
  `counteragent_mixture.txt`: a garbled duplicate line, 3 places. `cooking_quest.txt`: Chulsoo moved
  back to Payon. Checked by a clean map server load only.
- **Content bugs from wave 5: fixed 2026-12-18** (commit 9cf04b0, approved by the user).
  `quests_dicastes.txt`: Jalapeno's reset and failure lines (misspelled comparisons).
  `eden_100_111.txt`: quest 130010 -> 13010. `eden_common.txt`: blank "Mission Map". `dts_warper.txt`:
  two dungeons printed on one line. `quests_ein.txt`: Megass's "You again?!" scene could never play; he
  now throws players out with -90% HP at steps 4 and 5 of the love quest. Checked by a clean map server
  load only.
- **Content bugs from wave 6: fixed 2026-12-18** (commit 5e2a4bf, approved by the user). Checked by a clean
  map server load only.
  - `guildrelay.txt`: the "gain 1-3 levels" tests compared Base Level with itself. The starting level is now
    kept in `guildtime`. Also the Sage step 81 -> 71, and Champions count as Monks.
  - `gld_mission_exchange.txt`: Kvasir ring trades stopped on a script error. `quests_gonryun.txt`: the
    medicine check now matches what it takes.
  - `gdevent_aru/sch.txt`: the GM reset called a missing label, and `killmonster` used the wrong case
    (`OnMyMObDead`; event names are case-sensitive there).
  - `FacewormsNest.txt` missing `break`; `god_se_festival.txt` Juno NPC never disabled;
    `guillotine_cross.txt` warp after `close`; `fortune.txt` money card 27 and future card 55 had no text
    (they now share the next card's); `quests_hugel.txt` Ashe's touch trigger skipped `changequest`.
  - `quests_illusion_dungeons.txt`: daily markers (`iillusion_moonlight`) and four `npctalk` targets.
    `garden_of_time.txt`: the Dimension Prison names.
- **Content bugs from wave 7: fixed 2026-12-18** (commit c7bcb37, approved by the user). Checked by a clean
  map server load only. Line numbers are from commit ec0c64e.
  - `lasagna_npcs.txt`: the Sous Chef's Bun errand. Quest 14564 is missing from `db/re/quest_db.yml`, so
    `setquest` fails after the timer quest is erased, and the hand-in loop (7520) starts at 14565; the NPC then
    says nothing. 7764 `||` should be `&&` (Machie's later lines never show). 3182 `switch(.@quest_id)` lacks
    `[.@i]`, so every old job pays the Secret Ingredient reward. 3480 checks item 921 but takes 918. 2280
    lists 28423 twice (the second should be 28424).
  - `quests_lighthalzen.txt`: 8429 `lght_boss` should be `lhz_boss` (Karl never closes quests 12015-12027; the
    admin NPC at 10254 has the same misspelling). 3805 and 4108: the curse condition can never be true (`&&`
    for `||`). 235-269: `.@player_name$` is used before it is set. 11977/11981: the admin switch calls labels
    that do not exist.
  - `juice_maker.txt`: 68 the "Talk" menu has no `case` labels, so Talk does nothing; 103 `close` comes
    before the Candy is given.
  - `quests_juperos.txt` 325: the fourth plate (7355) passes 7352, so `delitem` fails.
  - `kiel_hyre_quest.txt`: 4656 `.@KHSTitle$` (a married woman gets no title); 5369 mixed `&&`/`||` (the old
    lady keeps saying "hurry" after the quest).
  - `Kafra_Teleportation_Services.txt` 164: Veins' "Thor Volcano East Field" goes to `ra_fild04`; Rachel's
    entry of the same name goes to `ve_fild04` with the same coordinates.
  - `kvm02.txt`: 42 warp at y=21 (the other rooms use 211); 81 `OnDisable` disables room 3's NPC.
  - `kvm_item_pay.txt` 290: weapon purchases also print "reduced by 0 points".
  - `juno_monster_society.txt`: 1100 and 1499 test another examiner's quests for the quest marker.
  - `InfiniteSpace.txt` 121: the party name is stored in an integer variable, so the announcement lacks it.
  - `guides_juno.txt` 81: Juphero Plaza navigates to 115,57; the map mark is at 115,157.
- **Content bugs from wave 8: fixed 2026-12-18** (commit e34b114, approved by the user). Checked by a clean map
  server load only.
  - `quests_louyang.txt`: the Poison King quest changed to nonexistent quest 11802 (now 11082).
  - `monk.txt`: "Yes" could not quit the mushroom test, and a recitation menu listed one line twice.
    `quests_malaya.txt`: Imelda's extra errand could not be accepted, the flower check let Beautiful Flowers be
    missing, and the third Lost Child spot was never used. The first two were `switch(select(...) == N)` without a
    `case`: the body always runs. `academy.txt` had one more (Lumin at the Arena board, "Where's the treasure?"),
    fixed in 504b67d; a search of `npc/` (not `pre-re`) finds no others on one line.
  - `quests_malangdo.txt`: Paa's rolls 12 and 13 set no quest, and three cats asked for 25 Milk (30 is needed).
    `MalangdoCulvert.txt`: `OnClear` cleared only the last hole.
  - `mjolnir_seal.txt`: `god_mjo_10` and two variables without `.@` (Sudri). `monster_race.txt`: Staff offered the
    Book list. `mercenary_rent.txt`: the Base Level 90 cap never applied.
  - Display only: Lost Farm party name, the win counts in `lvl4_weapon_quest.txt`, a map mark in
    `guides_malangdo.txt`, and three speaker lines.
- **"Swordsman" and "Wootan" everywhere (user's decision, 2026-12-18).** 369 lines in `npc/` (not `pre-re`),
  including NPC headers ("Wootan Chief", "Swordsman Trainer", "Magic Swordsman#tnm01") and the script references
  to them, and 11 item names in `db/re/item_db_*.yml`. Client item names were rebuilt and installed (backup
  `translation_kit/out/itemInfo_true.before_swordsman.lub`); 7 of the 11 exist in the client. The map server load
  was clean. The `quest_db` titles followed on 2026-12-20.
  - **Client text: done the same day.** Job name, messages, map names, quest text, item descriptions, tips and
    books, in `System/` and `new.grf`. Details and backups: the client's `SystemEN/HANDOFF.md`. Not yet checked in
    game.
  - **The client's navigation search (NPC, monster, map names) is still Korean**, in `data.grf`'s
    `navi_*_krpri.lub`. `SystemEN/Navi_Data.lub` is never loaded. Relevant to the quest guidance milestone.
- **No equipment breakage (user's decision, 2026-12-18).** A failed refine, enchant, slot or reset uses up the
  materials and zeny, and the equipment stays as it was. Checked by a clean build and map server load only;
  nothing was tried in game.
  - Source: `METALING_NO_REFINE_BREAK` in `src/custom/defines_post.hpp` covers the refine window, the grade
    window, the Whitesmith's Upgrade Weapon and the script command `failedrefitem`.
  - Scripts: the enchant, slot and reset NPCs take the item only on success (`// metaling:` comments), and
    their warnings were reworded. New or updated upstream enchant NPCs need the same treatment: look for
    `delequip` or `delitem` before a random roll.
  - Card separation: a card that fails stays in the equipment. Dicastes: "reset" returns a clean item. Infinite
    Space: the reset now really fails 30% of the time (a misspelled variable meant it never did).
  - Follow-up (user's decision, same day): a failed enchant **only** costs materials, and HD ores never lower the
    refine level. `METALING_NO_HD_DOWNGRADE` (status.cpp) covers HD ores in the refine window; `hd_refiner.txt`
    and `shadow_refiner.txt` match it. Mora, Verus and Nightmare Biolab no longer lower or wipe earlier
    enchants, the Devil Enchant Master (`enchan_upg.txt`) no longer lowers the refine level, and the Malangdo
    costume enchanters keep the old enchant. The Eclage Slot Expert (`coin_exchange.txt`) and the Veggie
    Enchanter (`PoringVillage.txt`) were missed at first and no longer destroy the item.
  - Still lowers the refine level on failure: normal ores from +11 (3 levels, 80% of failures), and level 5
    weapons from +7 to +10 (normal ore 3 levels, enriched ore 1). The Blacksmith Blessing is only useful there.
  - Ore comparison: up to +10, HD and normal ores have the same success rate and HD often costs more, so enriched
    ore is the better choice. HD ores pay off from +11.
  - `hd_refiner.txt`'s Basta and Mighty Hammer are unloaded while `feature.refineui` is on.
  - Combat breakage (Acid Terror, Meltdown...) was already repairable and was not touched.
  - Not changed, because they are not loaded: `RWC_2012.txt`, `eden_iro.txt`, `card_remover.txt`.
  - The client's own refine window texts were not checked; they may still mention destruction.
- **Content bugs from wave 9: fixed 2026-12-19** (approved by the user). Checked by a clean map server load only. Line
  numbers are from commit 925582d. Where the text and the code disagreed on an amount (Sharp Branches, Red Gemstones, the
  Rogue agent's list), the text was changed to what the code takes. The Old Pharmacist's "do you have any zeny" checks
  now use the real fee too.
  - `quests_moscovia.txt`: 3850 `mos_swan == 11 && mos_swan == 12` should be `||`. 5215 `.locker` should be
    `.@locker`. 6193-6223 the Magic Gourd Bottle search says "It has to be in here somewhere!" and then quits (a
    `continue` is missing). 8236 the reminder asks for 50 Sharp Branches; the first request and the check use 25.
  - `quests_nameless.txt`: 6311 `< 22 && > 24` should be `||`. 7384 Coin Shake costs 500 zeny but needs 501. 7416
    `number_right`/`number_false` lack `.@`. 3912 and 4145 Dorian asks for 10 Red Gemstones but checks and takes 5.
    11932-11936, 11978-11982, 12091-12095 and 12152-12156 the Rogue agent lists 1 of each item, but the check wants 1
    Fabric, 3 Golden Hair, 2 Little Evil Horns, 3 Horseshoes and 2 Jack o' Pumpkins.
  - `partyrelay.txt` 2224 and 2248: Bafhail checks for 10 Piano Keys (7184) but asks for and takes Wooden Hearts (7189).
  - `okolnir.txt`: 1968-1971 no `break`, so all four Bloody Hunter groups spawn at the last position. 2241 `.@t$` is
    never set in the timer, so the winners are not warped out.
  - `old_pharmacist.txt`: 237 choosing an amount charges for the maximum. 57 the Red Potion costs 3 zeny, the text says
    2. 83 and 109 check 3 zeny per Orange Potion but charge 5.
  - `obb_quest.txt` 999 `.@remrem` should be `.@rem`. `MorseCave.txt` 488 `.@ankou_4` lacks `$`.
  - Display or GM only: `NightmarishJitterbug.txt` 721 (bubble says "man", dialog "woman") and 3104 (wrong Ferre
    speaks); `OldGlastHeim_merchants.txt` 514 speaker tag; `partyrelay.txt` 1959-1960 "Understood?" twice;
    `quests_mora.txt` 1459 `ep4_1_bs` in a GM menu.
- **Content bugs from wave 10: fixed 2026-12-19** (approved by the user). Checked by a clean map server load only. Line
  numbers are from commit 87fa396. The Rock Ridge Job EXP is now 90600 (the user agreed to the guess), Mr. Smith asks for the
  5 Raccoon Leaves he takes, and `quests_nameless.txt` 7652 had the same wrong "Odd"/"Even" text as 7413.
- **Item names 13078 and 6803** (user's decision, 2026-12-19): "Mikatsuki" (was Mikacheuki; also in `enchan_ko.txt`) and
  "Shard Of Gigantes" (was "Fragments Of Gigan"), fixed in the item DB. Client item names were rebuilt and installed
  (backup `translation_kit/out/itemInfo_true.before_wave10b.lub`).
  - `SkyFortress.txt` 1233 and 1305: `mobcount` looks at `'sthd_map$`, but the Cursed Knight and the Wind Ghost are on
    `'sthc_map$`, so "Fell down..." is announced 2 seconds after they appear.
  - `rune_knight.txt` 895: with more than 20 rune stones, Renoa passes the player without `changequest 3214,3215`, so the
    next quest change (479) fails and the quest log stays stuck. Drop the `== 20` condition.
  - `quests_rockridge.txt` 3774: `getexp 95630,4_M_CACTUSMAN20` gives a sprite number as Job EXP. The other three give
    about 95-106% of the Base EXP (95970/90930, 76280/80770, 50800/47160), so the right number is a guess (about 90600).
  - `rogue.txt`: 627 and 746 ask for 10 Raccoon Leaf, the check and `delitem` use 5. 1720 `killmonster` has `OnMyMObDead`
    (case-sensitive), so room 3's Zombies are never cleared.
  - `okolnir.txt` 720: the one-hour timeout warps players to their own Okolnir map instead of their castle (same cause as
    the wave 9 fix).
  - Checks that can never be true (`countitem(...) < 0`, should be `< 1`), so the "you don't have it" line never shows:
    `npc/re/quests/skills/merchant_skills.txt` 109 (Cute Cart Remodel Coupon), `quests_prontera.txt` 946 (Karlomoff's Report).
  - `sage.txt` 1788: the third monster study sets quest 2054 instead of 2055.
  - `npc/merchants/quivers.txt` 103 and 133: having exactly the price is not enough. `SealedShrine.txt` 886 and 897: the
    torches give an 11th Essence of Fire (10 are needed).
  - `old_pharmacist.txt` 60-68: the Orange Potion maximum ignores the smaller herb stack, so "as many as I can" refuses.
  - Display only: `shadow_refiner.txt` 55 says 20,000 zeny (the fee is 200,000); `sleipnir_seal.txt` 1352 shows `.@input`
    instead of `.@input$`; `quests_rachel.txt` 5849 tags Zhed's line with the player's name; `quests_nameless.txt` 7413
    always says "Even"; `guides_payon.txt` 251 has a stray comma in the navigation target.
  - Claimed by an agent, but fine: `OnTouch_` in `warps/cities/prontera.txt` is a valid label; Rock Ridge's two shops share
    one door.
- **Item 516 is "Sweet Potato"** (was "Potato"; user's decision, 2026-12-19), fixed in the item DB and in `aldebaran.txt`.
  Client item names were rebuilt and installed (backup `translation_kit/out/itemInfo_true.before_516.lub`). The shop NPC
  "Potato Merchant" keeps its name.
- **Content bugs from wave 11: fixed 2026-12-19** (approved by the user). Checked by a clean map server load only. Line
  numbers are from commit 3fbd565. The Sign's EXP is 1000 (pre-renewal 10000), as the user agreed. Wolfchev's pressure
  warning now opens one valve: closing any valve stops the shared timer, so several open at once made no sense.
  - `supernovice_ex.txt` 662: `EX_SUPNOV_Q_` should be `EXSUPNOV_Q_`. Giving Nudor all your money with 300,001 to 1,000,000
    zeny sets no reward tier.
  - `wanderer.txt`: 898 `&&` should be `||`, so the job, Base Level 99 and Job Level 50 check never stops anyone. 378 "Use
    Dazzler" checks `DC_UGLYDANCE` (Hip Shaker) instead of `DC_SCREAM`.
  - `WolfchevLaboratory.txt`: 1089-1093 no `break`, so "Clockwise" on the left valve also counts as the other direction.
    1353-1372 no `break`s, so one pressure warning opens every valve from the rolled number up to 6 (probably meant to be one).
  - `tierra_enter.txt` 255: the Croix officer of the first battleground counts players on `bat_a02`, not `bat_a01`.
    `tierra01.txt` and `tierra02.txt` 313-315: Croix guardians use the Guillaume NPC's event, so they stay when Guillaume
    takes the flag back.
  - `cities/yuno.txt` 169-184: Le Morpheus has the herbs swapped. Red should show the truth, Blue should make you forget.
  - `quests_veins.txt`: 1092 repeats `que_sch < 19` (should be `< 26`), so Jesse never says the prisoner escaped. 6588 enables
    Colonel Vito #1 instead of #2.
  - `the_sign_quest.txt` 9762 and 12450: `!= 124 || != 125 || != 126` is always true (should be `&&`), so the quest owner
    with one Witch's Medal left is treated as a helper. 4738 and 4744: levels 70-79 get more EXP (1900) than 80-89 (1200) or
    90+ (1700); the sister branch gives 1000, so 1000 is the likely value, but a guess.
  - `turbo_track.txt`: 414 Master#n16 is on `turbo_n_8`, not `turbo_n_16`. 4486 "6 AP -> 3 TTP" pays 2, and 4573-4575 always say
    2 points for 1. 2558 `hour_start`/`hour_end` lack `.@` (races over midnight). 2415 `OnTimer30000` lacks `end;`. 2565
    looked like dead code, but it catches a negative race time, so it was left.
  - `quests_umbala.txt` 787, 791 and 795: `input_want` should be `.@input` (the amount shows as 0).
  - Display only: `swordman_skills.txt` 227 lacks a `break` (Leon says the line twice); `guides_umbala.txt` 74 marks 221,176, the
    Bungee Jump is at 140,197; `TempleOfDemonGod.txt` 392 always says Shnaim's soul (also for Ahat) and 64-66 use unset variables.
  - Not changed, maybe deliberate: `tu_thief01.txt` 350 asks for 10 Feather of Birds but never takes them.
- **Parked in wave 11:**
  - Garbled or cut off: `the_sign_quest.txt` 291-292 "Once / know right away", 6758 "waiting for my order and they" and
    8486-8488; `TempleOfDemonGod.txt` 153-155. Raw Korean bytes at `ThorGunsuBase.txt` 295.
  - `the_sign_quest.txt` 9801: at step 90 Kirkena checks Serin's Gold Ring (2642) but talks about a spell book. Unclear.
  - Story words kept: "Witch's spell books" (7304 is "Witch's Spell Scroll"), "pyrometer" (7704 is "Broken Thermometer"),
    "Kafra's Paychecks" and "Small Wooden Boxes" (WoE TE mission titles, same in `quest_db`).
  - Hidden white text was left: "kamenriderblack" (`tu_magician01.txt` 591) and "cobo" (The Sign).
- **Parked in wave 10:**
  - Garbled or cut off: `rune_knight.txt` 214 "....1.S..." and 1309 "it's the magical power made with".
  - `refine.txt` 73 "Ringgel" and 350 "Linggell" are the same anvil maker, one use each.
  - `quests_rachel.txt` speaker tag "[Urstialla]" vs header "Sincere Follower Urstia": left as a longer form.
  - Rune names in `rune_knight.txt` (Hagalas, Verkana, Rhydo, Urj...) differ from the rune stones in the DB (Hagalaz,
    Berkana, Raido, Uruz...). Left: the dialog names the runes, not the items.
  - Items 12575/12576 "Arrow Of Elf Cntr" and "Hunting Arrow Cntr" are shortened DB names; the NPC says "An Elven Quiver" and
    "A Hunting Quiver".
  - `sage.txt` quiz: "Naffleheim" and "Iggdrassil" are wrong answers on purpose.
- **Parked in wave 9:**
  - Garbled or cut off: `quests_nameless.txt` 11157 and 11239 "adventurer, but that sounds" (the start is missing);
    `quests_moscovia.txt` 819 and 825 "Let's ready to leave hurry up", 1696-1697, 2229 and 2260, 2591;
    `quests_mora.txt` 3409-3410; `quests_morocc.txt` 4164 "but he was actually perfect" (probably "wasn't");
    `OsOccupation.txt` 111 and 170; `nightmare_biolab.txt` 1030.
  - Names: "Diamond of Destruction" stays in the story, but the hand-in menu says "Diamond of Ruin" (item 7723).
    "Koshei, the Immortal" vs mob 1890 "The Immortal Koshei": left, the whole quest uses the first form.
    "Fuuma" stays as the Ninja clan's name; the shurikens are "Huuma" like the items.
  - Unclear script lines, not in the bug list: `niflheim.txt` 247-248 checks `morison_meat` but sets `morrison_meat`;
    `quests_mora.txt` 4931-4934 gives a level 99 character no EXP; `quests_mora.txt` 2304 takes 5 clues without an effect.
- **Parked in wave 8:**
  - Garbled: `quests_malangdo.txt` 1561-1562 "only the harvest of fussy"; `monster_race.txt` 2244-2245 (Ei'felle,
    "physical development."); `lvl4_weapon_quest.txt` 1964-1965. Raw CP949 bytes at `quests_malangdo.txt` 813 and
    the "Tip !!" lines near 9645 and 9691.
  - "Meoneonuncle" (`cities/malaya.txt`) may be the Manananggal. "Dragon Teeth" (`magic_books.txt` 677) is item
    7266 "Denture from Dragon Mask". Both left.
  - Bakonawa Lake spawns mob 2328 (DB "Drum") as "Caldron".
- **Parked in wave 7:**
  - Garbled or cut off: `quests_lighthalzen.txt` 486-488 (the start of Fishbone's sentence is missing),
    927-929 "you find a key / Key inside the box. You / to keep this Yellow Key" and 4908 "your brother's
    @lhz_ghost"; `juno_monster_society.txt` 532 "WKi, you can purchase", 717 "BNP" and 764 "INPU"; raw Korean
    bytes at `juno_monster_society.txt` 3744.
  - "Mrs. Crank" (`kiel_hyre_quest.txt` 1036) may be Mrs. Lecollane. "Condensed Magic Spell Scrolls" (4460) is
    "Condensed Memory Scroll" elsewhere. Both left.
  - Lasagna: captain "Tomei-Tomas" / "Tomatomas" / "Thomas" has no NPC header to settle it. "Kaluna" milk
    (NPC talk and the title of quest 14567) vs item 22984 "Kahluna Milk": only the item mentions were changed.
  - Mob 3011 "Corrupt Baby Desert Wol" is cut off by the 23-character mob name limit, not misspelled.
  - "Free Ticket for Airship" / "Free Airship Ticket" in `airports/yuno.txt` and `airports/rachel.txt`,
    "Malang Sp Can" in `Zonda_Teleportation_Services.txt` and "Marvelous Medal" in `poring_war.txt` still need
    the DB names (files not proofread yet).
- **Parked in wave 6:**
  - Garbled or cut off: `quests_illusion_dungeons.txt` 5132 "Berome", 8204, 8216, 10452; `eye_of_hellion.txt`
    905 and 2171; `quests_hugel.txt` 9390 "I'm so not get involved"; `genetic.txt` 272; `god_se_festival.txt`
    448; `garden_of_time.txt` "[Access information information]".
  - "Professor Serena" (`gunslinger_quests.txt` 482, 488) may be Lady Celena. Left as written.
  - "Neon Mushroom" (`quests_illusion_dungeons.txt`) is mob 3755, plain "Black Mushroom" in the DB. Left.
  - "Commemorative Coins" (`gld_mission_exchange.txt`) is item 6615 "Siege Guild Coin". Kept as a story term.
  - `fortune.txt` future card 67 shows the Hode picture, but its text is about the bull (Minorous).
  - The Dimension Prison NPCs in `garden_of_time.txt` are unfinished upstream: they do nothing when clicked.
- **Parked in wave 5:**
  - Garbled or cut off: `quests_ein.txt` 4271 "How dare you treat"; `eden_111_120.txt` 120 "it is good
    you have ed,"; `quests_exp_175.txt` 20 (raw Korean bytes after "destined opponent-").
  - Untranslated Korean: `enchan_sage_legacy_17_2.txt` "Child Manager" header and speaker tags (225-261).
  - "Bewler" (`eden_121_130.txt` 438, 459) is no mob name: both dragons are "Ferus" (1714, 1717).
  - Scaraba names in `eden_131_140.txt` ("Uni-Horn", "Horn", "Rake Horn") vs DB "One-Horned",
    "Two-Horned", "Rake" (2083-2086). Left as written, as on the signposts.
  - `quests_dicastes.txt` 1048 on: the document list uses its own story names ("Frog Eggs" for Spawn).
  - "Freyja" is still used in `AirshipAssault.txt` and `VillaofHighPriest.txt` (precedent: Freya).
- **Parked in wave 4:**
  - "Gefenia" is still used in files not proofread yet ("Geffenia" is the majority, 52 vs 12).
  - `books.txt` "Baby Thief Bug" / "Thief Bug Baby" (mob 1051 is just "Thief Bug"): kept, because the
    text tells it apart from the adult.
  - `DevilTower.txt` spawns mobs 2939-2941 "Evil Shadow" as "Demonic Shade" and 2942 "Evil Fanatics" as
    "Evil Believer"; no dialog names them. Left alone.
  - `coin_exchange.txt`: the fish boxes now use the box names, but the DB calls the weapon in the
    "Spotty Eel Box" (16751/16752) "Zebra Eel" (18108).
  - Awkward machine translation in `CharlestonCrisis.txt` 42-60 and 2006-2027, `DeepForest.txt` 226
    and `DevilTower.txt` 523 and 595.
- **Content bug not fixed, needs a guess:**
  - `academy.txt` 6880/6885: "Happening" gives Thief two points and neither answer gives Archer any.
    Probably one was meant for Archer, but that is a guess.
- **Checked and left as written:** `quests_eclage` 6096 vs 6102 (15 vs 13 bottles) is the story: the
  thief drank two. `quests_13_1` 1812 spawns mob 1851 "Mobster" (an event mob) as "Allied Soldier" on
  purpose; the Head of the Alliance sends his soldiers.

# Step 1: names

## State as of 2026-12-15
- Branch `metaling` holds the server customizations, `CLAUDE.md` and this file on top of upstream
  `master` (1c33058). The server builds and runs (packetver 20260219) and the client logs in.
- Account `blablagiggles` / `password` (account id 2000001, group 99 = Admin) exists for testing.
- **Item and skill names: done, on the client side.** The user's rule is that rAthena's names take
  precedence, so the client was changed. The server item DB was not touched. `skill_db.yml` got 23
  in-place fixes for names that were placeholders or misspelled (below).

## Item names: what was done
- Client game folder `translation_kit/` (not a git repo):
  - `gen_rathena_names.py` reads `db/re/item_db_*.yml` here and writes `forced/itemInfo_true.lua`.
  - `build.lua` applies that file after the ROenglishRE merge (`FORCE=`); `rebuild.sh` hooks it up.
  - The rebuilt `itemInfo_true.lub` is installed in `System/`. Details and checks are in the client's
    `SystemEN/HANDOFF.md`.
- Result, out of 29,356 server items:

  | Result | Count |
  |---|---|
  | Same name before | 14,718 |
  | Client changed to the rAthena name | 10,745 |
  | Kept the client name (rAthena's is cut off) | 44 |
  | Server item not in the client | 3,849 |

  2,077 client items aren't in rAthena's item DB at all.
- Old → new client names: `translation_kit/out/rathena_names_changes.tsv`. The server names didn't
  change, so NPC dialog (milestone step 2) should match the item DB `Name:`, and the client now shows
  the same names.

## Open
- **44 server names cut off at 49 characters** (`ITEM_NAME_LENGTH` 50), listed with the client's
  full name in `translation_kit/out/rathena_names_skipped.tsv`. Most are Nyangvine Stone Box
  packages, e.g. 200216 `Nyangdarae Costume Mileage Package III (Stone Box`. **Parked by the user
  (2026-12-14): leave them for now.** The client keeps its full names for these. If they're picked up
  later: give them a shorter complete name in place in `db/re/item_db_*.yml` (with a `# metaling:`
  comment), then rerun `tools/metaling/client_kit/build_all.sh` and install.
- **rAthena names that are only guesses:** 1,182 server names carry `# !todo check english name`.
  The client shows them as they are (e.g. 1002682 "Namungit", where ROenglishRE had
  "Feather Remains"). Worth a pass with the user later.
- **In-game check:** `@item <name>` / `@iteminfo <id>` against the client tooltip, e.g. 1133
  Fireblend, 1198 Cutlass, 1257 Katar of Quaking.
- **In-game check for skills:** skill window and tooltip, e.g. 228 Prepare Potion (Alchemist),
  318 Unbarring Octave (Bard), 405 Fiber Lock (Professor).

## Skill names: what was done
- Server, commit a931f4e: 18 mercenary `Description`s with underscores (`Magnum_Break` → `Magnum Break`)
  and 4 Soul Link skills that held their AegisName (`SL_DEATHKNIGHT` → `Spirit of the Death Knight`,
  following rAthena's other "Spirit of the ..." names). Also `Spirit of the Assasin` → `Assassin`.
  Each line has a `# metaling: upstream has "..."` comment. `NPC_RELIEVE_ON/OFF` keep their
  AegisName descriptions: they are monster skills the client never shows.
- Client: `translation_kit/gen_rathena_skills.py` takes ROenglishRE's original skill files (kept in
  `translation_kit/grf_src/skillinfoz/`), swaps in rAthena's names, and the result is patched into
  `new.grf`. Of 1,635 rAthena skills: 974 already matched; 480 skill-window names and 424 tooltip
  titles changed (`translation_kit/out/rathena_skills_changes.tsv`). 164 are monster or hidden skills
  missing from the client's skill list. Details are in the client's `SystemEN/HANDOFF.md`.
- Most of the changes swap ROenglishRE's literal kRO names for rAthena's iRO names (Pharmacy →
  Prepare Potion, Spider Web → Fiber Lock). NPC dialog that names skills should use the rAthena names
  (milestone step 2).
