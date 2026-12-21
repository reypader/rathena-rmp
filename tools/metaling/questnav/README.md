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
| `gen_client.py` | Turns every guide into the client's `translation_kit/forced/OngoingQuestInfoList*.lua`. |

## Rules (user's decisions, 2026-12-21)
- **Hidden objects are linked like NPCs.** Maps are large, cluttered and full of monsters. Every guide row also has an
  area in words, so `gen_client.py --no-hidden-links` can turn the hidden ones back into plain text.
- **Sparkle:** an invisible object the player has to click gets `specialeffect EF_LEVEL99_4` on touch while its quest
  step is active, as Thanatos Tower does (`// metaling:` comment; the header needs a touch area like `844,3,3,{`).
  Walk-in triggers don't need one: the link leads onto them and they fire on contact.
- **Requirements:** add a `req` row for anything that stops a step without warning (level, party, weapon). Gates that
  the NPC explains before a quest starts don't need one, unless the quest log leads the player there (Buwaya: 130).
  `note` rows hold tips such as respawn times or random chances.

## One region
1. `python3 -I tools/metaling/questnav/draft.py <region> <script> [...]`. It refuses to overwrite a guide.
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
4. `python3 -I tools/metaling/questnav/gen_client.py --check`, then without `--check`. Then on the client side (see its
   `SystemEN/HANDOFF.md`): back up `System/OngoingQuestInfoList*.lub`, `rebuild.sh`, confirm only those two files
   differ from `System/`, compare string constants (`bin/luac -l -l -p`, old vs new: nothing lost, every new one
   carries the guide color), `hangul.lua`, and install while the client is closed.

## Pilot: Port Malaya (2026-12-21)
`guides/malaya.tsv`: 117 quests, 100 given guide lines. The review decisions are in the file itself.

Region 2, Lasagna (2026-12-21): `guides/lasagna.tsv`, 80 quests. Notes in `HANDOFF.md`.
