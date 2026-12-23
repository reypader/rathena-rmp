# Client kit: the English metaling client, built from this repo

Builds every change we make to the metaling client (the Korean `2026-02-19_Ragexe`): the English `System/*.lub` files
and the patched `new.grf`. Its inputs are this folder, the rAthena data in this repo (item and skill names, quest
guides), ROenglishRE's text at a pinned commit, and the client's own files. Nothing here is copied from the game by
hand, so a fresh client can be brought to the same state with three commands.

Until 2026-12-21 the kit lived in the game folder as `translation_kit/`, which is not in git (deleted after the move).
Its history is in the game folder's `SystemEN/HANDOFF.md`.

## From a fresh client
Needs bash, git, curl, gcc, make, python3 and iconv; works on Linux and macOS. `setup.sh` makes the venv
`tools/metaling/.venv` with the packages in `tools/metaling/requirements.txt`, and every Python command here runs in it.
```bash
cd tools/metaling/client_kit
cp client.conf.example client.conf   # set GAME to the game folder, and SERVER_ADDRESS
./setup.sh        # compilers, ROenglishRE, back up System/ and new.grf (before anything is installed)
./build_all.sh    # builds everything into out/ and compares it with the game
../.venv/bin/python -I install.py   # client closed: installs what differs, keeping the previous copies
```
`setup.sh` must run while `System/` and `new.grf` are still the client's own: it keeps them as `System_KR_backup/` and
`new.grf.orig` in the game folder, and every build starts from those. It refuses files this kit has built.

## After a change
Item or skill names (`db/re/item_db_*.yml`, `db/re/skill_db.yml`), quest guides (`tools/metaling/questnav/guides/`),
overrides or the kit itself: run `build_all.sh`. Its last step (`install.py --check`) lists which installed files would
change. Check them (below), then run `install.py` with the client closed. It saves the replaced `System/` files under
`out/installed_before/<time>/` and `new.grf` as `new.grf.bak-<time>` in the game folder.

