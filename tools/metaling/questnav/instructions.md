# Instructions for quest guidance agents (milestone step 4)

You review one or more **guide files** (`tools/metaling/questnav/guides/<region>.tsv`). Each file becomes lines in the
game client's quest window that tell the player where to go next, for example:

    Talk to: [Imelda] in the north of Port Malaya
    Salt Bags: [Sand Trap 1], [Sand Trap 2], [Sand Trap 3] on the north-west beach of Port Malaya
    Report to: [Master of Hunting] in the south-east of Port Malaya
    Requires: Base Level 130 and a party.
    Note: Each Unknown Trace gives one sample and is back 20 seconds later.

The brackets are clickable links that start the client's navigation to the map and cell in the row. A tool drafted
your file from the scripts; your job is to make every row right, by reading the scripts.

## What you may change
- **Only your assigned guide file(s)** and your report file (below). Never edit scripts, databases, other guides or
  anything outside the repo. Don't run docker, the build, `draft.py` or `gen_client.py` without `--check`.
- Edit the TSV with a small Python script (tabs are easy to break by hand). Keep the header and column order. Save after
  each quest you finish, so nothing is lost if you stop.

## The columns
`quest action label map x y area text kind client title summary description npc invisible evidence`
- `action`: `link` (a link line), `req` (a "Requires:" line, text in `text`), `note` (a "Note:" line, text in `text`),
  `skip` (nothing), `review` (undecided: only with an entry in your report saying why).
- `label`: link text. The NPC's display name as players see it over the NPC, or a short plain name for an unnamed or
  invisible target ("Trap spot", "Engraved Rock", "Diner entrance"). No `[ ] < >`.
- `map x y`: the link target, a placed NPC from the scripts or a walkable cell you have a reason for.
- `area`: where it is in words, shown after the link: "in the north of Port Malaya", "in the inn of Port Malaya",
  "on the Perry Ship, boarded at the south-east port of Port Malaya". The draft fills in a compass direction; improve
  it where a room, building, floor or entrance says more ("indoors (Inside of Malaya)" is never good enough).
- `text`: for link rows the verb, which becomes the line head: `Talk to`, `Report to`, `Deliver to`, `Search`,
  `Way in`, `Enter`, `Follow`, `Board the ship with`, or a material name ("Salt Bags"). Link rows of one quest with the
  same verb share a line, in the order the verbs first appear in the file. So put rows in the order the player
  goes: where to get things first, the hand-in last.
- `evidence`: `file:line` in the scripts that backs the row. **Required for every row you add, and for every change to
  map, x, y, label or action.** A verb or area change needs it when it comes from the script rather than the quest
  text.
- `kind client title summary description npc invisible` are for you to read: `description` and `summary` are the quest
  window text the player already sees, `npc` is the script's NPC name, `invisible` = Y for an invisible sprite.

## How to review a quest
For each quest ID, find where the scripts set it (`setquest`, `changequest A,B`) and where they end it
(`changequest`, `completequest`, `erasequest`), and read the NPC code around both. Then:
1. **The draft links the NPC that ends the step.** That is where the step is handed in, not always where the work
   happens. If the player must collect, hunt, search or go somewhere first, add rows for those places and make the ender
   "Report to" or "Deliver to".
