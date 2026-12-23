# rAthena: metaling server

A customized rAthena (renewal) server for the **metaling** client, a Korean `2026-02-19` Ragexe
running under Wine with an English translation. The server runs in Docker on the development machine.

## Branches
- Remotes: `origin` is our public fork, `reypader/rathena-rmp` (push `metaling` there). `upstream` is the
  official `rathena/rathena`; only pull from it. Anything committed and pushed is public.
- `master`: tracks upstream `rathena/rathena`. Never commit customizations here.
- `metaling`: all of our work. Bring in upstream fixes with
  `git switch master && git pull && git switch metaling && git rebase master`, or cherry-pick
  specific upstream commits.
- To keep rebases cheap, prefer override files over editing upstream files (see below). When an
  upstream file must change, keep the edit small and add a `// metaling:` comment explaining it.

## Machine setup
Nothing machine-specific is tracked: never write a machine's own path into a tracked file.
- **Game folder and client settings:** `GAME`, `NEW_GRF_ORIG` and `SERVER_ADDRESS` in
  `tools/metaling/client_kit/client.conf` (gitignored; copy `client.conf.example`). An environment variable of the
  same name overrides the file. Read the game folder from there; if it's missing, ask the user.
- **Python:** every `tools/metaling/` script runs in the venv `tools/metaling/.venv` (gitignored), with the packages
  in `tools/metaling/requirements.txt`. The kit's `setup.sh` creates and updates it; without the kit:
  `python3 -m venv tools/metaling/.venv && tools/metaling/.venv/bin/pip install -r tools/metaling/requirements.txt`.
  Run scripts as `tools/metaling/.venv/bin/python -I ...`. A new package goes in `requirements.txt`, never into the
  system Python.

## Where customizations live
- **Server config** goes in `tools/docker/asset/*.txt`. docker-compose mounts each file over
  `conf/import/<same name>` in every container. `conf/import/` itself is gitignored, so edits made
  there are never committed.
  - `battle_conf.txt`: rates, battle and skill settings (`conf/battle/*.conf` keys)
  - `char_conf.txt`, `inter_conf.txt`, `map_conf.txt`: char, inter and map settings. These also
    carry the Docker host names (`login`, `char`, `db`), so keep those lines.
