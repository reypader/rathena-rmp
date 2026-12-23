# Quest guidance (milestone step 4)

Adds guidance to the client quest window: links to the NPC or object where a step is done, where it is in words, and
requirements or tips the player is not told elsewhere. Work goes region by region. Run everything from the repo root,
after `tools/metaling/proofread/mkref.py` (the tools read its `work/files.tsv` and `work/ref/maps.tsv`). Generated
files go in `work/` (gitignored). The `guides/` files are hand-reviewed and tracked.

| File | Purpose |
|---|---|
| `assess.py` | Survey: for every quest ID the scripts use, whether the client links it, and which NPC ends the step. |
| `hidden_objects.py` | Survey of invisible quest objects ("finding" quests), and which ones sparkle when approached. |
| `npcscan.py` | Shared scanner: NPC positions, step enders (through templates, duplicates and functions), map bounds. |
| `draft.py` | Drafts `guides/<region>.tsv` from the scripts of a region. The column meanings are in its docstring. |
| `items.py` | Adds `item` rows to one guide: what each step takes when it ends (`delitem`, `countitem`, Zeny), read from the scripts. `--dry-run` prints them. |
| `gen_client.py` | Turns every guide into the client kit's `tools/metaling/client_kit/forced/OngoingQuestInfoList*.lua` (the kit's `build_all.sh` runs it). `--validate FILE` checks one guide (link targets must be near an NPC or on a walkable cell) and prints its lines as players read them. |
| `link_fixes.tsv` | Wrong links in the client's own quest text: old target, new target, why. `gen_client.py` warns when an old link is gone. |
| `rewrites.tsv` | New title, summary and text for client entries that describe another quest (kRO reused the ID). A title starting with `[Standby]` marks a cooldown. Guide lines are added after the text as usual. |
| `new_quests.tsv` | Title, summary and text of our own client entries (IDs from 65000), for older quests that only use a variable. `gen_client.py` marks them `New`, and the kit's `build.lua` creates them. |
| `navi_maps.py` | Writes `navi_maps.txt` (committed): the 690 maps the client navigation knows, from `data.grf`. Links to other maps (most instances, `ecl_in04`...) are written as plain text. Rerun when `data.grf` changes. |
| `instructions.md` | The review agents' rules, column meanings and past mistakes. Every agent reads it first. |

## Rules (user's decisions, 2026-12-21)
- **Hidden objects are linked like NPCs.** Maps are large, cluttered and full of monsters. Every guide row also has an
  area in words, so `gen_client.py --no-hidden-links` can turn the hidden ones back into plain text.
- **Sparkle:** an invisible object the player has to click gets `specialeffect EF_LEVEL99_4` on touch while its quest
  step is active, as Thanatos Tower does (`// metaling:` comment; the header needs a touch area like `844,3,3,{`).
  Use `specialeffect EF_LEVEL99_4, SELF;` so only the player who comes close sees it. Walk-in triggers don't need one: the link leads onto them and they fire on contact.
- **Blocked cells:** the client can't navigate to a cell nobody can stand on. Write the NPC's own position in the guide;
  `gen_client.py` links the nearest walkable cell.
- **Maps the navigation doesn't know** (not in `navi_maps.txt`): their links become plain text, so the `area` must say
  how to get there. The official quest text never links into an instance either.
- **Requirements:** add a `req` row for anything that stops a step without warning (level, party, weapon). Gates that
  the NPC explains before a quest starts don't need one, unless the quest log leads the player there (Buwaya: 130).
  `note` rows hold tips such as respawn times or random chances.
