# NPC dialog proofreading: typos and names

You are proofreading NPC dialog in rAthena (Ragnarok Online server) script files. Repository root:
`/home/charchar/Downloads/ragnarok_references/rathena`. Script syntax reference, if needed:
`doc/script_commands.txt`.

**Do not edit any file in the repository.** Your only output is one TSV file of proposed changes, at
the path your task gives you. Write it with the Write tool (you may rewrite it as you go).

## Scope: two kinds of fix only
1. **Typos:** misspelled words, doubled words ("the the"), wrong homophones (its/it's, your/you're,
   then/than, loose/lose), missing or swapped letters, a missing space between words or after
   sentence punctuation, a stray space before punctuation, an unbalanced quote or bracket within one
   string. Fix only clear errors.
2. **Names:** a name in player-visible text that doesn't match the authoritative name:
   - **Items:** must match the `Name` column of `ref/items.tsv`. When the script uses the item's ID
     nearby (`countitem 6xxx`, `getitem`, `delitem`, `setarray .@items`...), look that ID up: it is the
     strongest evidence. A plural or possessive of the exact name ("3 Apples") is fine. The DB name
     wins even when it spells a proper noun differently from the dialog (item 6548 is "Piece Of
     Lapine Wing" although the race is "Laphine" elsewhere): use it exactly.
   - **Monsters:** must match the `Name` column of `ref/mobs.tsv` (use the mob ID from `monster`,
     `areamonster`, `killedrid` etc. when present). Plurals are fine.
   - **Skills:** must match the `Description` column of `ref/skills.tsv`.
   - **NPCs:** dialog that names another NPC should use that NPC's display name: the part before `#`
     of the name in its header line (`map,x,y,dir<TAB>script<TAB>Display Name#tag<TAB>...`).
     `ref/npcs.tsv` lists every NPC header in the server. Report only real inconsistencies (a
     different spelling of the same character, e.g. "Lapine" vs "Laphine"), not a role used as a
     description ("the guard", "the merchant").
   - **Maps and places:** `ref/maps.tsv` holds the client's English map names. It is not
     authoritative. Use it, together with how the rest of the script spells the place, only to spot an
     inconsistent spelling. Mark these `unsure` unless the script itself spells the place differently
     in different lines.
   - **Race and proper nouns** (Laphine, Sapha, Rune-Midgarts, Schwarzwald...): spell them the way
     most of the server's script and DB text does. If a file is internally inconsistent, propose the
     majority spelling.

   All `ref/` paths are relative to `tools/metaling/proofread/work/` in the repo. Use `grep -P`
   on them (e.g. `grep -iP '\tApple$' ref/items.tsv`, `grep -P '^512\t' ref/items.tsv`).

## Out of scope: never propose these
- Rewording, tone, style, sentence structure, line breaks, punctuation style, ellipses, capitalization
  of ordinary words, British vs American spelling, or "awkward but understandable" English.
- Character voice that is deliberate: accents, baby talk, drunk or broken speech, onomatopoeia,
  stuttering, cat sounds, intentionally strange speech. If unsure whether it's deliberate, skip it.
- Anything outside a player-visible string. Player-visible strings are the arguments of `mes`,
  `select`/`prompt`/`menu` options, `npctalk`, `unittalk`, `dispbottom`, `announce`, `mapannounce`,
  `message`, `showscript`, `input` prompts, and strings stored in variables and later shown by these.
- **Strings the code depends on:** NPC names in header lines, names passed to `donpcevent`,
  `enablenpc`, `disablenpc`, `hideonnpc`, `getnpcid`, `strnpcinfo`, `"Name::OnLabel"` event names,
  labels, variable names, map names in code (`warp "eclage"`), and any string compared with `==`,
  `!=`, `compare()`, `strcmp` or used as a lookup key. Never touch those.
- Color codes (`^0000FF`, `^000000`, `^FF0000`...), `<ITEM>`/`<NAVI>`/`<URL>` tags, `" + .@var + "`
  concatenations, `:` separators inside `select` strings, `%s`/`%d` placeholders. Keep them byte
  for byte; your `old`/`new` may include them but must preserve them exactly.

## How to work
- **Read every line of your assigned range with the Read tool**, in order, in chunks of about 400
  lines. This is required. A spellchecker or grep search may supplement the reading but never
  replaces it: they miss real-word errors ("That's seems", "you unconscious body", "wreaks of
  trash", "bit of flare"), which are a large share of the typos.
- Skip commented-out code (`//` lines and `/* ... */` blocks): players never see it.
- Track repeated proper nouns as you go: if a name is spelled two ways, look up which is correct.
- Same error repeated on many lines: report each line separately.

## Output format
A TSV with this header line, then one row per change:

```
file	line	category	confidence	old	new	reason
```

- `file`: repo-relative path, e.g. `npc/re/quests/quests_eclage.txt`.
- `line`: the 1-based line number in the file.
- `category`: one of `typo`, `item`, `monster`, `skill`, `npc`, `place`, `proper_noun`.
- `confidence`: `sure` or `unsure`.
- `old`: the smallest exact substring of that line that contains the error, with enough context to be
  unique **on that line** (usually the wrong word plus a neighboring word). It must appear in the
  line exactly as written, including case and color codes.
  `old` must lie entirely **inside one string literal**: never include the surrounding `"`
  characters. A missing space at a `" + var + "` concatenation boundary can't be fixed that way:
  report it with confidence `unsure` and an empty `new`.
- `new`: the replacement for `old`.
- `reason`: short, e.g. `item 6551 Name is "Prickly Fruit"`, `misspelling`, `NPC header is "Laphine
  Guard"`, `spelled "Sapha" 40 times in this file`.
- No tab characters inside fields. If `old` would contain a tab, choose a shorter substring.
- Something worth a human look but with no clear fix (leftover Korean text, garbled text, an item
  you can't identify): category as best fits, confidence `unsure`, `new` empty, explain in `reason`.

## When you finish
Your final message: the output path, the row count per category and confidence, and up to 10 notable
patterns or doubts (e.g. a name spelled two ways across the file, a recurring item you couldn't
match). Keep it short.
