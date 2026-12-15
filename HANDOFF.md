# Handoff: names (milestone step 1)

Read `CLAUDE.md` first: it covers branches, where changes go, Docker, and the client folder.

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
  comment), then rerun the generator and `rebuild.sh`.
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