- **Compile-time switches** go in `src/custom/defines_post.hpp` (tracked, even though
  `src/custom/` is gitignored, so new files there won't be committed). The `RENEWAL_EXP` and
  `RENEWAL_DROP` level penalties are `#undef`'d there. `METALING_NO_REFINE_BREAK` keeps equipment
  from being destroyed by failed refines, and `METALING_NO_HD_DOWNGRADE` stops HD ores from lowering the
  refine level. A failed enchant NPC attempt only costs materials (done in their scripts).
- **`db/import/` and `npc/custom/`**: `db/import/` is gitignored. If a change belongs there, first
  decide with the user whether to un-ignore that file on `metaling`.
- This is a **renewal** build: the files that count are `db/re/` and `npc/re/`, in addition to
  `db/` and `npc/`. `pre-re` files are not loaded.

## Docker workflow (run from `tools/docker/`)
- Compose project name is `rathena`; the database volume is the pre-existing `docker_rathenadb`.
- Start: `docker compose up -d db login char map`. Logs: `docker compose logs -f map`.
- Config-only change (`tools/docker/asset/`, `npc/`, `db/`): restart the affected server, e.g.
  `docker compose restart map`.
- Source change (`src/`): the builder only compiles when the binaries are missing. Run
  `rm -f ../../login-server ../../char-server ../../map-server && docker compose up builder`,
  then restart the servers. A full build takes about 10 minutes.
- `docker` is Docker Desktop on some machines and Podman on others; the commands here work with both.
- Database: `docker exec rathena-db mariadb -uragnarok -pragnarok ragnarok`. Passwords are
  stored as plain text (`use_MD5_passwords: no`).
- The host has no MySQL headers, so a host `make` fails. Build inside Docker.

## The client
Game folder: `GAME` in the kit's `client.conf` (see "Machine setup"). It is its own git repo (since 2026-12-23) with
a private GitHub remote. It holds Gravity's data, so it must never be public. Its `.gitignore` ignores everything except the
files we change (the kit's 15 `System/` files, hand-edited `savedata/`, settings, notes). `new.grf` is ignored because
the kit rebuilds it. A new `install.py` target must be added to that `.gitignore` too.
- **Untracked game files (strict rule; user, 2026-12-23):** git cannot show or undo changes to files the game folder's
  repo doesn't track, `new.grf` included.
  - **Before** anything adds, changes or deletes one (by any tool, script or `install.py`; `install.py --check` shows
    whether it will replace `new.grf`): stop, tell the user which file and why, and wait for their OK.
  - **After** one has changed, whoever did it: tell the user at once and let them decide (track it, restore it, or accept
    it). Run `client_kit/untracked.py --accept` only once they have decided.
  - The hooks in `.claude/settings.json` run `untracked.py`: they ask before Edit/Write on such a file, and warn after a
    tool call and at session start. They can't foresee what a shell command will change, so the rule applies regardless.
    `untracked.py` without options lists what differs. Files the client writes itself (its `RUNTIME` list) are left out.
- **Every client change is built from this repo** by `tools/metaling/client_kit/` (read its `README.md` first):
  `setup.sh` once, then `build_all.sh` builds the English `System/*.lub` files and `new.grf` into its `out/`, and
  `install.py` installs them (client closed). The game folder is set in the kit's gitignored `client.conf`.
- The client reads `System/` directly, not `SystemEN/`. `System_KR_backup/` and `new.grf.orig` (here `new.grf.bak`)
  in the game folder are the untouched originals every build starts from.
- Client strings are **CP949 bytes**. Decode with `iconv -f CP949 -t UTF-8` when reading; never
  re-encode client files.
- Item names (`db/re/item_db_*.yml` `Name`) and skill names (`db/re/skill_db.yml` `Description`) are generated into
  the client from this repo; quest window guidance from `tools/metaling/questnav/guides/`. After changing any of them,
  run `build_all.sh` and install.
- The game folder's `SystemEN/CLAUDE.md` and `SystemEN/HANDOFF.md` hold the client history up to 2026-12-21 (the old
  `translation_kit/` they describe was deleted that day).
- Job names are in `new.grf` (`data\luafiles514\lua files\datainfo\pcjobname.lub`). Monster names are inside the
  GRFs too and haven't been audited.
- Quest text: `System/OngoingQuestInfoList_True.lub`, `RecommendedQuestInfoList*.lub`, and `questid2display.txt`
  in `new.grf`. Navigation data: `data.grf`'s `navigation\navi_*_krpri.lub`, still Korean
  (`SystemEN/Navi_Data.lub` is never loaded).
- House spellings "Swordsman" and "Wootan" are applied on both sides (client: `build.lua` and
  `gen_spelling_grf.py`).

## Current milestone
Work through these in order:
1. **Names match between server and client.** Item and skill names on the server
   (`db/re/item_db_*.yml`, `db/re/skill_db.yml`, and the names used in NPC scripts) match the English
   client strings. **rAthena's names take precedence** (user's decision, 2026-12-14): where they
   differ, the client is changed to match the server. Server names are only edited in place to fix
   real errors (e.g. names cut off at the 49-character limit), and rebase conflicts are dealt with
   when they happen. Item and skill names: done on the client side (see `HANDOFF.md`).
2. **Proofread NPC dialog.** Fix typos and inconsistent names of items, monsters, maps and other
   NPCs in `npc/`. Done 2026-12-20 (all 499 files, NPC names included); outcomes are in `HANDOFF.md`. Workflow, tooling and the
   user's precedents: `tools/metaling/proofread/README.md`. State: `HANDOFF.md`.
3. **Easier dialog navigation.** Add back options alongside next where possible, and allow
   closing a dialog early, but only where that cannot break quest state. Never let an early close
   skip a variable or item change that a later step depends on.
4. **Quest guidance.**
   - Every quest, especially older ones, points the player to the next NPC with `navigateto`.
   - Kill-count and item-collection requirements show up in the client quest window, through
     `db/re/quest_db.yml` `Targets` and the client quest files.
   - rAthena's quest window objectives only cover monster kills. How to show item requirements
     still needs investigating.
   - Links, places, requirements and notes in the client quest window: done for every quest
     (2026-12-21 to 22, before step 3 by the user's choice). The script bugs found on the way are
     fixed (2026-12-22). Tools, rules and workflow: `tools/metaling/questnav/README.md`. State: `HANDOFF.md`. The client kit moved into
     this repo first (2026-12-21).

## Conventions
- **Solo players** (user, 2026-12-22): every quest, instance and access must be possible alone. Lower multi-player
  gates (party size, players in an area, waiting rooms) to one player or add a solo path, with a `// metaling:` comment.
  Where a party is required, a party of one is enough. Social and PvP activities stay multi-player (user, 2026-12-23):
  Party and Guild Relay, Hugel Bingo, the arena's party mode, Poring War, battlegrounds, Okolnir, marriage.
- NPC script reference: `doc/script_commands.txt`. Quest DB format: `doc/quest_db.txt`.
- Verify script edits by restarting the map server and checking `docker compose logs map` for
  `[Error]` and `[Warning]` lines mentioning the changed file.
- Commit on `metaling` in small, topic-focused commits.
- **Commit in both repos** (user, 2026-12-23): when work changes the client, commit here and, after `install.py`, in the
  game folder's repo too. Name this repo's commit in the client commit's message. Skip a repo with no changes.
