# Handoff: names (milestone step 1)

Read `CLAUDE.md` first: it covers branches, where changes go, Docker, and the client folder.

## State as of 2026-12-14
- Branch `metaling` holds the server customizations, `CLAUDE.md` and this file on top of upstream
  `master` (1c33058). The server builds and runs (packetver 20260219) and the client logs in.
- Account `blablagiggles` / `password` (account id 2000001, group 99 = Admin) exists for testing.
- **Item names: done, on the client side.** The user's rule is that rAthena's names take precedence,
  so the client was changed and the server item DB was not touched.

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
- **Skill names:** not started. They live in the client's GRFs (`new.grf`, then `data.grf`,
  `data\luafiles514\lua files\skillinfoz\...`) and haven't been extracted. The same rule applies:
  rAthena's `db/re/skill_db.yml` names win, and the client is changed to match.