- **Counters in the quest window** (user, 2026-12-23): `Targets` in `db/re/quest_db.yml` hold at most 3 objectives, kills and
  items together (`Item:`, see `doc/quest_db.txt`). Up to 3 in all: count every monster and every item of the `item` rows.
  More than 3 with monsters among them: count only the monsters. More than 3 items and no monsters: no counters. This
  rests on the quest window naming every item anyway (`Bring:` line or the quest's own text): check that it does.
  The counters are display only: `checkquest(<ID>,HUNTING)` ignores them. New or changed `item` rows need the same change in
  `quest_db.yml` by hand; nothing generates it.
- **Item requirements** (user, 2026-12-23): every step that takes items gets a `Bring:` line with item tooltip links
  and the counts the script takes (`Bring: 20 [Patrol Log], 10,000 zeny`), from `item` rows: `label` is
  `<item ID> <Name>` with the item DB's Name (or `zeny`), `text` the count. The quest's own text is left as it is, even
  where it calls the item something else. No rows where the text already links every item with `<ITEM>`. Items the
  NPC handed out itself stay listed (a reminder not to drop them) unless that is noise. Either/or choices and items
  that are only shown, not taken, get a `note`. A reviewer who drops an item row turns it into `skip`, so `items.py`
  doesn't add it again.

## A quest without a quest log (2026-12-23 on)
Older quests keep their progress in a character variable and never call `setquest`. `F_QuestLog`
(`npc/custom/metaling/quest_log.txt`) makes the quest window match the variable. Worked example: `eye_of_hellion`.
1. List every value the script sets, what the player does at each, and where. Values with the same task can share an ID;
   declined and finished states get none.
2. Take the next free IDs from 65000 up (leave none to kRO or iRO ranges). Add them to `db/re/quest_db.yml` (title only),
   `new_quests.tsv` and `guides/<quest>.tsv`.
3. Add the variable's steps to `F_QuestLog` and the variable to `OnInit` below it (login catch-up).
4. In the script, add `callfunc "F_QuestLog","<variable>";` after every change of the variable. Watch for `if` without
   braces. Add the sparkle to invisible click objects (with `end;` before the label: some scripts fall through).
5. Check that the script's values, the steps table, `quest_db`, `new_quests.tsv` and the guide agree; then
   `gen_client.py --validate`, restart the map server, build, check and install as in "One region".

## Item rows for one guide (by hand, 2026-12-23 on)
1. `tools/metaling/.venv/bin/python -I tools/metaling/questnav/items.py <guide>` and commit the draft, so the review shows
   as a diff. Rerunning adds nothing for quests that already have item rows.
2. Check every row against its `evidence` lines; settle `review` rows (variable items or counts, counts that differ
   between branches).
3. Look for steps the scan can't see: `items.py --unclaimed <guide>` lists the `delitem` lines of the guide's scripts
   that no row's evidence names. The scan also misses an NPC that takes the items one talk before the quest changes,
   or with only a `setquest`, and quest IDs from tables or variables (`setarray .@i[0],20,5046,...; changequest .@i[1],...`, `callsub
   L_Quest,12073`) and Zeny paid with a variable amount (`Zeny -= .@cost`); add those rows by hand. `delitem` far from any quest command is usually crafting or a shop.
4. `gen_client.py --validate guides/<guide>.tsv` and read every `Bring:` line, then build and install as in step 4 of
   "One region".

## One wave (agents, from wave 1 on)
1. Pick regions (script files) from `work/files.tsv` after `assess.py` (column `steps_no_link`). About 30-130 steps per
   agent; a big episode file can be one agent alone. `draft.py <region> <script>` for each; quests another guide
   already covers are drafted as `skip`. Commit the drafts, so each agent's work shows as a diff.
2. Spawn one agent per region (`general-purpose`, `model: sonnet`, background), with this prompt (fill in the names):

   > First read `<repo>/tools/metaling/questnav/instructions.md` and follow it exactly. Also read
   > `<repo>/tools/metaling/questnav/README.md` ("Rules"). For worked examples of finished guides, look at
   > `guides/malaya.tsv` and `guides/lasagna.tsv` (they predate the evidence column) and `guides/dewata.tsv` (has it).
   > Repo root: `<repo>` (run commands
   > from there). Batch name: `<wave>_<region>`. Your assignment: the guide file `tools/metaling/questnav/guides/<region>.tsv`,
   > drafted from `<script>`. Review every quest in it by reading the scripts (the quests may also be set or ended in other
   > files: grep `npc/` excluding pre-re). Edit only that guide file and your report
   > `tools/metaling/questnav/work/reports/<wave>_<region>.md`. Do not commit. Before you finish, run
   > `tools/metaling/.venv/bin/python -I tools/metaling/questnav/gen_client.py --validate tools/metaling/questnav/guides/<region>.tsv` and read every
   > line it prints as a player would. End with a short summary: quests reviewed, rows added, changed, skipped, review rows
   > left, and anything you were unsure about.

3. For each finished agent: read `--validate` output in full, and check its factual claims against the scripts
   (requirements, counts, conditions; wave 1 had one: a weight in tenths read as whole units). Settle `review` rows.
4. Apply the report's sparkle candidates yourself (see Rules; `SELF` target), restart the map server, check the log.
   Keep each file's encoding and line endings (some are not UTF-8: read and write them as bytes or latin-1).
5. Generate, rebuild, check and install (step 4 of "One region"). Record script bugs and client text problems from the
   reports in `HANDOFF.md` for the user; don't fix script logic without the user's go-ahead.

## One region (by hand)
1. `tools/metaling/.venv/bin/python -I tools/metaling/questnav/draft.py <region> <script> [...]`. It refuses to overwrite a guide.
2. Review every row against the script. `review` rows must be settled; `gen_client.py` refuses them. Things the draft
   can't know:
   - The ender is where the step **ends**. When the work happens elsewhere (collect, hunt, search), add rows for
     those places and change the ender's verb to "Report to" or "Deliver to". Order rows the way the player goes:
     links share a line per verb, in the order the verbs first appear.
   - Unnamed or invisible enders need a label ("Trap spot", "Engraved Rock").
   - "Done" marker quests (set when one of several deliveries is made) get `skip`.
   - NPCs that rotate between spots, or random successes, deserve a `note`.
   - GM test NPCs (`sec_in02`) are dropped by the draft.
3. Add the sparkle to the region's invisible click objects that lack it (`hidden_objects.py` lists them), restart the
   map server and check its log.
4. `tools/metaling/.venv/bin/python -I tools/metaling/questnav/gen_client.py --check`, then `tools/metaling/client_kit/build_all.sh` (it runs
   `gen_client.py` and rebuilds). Its last lines must list only `OngoingQuestInfoList_True.lub` and
   `OngoingQuestInfoList.lub` as differing. Run the kit's checks on both (`tools/metaling/client_kit/README.md`,
   "Checks before installing": string constants old vs new, nothing lost and every new one carries the guide color;
   `hangul.lua`), then `tools/metaling/.venv/bin/python -I tools/metaling/client_kit/install.py` while the client is closed.