## Checks before installing
Only the files you expect should differ. For each changed `.lub` (old = the game's, new = `out/`):
```bash
G=<game folder>; B=bin/lua
$B regress.lua $G/System/X.lub out/X.lub   # entries removed, strings back to Korean, rewordings
$B hangul.lua out/X.lub | iconv -f cp949 -t utf-8   # displayed strings still in Korean
$B runtest.lua out/X.lub                   # runs it against stub client functions
L() { bin/luac -l -l -p "$1" | sed -E 's/0x[0-9a-f]+//; s/<[^<>]*:([0-9]+,[0-9]+)>/<\1>/'; }   # listing without addresses, source names
diff <(L $G/System/X.lub) <(L out/X.lub)   # code and string constants: nothing lost, new strings as expected
```
Rune files need the prelude: `regress.lua OLD NEW $G/System_KR_backup/Rune/runesystemid.lub`. `hangul.lua` needs a file
name. `main()` listings must stay identical to the Korean file's.

## What it builds
**`System/` files** (`rebuild.sh`, run by `build_all.sh`). The client reads `System\` directly: not a GRF, not `SystemEN\`.

| ROenglishRE source (`cache/SystemEN/`) | `System/` target |
|---|---|
| `achievements.lub` | `achievement_list.lub` |
| `mapInfo.lub` | `mapInfo_true.lub` |
| `tipbox.lub`, `Towninfo.lub`, `spopup.lub`, `QuestClassificationInfo.lub` | same names |
| `OngoingQuests.lub` | `OngoingQuestInfoList_True.lub`, `OngoingQuestInfoList.lub` |
| `RecommendedQuests.lub`, `RecommendedQuests_basic.lub` | `RecommendedQuestInfoList_True.lub`, `RecommendedQuestInfoList.lub` |
| `LuaFiles514/itemInfo.lua` + `extra/itemnames.lua` | `itemInfo_true.lub` |
| `Rune/desc.lub`, `Rune/set_desc.lub` | `Rune/rune_desc.lub`, `Rune/runeset_desc.lub` |
| `MsgString.lua` (ours: the 38 `Setup.exe` tooltips) | `LuaFiles514/MsgString.lub` (Lua 5.1), `MsgString.lub` (Lua 5.0) |

`build.lua` merges each file: it starts from the Korean table (keys, numbers, coordinates, IDs), replaces Korean strings
with the English string at the same path, replaces string lists whole, matches table list entries by their numeric
fields, adds English-only items, quests, maps and achievements, then applies in order:
`overrides/<target>.lua` (hand fixes), `forced/<target>.lua` (generated) and the house spellings (Swordsman, Wootan).
It writes Lua source; `luac` compiles it. `funcs/<target>.lua` holds each file's `main()`, rewritten by hand to compile
to the same instructions as the Korean one.

**`new.grf`** (`grf_build.py`), from the downloaded `new.grf` every time:
1. `data\clientinfo.xml`: the login server address (`SERVER_ADDRESS`).
2. `data\msgstringtable.csv`: the keys in `msgstringtable_fill.tsv` (3 that are blank in the download, and
   the quest window's "Description" and "Monster" headings, now "Details" and "Goals"). The build stops if the download's text isn't the expected one.
3. `skillinfoz\skillinfolist.lub`, `skilldescript.lub`: rAthena's skill names (`gen_rathena_skills.py build`, from
   `grf_src/`, which `setup.sh` extracts from the download).
4. House spellings in every text file (`gen_spelling_grf.py`). Names after `_` and upper-case IDs are left alone.

## Files
| File | Purpose |
|---|---|
| `setup.sh`, `build_all.sh`, `install.py` | The three steps above. |
| `untracked.py` | Lists game files changed outside the game folder's git repo; also the Claude Code hook that warns about them. |
| `client.conf.example` | Settings: `GAME`, `SERVER_ADDRESS`, `NEW_GRF_ORIG`. Copy to `client.conf` (gitignored). |
| `kitenv.sh`, `kitpaths.py` | Paths and settings for the shell and Python scripts. |
| `fetch_roenglishre.sh`, `upstream_manifest.tsv` | ROenglishRE's sources: commit, and upstream path, size and Git blob of each file. |
| `rebuild.sh`, `build.lua`, `funcs/`, `overrides/`, `MsgString.lua`, `gen50.lua` | The `System/` build. |
| `extra/itemnames.lua` | Names for items ROenglishRE leaves in Korean, by `gen_itemnames.py` (see below). |
| `gen_rathena_names.py` | rAthena's item names → `forced/itemInfo_true.lua` (only `identifiedDisplayName`). |
| `gen_rathena_skills.py` | `extract`: ROenglishRE's skill files from a GRF into `grf_src/`. `build`: rAthena's skill names into `out/grf/`. |
| `grf_build.py`, `grf_replace.py`, `gen_spelling_grf.py`, `msgstringtable_fill.tsv` | The `new.grf` build. `grf_replace.py` replaces one GRF 0x300 entry, append-only. |
| `regress.lua`, `hangul.lua`, `runtest.lua`, `deepcmp.lua`, `fields.lua`, `globals.lua` | Diagnostics (see "Checks"). |
| `patches/` | Lua 5.1.5 and 5.0.3 patched for the client's 32-bit `size_t` bytecode. `setup.sh` builds them into `bin/`, `bin50/`. |

Generated and gitignored: `bin/`, `bin50/`, `cache/` (tarballs, ROenglishRE clone and sources), `grf_src/` (ROenglishRE's
skill files: no licence file found, so they aren't committed), `forced/`, `out/`, `client.conf`.
`forced/OngoingQuestInfoList*.lua` comes from `tools/metaling/questnav/gen_client.py`.

## Rules
- **Bytecode header must match exactly.** Lua 5.1: `1B 4C 75 61 51 00 01 04 04 04 08 00` (32-bit `size_t`); the
  top-level `MsgString.lub` is Lua 5.0: `1B 4C 75 61 50 01 04 04 04 06 08 09`. A stock 64-bit `luac` is rejected by the
  client: use `bin/luac` and `bin50/luac`.
- **Strings are CP949 bytes.** Never re-encode client files. `overrides/` and `forced/` are UTF-8 and converted by
  `rebuild.sh`. Read client text with `iconv -f cp949 -t utf-8`.
- **Never translate `*ResourceName`, `Image`, `*Bmp`, `*Spr` fields**: they are sprite and texture file names.
- **Keep the Korean structure, swap only text.** ROenglishRE comes from other client versions and lacks entries
  (1,131 quests, 537 items, 5 maps when this started), so its files are never copied over the Korean ones.
- **Names come from rAthena** (user's decision, 2026-12-14): item and skill names are generated from this repo's DB.
  Fix a name in `db/re/`, never on the client. `forced/` and `out/` are never edited by hand.
- **Hand fixes** for Korean the merge can't reach go in `overrides/<target>.lua` as `{ korean, english, expected_count }`.
  If a pattern matches a different number of times (e.g. after a ROenglishRE update), the build stops.
- **Quest guidance lines** come from `tools/metaling/questnav/guides/*.tsv` (see its README).
- **ROenglishRE files are untrusted code.** `build.lua` runs them in a sandbox (no `io`, `os`, `dofile`, `require`,
  `load*`). Don't run them with `lua` from the shell; scan a new version as text first.
- `luac` records the source file name. `rebuild.sh` compiles from inside `out/` with relative names (`@tipbox.lua`), so
  a build is the same wherever the kit lives. Builds installed before 2026-12-21 carry the old kit's absolute path:
  `install.py --check` reports them as "differs only in its source name".

## Updating ROenglishRE
Upstream is `Translation/Renewal/SystemEN/` (base) plus `Translation/Compatibility/<date>/[Renewal/]SystemEN/` for every
date on or before the client's 2026-02-19, oldest first, newest wins. To move to a newer commit: in a clone, find the
blob of each manifest path (`git rev-parse <commit>:<path>`; check the Compatibility folders for newer copies), update
line 1 and the rows of `upstream_manifest.tsv`, rerun `fetch_roenglishre.sh`, scan the new files, `build_all.sh`, and
run the checks on every changed file. If the overrides stop matching, the build says which.
`extra/itemnames.lua` fills gaps in ROenglishRE's item names: after an update, rebuild once with an empty file and run
`../.venv/bin/python -I gen_itemnames.py out/itemInfo_true.lub`. Skill files in a new ROenglishRE GRF release: replace
`grf_src/` with `gen_rathena_skills.py extract` on that GRF.

## Not automated
- `savedata/` (the client's per-user settings) still held Korean from before the English message table. Edited by hand
  with the game closed, `*.kr_backup` copies alongside: `ChatWndInfo_U.lua` chat tabs → `Public`/`Battle`, and
  `shortcutlist/<id>.lua` Alt+1–0 macros: Korean emote commands → `/ho /lv /swt /ic /an /ag /$`. Other characters may
  need the same.
- Not translated yet: the navigation data (`data.grf`'s `navigation\navi_*_krpri.lub`), `ChangeMaterial.lub` (recipe
  ingredient names; left alone in case the client matches on them), one string in `PrivateAirplane_true.lub`.