2. **Objects to find** (invisible sprites 111, 139, 844 or `HIDDEN_NPC`, `CLEAR_NPC`, `HIDDEN_WARP_NPC`): link them like
   NPCs (the user's decision; maps are large and noisy). Give them a plain label and a precise `area`. Mark
   `invisible` Y. If one gives one item per click, respawns, or only some of several hold the item, add a `note`.
3. **Several spots** (duplicates of one NPC, an NPC that rotates between places): link each, labeled "Sand Trap 1",
   "Sand Trap 2"..., put the `area` on the last one only, and add a `note` if they rotate or are random.
4. **Rooms you can't walk into**: if an NPC warps the player into a room (`warp "map",x,y;` in another NPC), add a
   `Way in` row for that NPC before the rows inside, or link the NPC that takes them there (`Follow`). If a door is a
   hidden spot that only opens during a quest, link the spot (`Enter`).
5. **Steps that start somewhere else** than where they end (another map, a ship, a dungeon): add the way there if the
   map has no walking route (a boarding NPC, a warper, an instance entrance).
6. **Instances**: link the NPC that creates or enters the instance (`Enter ... with`), and add a `req` row for its
   level and party checks (`BaseLevel`, `getcharid(1)`).
7. **Weight in scripts is in tenths:** `MaxWeight - Weight < 15000` means 1,500 free weight as the player sees it.
   **Requirements the player isn't told before failing** (level, party, job, weapon, item): add a `req` row. A gate that
   the NPC explains before the quest is accepted doesn't need one, unless the quest log leads the player into it.
8. **Skip**: cooldown/timer quests, quests the client already links (`client` = linked), and "done" markers (a quest
   set to remember one of several deliveries).
9. **Duplicated maps** for parallel instances (`iz_ac01_a`.. `_d`, `1@...`): keep the main map's NPC only.
10. **Never link GM rooms** (`sec_in02`, `sec_pri`) or admin NPCs.
11. **Shared quests**: if a step ends at two NPCs for two kinds of players (Doram vs human), keep both and say who
    in `area`.
12. Ask yourself whether each line would help a player who is lost. Don't add lines that repeat what the line above
    says.

## Check your work
Run `tools/metaling/.venv/bin/python -I tools/metaling/questnav/gen_client.py --validate <your guide file>` from the repo root. It must report
no problems except the `review` rows you listed in your report. It also prints every quest's lines as the player will
read them: read them all once, as a player would. A link to a walkable cell with no NPC within 5 cells is listed as a
note; that is fine for search spots and walk-in triggers, but check the others.

## The report
Write `tools/metaling/questnav/work/reports/<batch>.md` (create the folder if needed), with these sections:
- **Sparkle candidates**: invisible objects the player must click (not walk-in triggers) with no
  `OnTouch` + `specialeffect` yet. For each: the header line (`file:line`), the variable or quest check that means
  "this step is active", and the touch size you suggest. Don't edit the script.
- **Review rows**: each row you left as `review`, and the question.
- **Script bugs**: code that looks wrong (a quest that can never be set, a wrong ID). Give `file:line` and why. Be sure:
  check the code before reporting.
- **Client text**: quest descriptions that send the player to the wrong place or the wrong NPC. Don't change them.
- **Summary**: quests reviewed, rows added, rows changed, rows skipped.

## Things that went wrong before (learn from them)
- Adding a "board the ship" line to steps that start on board: check where each step is **set** before adding a way
  there.
- The ender of "collect 10 samples" was the NPC you report to; the samples came from 7 invisible traces elsewhere.
- A quest marker ("Delivered to Pedro!") got six links. Markers get `skip`.
- An admin NPC in the GM room was a draft target. Drop such rows.
- A note named an item by its description ("Luxurious Dishes"); the server item is "High-Class Dish". Write item and
  monster names as `db/re/item_db_*.yml` and `mob_db.yml` have them (`Name`).
- "Defeat: [Zeith]" for an NPC frozen in ice that the player frees by attacking a monster copy. Say what the player does.
- "Removed at the 04:00 reset": `TimeLimit: 4h` (no `+`) is a time of day when the quest expires; say that instead.
- A hunt note named no hunting ground because the monster has no field spawn: grep `npc/` for its ID (`monster` lines in
  instance scripts) before giving up.
- Links to maps the client navigation doesn't know (`--validate` lists them) become plain text. Make their `area` say how
  to get there, and add a `Way in` row for the NPC that warps the player in.
- **Many `review` rows say "no NPC ends this step"** because the script uses a variable for the quest ID
  (`setquest .@quest`, `completequest 11100 + .@i`). Trace the variable (arrays, `callfunc` arguments, `switch` blocks) to the
  NPC. Daily hunts and collections usually end at the NPC that gave them.
- Rows drafted as `skip` need only a glance: they are cooldowns, already linked, or guided in another file.
- **Drop chances:** this server multiplies item drops by 100 (`item_rate_*: 10000`), so a `mob_db` `Rate: 50` is 50%, and
  5 is 5%. Name the monster with the best chance, and don't call a drop rare from the database number alone.
  `quest_db` `Drops` rates are not multiplied.
- An `area` like "in Thor Volcano Dungeon" for a side map behind a portal sends the player wandering; name the portal and
  its floor. Don't write "of Inside X" (a map name); write "in the east of X".
- "Nothing gives item 6713, so the temple can't be passed" was wrong: `quest_db` `Drops` hand out quest items by
  `AegisName` while the quest is active. Before reporting an item as impossible to get, grep `db/re/` and `npc/` for its
  `AegisName` too, not only its ID.
