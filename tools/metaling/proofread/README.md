# NPC dialog proofreading (milestone step 2)

Fixes **typos and names** in player-visible NPC dialog. Sonnet agents read the scripts and
**propose** changes as TSV rows. They never edit. The orchestrating session validates and merges
the proposals, takes the unsure ones to the user, then applies and commits. Run everything from the
repo root. Generated files go in `work/` (gitignored).

| File | Purpose |
|---|---|
| `instructions.md` | The agents' rules and TSV format. Every agent reads it first. |
| `mkref.py` | Builds `work/ref/` name tables (items, mobs, skills, NPC headers, client map names, hunspell dictionary) and `work/files.tsv` (every loaded script with its `mes` count). |
| `plan.py` | Packs files not in `done.txt` into batches of about 2,800 `mes` lines, grouped by region. Big files are split at NPC headers. Output: `work/batches.tsv`. |
| `merge.py` | Merges proposal TSVs into one review list. |
| `apply.py` | Validates a TSV (dry run). With `--apply` it writes the changes. Only `sure` rows count unless `--include-unsure` is given. Rows with an empty `new` are never applied. |
| `stringdiff.py` | Confirms that the uncommitted `npc/` diff changes only string contents. |
| `spell.sh` | Recall spot check: hunspell over a line range, with all game names whitelisted. |
| `namecheck.py` | Systematic item and monster name candidates (ID used in code vs. highlighted dialog text). It's noisy, so use it as a cross-check only. |
| `done.txt` | Files finished and committed. `plan.py` skips them. |

## One wave
1. `python3 -I tools/metaling/proofread/mkref.py && python3 -I tools/metaling/proofread/plan.py`.
   Rerun `mkref.py` after DB or script changes; rerun `plan.py` after updating `done.txt`.
2. Spawn one agent per batch (`general-purpose`, `model: sonnet`, background), about 8–10 at a
   time. The prompt, with the batch's rows from `work/batches.tsv` filled in:

   > First read `<repo>/tools/metaling/proofread/instructions.md` and follow it exactly. Do not edit
   > any repository file. Repo root: `<repo>`. Your assignment: `<file>` lines `<from>`–`<to>` [one
   > line per row of the batch]. Read every line of it with the Read tool. You may read outside
   > your range for context, but report only these lines. Write your proposals to
   > `<repo>/tools/metaling/proofread/work/proposals/<batch>.tsv`.

3. When an agent reports, check its coverage claim. If it says it only spellchecked or searched,
   rerun that batch: in the pilot the full read found 7 real-word errors on 2,700 lines that a
   spellcheck missed. Spot-check recall now and then with `spell.sh` on the same range.
4. `merge.py work/review/<wave>.tsv work/proposals/<batches>.tsv`, then
   `apply.py . --include-unsure work/review/<wave>.tsv` to validate. Rejections for "conflicts with
   another edit" are usually the same fix found twice with different context.
5. Show the user the unsure and flag rows (`new` empty), with a recommendation for each. Apply the
   precedents below without asking again.
6. Put the `sure` rows plus the accepted unsure ones in `work/review/<wave>_final.tsv` (set their
   confidence to `sure`). Run `apply.py . --apply` on it, and do the hand fixes (below).
7. `stringdiff.py` must report 0 problems. Then restart the map server (`docker compose restart
   map` in `tools/docker/`) and check `docker compose logs map` for `[Error]`/`[Warning]` lines
   naming the changed files.
8. Commit per region, adding the finished files to `done.txt` in the same commit.

## Precedents (user decisions, Eclage pilot 2026-12-16)
- **The item DB `Name` wins, even over story wording:** "honey jam" → Luciola's Honey Jam,
  "Etran's keepsake" → Ettlang Keepsake. The same goes for proper-noun spelling inside item names:
  item 6548 is "Piece Of Lapine Wing" although the race is "Laphine".
- A **plural or possessive** of a DB name stays as written ("Piles of Acorns" for "Pile Of Acorn").
  Don't force the DB's capitalization onto a plural.
- The **NPC header's display name** wins over dialog ("Monthly Eclage", not "Eclage Monthly").
- **Accept:** clear real-word slips ("She's keep", "Professor's Worm's"), "everytime" →
  "every time", and run-together words.
- **Leave:** deliberate cut-offs ("weir..."), unbalanced "- ... -" narration dashes,
  awkward-but-clear grammar ("informations", "couldn'tve"), character voice (cat "-eow" endings,
  baby talk), and the rAthena DB's own inconsistencies (mob 1989 "Hillthrion" vs 1998 "Hillslion").
- **Garbled translation leftovers** ("rethe arrangements = but", "MalangdoX Records on
  refinementO") are left alone and listed in `HANDOFF.md` for a later pass.

## Hand fixes `apply.py` can't do
`apply.py` only edits inside one string literal, so these are done with a reviewed `sed`:
- A missing space at a concatenation: `"Featuring"+ strcharinfo(0)` → `"Featuring "+ strcharinfo(0)`.
- A string that has to change as a whole, e.g. a speaker label showing an NPC's internal name:
  `mes "Old Man#ep14_2";` → `mes "[Old Man]";`.