## Pilot: Port Malaya (2026-12-21)
`guides/malaya.tsv`: 117 quests, 100 given guide lines. The review decisions are in the file itself.

Region 2, Lasagna (2026-12-21): `guides/lasagna.tsv`, 80 quests. Notes in `HANDOFF.md`.

Wave 1 (2026-12-21, 3 agents): `guides/dewata.tsv`, `louyang.tsv`, `brasilis.tsv`. Notes in `HANDOFF.md`.

Wave 2 (2026-12-22, 8 agents): `guides/ep16_1.tsv`, `eclage`, `ep16_2`, `illusion`, `dicastes`, `academy`, `eden`, `hugel`,
`mora`. Notes in `HANDOFF.md`.

Waves 3 and 4 (2026-12-22, 16 agents): `nameless`, `malangdo`, `rachel`, `veins`, `rockridge`, `ep13`, `ep15`,
`lighthalzen`, `misc`, `instances`, `ep14_18`, `eden_levels`, `old_towns`, `jobs_first_21`, `jobs_22`, `jobs_third`. That
covers every quest that had no link. Notes in `HANDOFF.md`.

Item requirements, wave 1 (2026-12-23, by hand): `Bring:` lines for `dewata` and `brasilis`. Waves left and notes in
`HANDOFF.md` ("Item requirements").
