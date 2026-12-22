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
1. `tools/metaling/.venv/bin/python -I tools/metaling/proofread/mkref.py && tools/metaling/.venv/bin/python -I tools/metaling/proofread/plan.py`.
   Rerun `mkref.py` after DB or script changes; rerun `plan.py` after updating `done.txt`.
2. Spawn one agent per batch (`general-purpose`, `model: sonnet`, background), about 8–10 at a
   time. The prompt, with the batch's rows from `work/batches.tsv` filled in:

   > First read `<repo>/tools/metaling/proofread/instructions.md` and follow it exactly. Do not edit
   > any repository file. Repo root: `<repo>`. Your assignment: `<file>` lines `<from>`–`<to>` [one
   > line per row of the batch]. Read every line of it with the Read tool. You may read outside
   > your range for context, but report only these lines. Write your proposals to
   > `<repo>/tools/metaling/proofread/work/proposals/<batch>.tsv`. Save the file after every script file or
   > about 1,200 lines. Also read "Precedents" in `README.md` there: those decisions are settled.

3. When an agent reports, check its coverage claim (also that its rows reach the end of the range). If it says it only spellchecked or searched,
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
   map` in `tools/docker/`) and check its log for `[Error]`/`[Warning]` lines naming the changed
   files. A load takes about 11 seconds. The log has color codes inside `Server is 'ready'`, so strip
   them before searching: `docker logs --since 2m rathena-map 2>&1 | sed 's/\x1b\[[0-9;]*[mK]//g'`.
8. Commit per region, adding the finished files to `done.txt` in the same commit.

## Precedents (user decisions, Eclage pilot 2026-12-16)
- **The item DB `Name` wins, even over story wording:** "honey jam" → Luciola's Honey Jam,
  "Etran's keepsake" → Ettlang Keepsake. The same goes for proper-noun spelling inside item names:
  item 6548 is "Piece Of Lapine Wing" although the race is "Laphine".
- **Refined in wave 1 (2026-12-16):** the DB name wins where the dialog refers to the item *as an
  item*: it asks for it, counts it, hands it over, highlights it or offers it in a menu. Narration
  keeps a story term that a quest uses throughout ("Bloody Crystal of Darkness" for 6027 "Crystal
  Of Feardom", "Sonia stems" for 6690 "Yummy Stem").
- A **plural or possessive** of a DB name stays as written ("Piles of Acorns" for "Pile Of Acorn").
  Don't force the DB's capitalization onto a plural.
- The **NPC header's display name** wins over dialog ("Monthly Eclage", not "Eclage Monthly").
- **Accept:** clear real-word slips ("She's keep", "Professor's Worm's"), "everytime" →
  "every time", run-together words, and a clearly missing word ("there always a" → "there is
  always a", "it would better" → "it would be better").
- **Leave:** deliberate cut-offs ("weir..."), unbalanced "- ... -" narration dashes,
  awkward-but-clear grammar ("informations", "couldn'tve", "thinking of them send chills", "for a
  help", "no monster sneak"), character voice (cat "-eow" endings, baby talk, "ya work"), and the
  rAthena DB's own inconsistencies (mob 1989 "Hillthrion" vs 1998 "Hillslion").
- **Spellings settled in wave 1:** "Hillslion" (not Hillsrion or Hillthrion: item 6032, mob 1998
  and quests_13_2 agree), "Ash-Vacuum" (hyphenated, 58 vs 29 uses), "Midgard Allied Forces Post",
  "Sapha"/"Saphas", "Cheshire", "Schwarzwald".
- **Spellings settled in wave 2 (majority or header rule, orchestrator):** "Ymir" (not Imir: 91 vs
  15, and every item says Ymir), "Freya" (not Freyja), "Gray Wolf" (not Grey), "Rune-Midgarts"
  (hyphenated), "Sessrumnir", "Est" (not Erst: every header and 99 speaker tags), "Ishira", "Bamdat",
  "Levedeva" (headers win over dialog), mob 1617 "Old Stove" (not Waste Stove), "Mould Powder".
- **Settled in wave 3 (2026-12-17):**
  - A **misspelled item DB name** is fixed in place in `db/re/item_db_*.yml` (`# metaling: upstream
    has "..."`), the dialog keeps the correct spelling, and the client names are regenerated
    (`gen_rathena_names.py`, `rebuild.sh`, install `itemInfo_true.lub`). First case: 5048 Crescent
    Hairpin. (User decision.)
  - **Dungeon Signposts** (`adven_boards.txt`) use the DB monster names for both the search key and
    the floor lists, so a search for the name shown in game works. (User decision.)
  - A **menu that offers an item** uses the DB name. If the DB name contains a colon, which would
    split a `select`, write " -" for it ("Manual - How To Make High Quality Potion").
  - **Unreachable code** (a block after `close`) and **WoE guardian spawn labels** ("Tower Keeper")
    are left alone.
  - "Rekenber" (not Renkenber), "Arunafeltz", "Orleans", "Aragham" (header), "Lime Evenor"
    (header), "Criatura Academy" for the school but "Cryptura Hair Coupon" for item 6593 (DB wins).
- **Settled in wave 4 (2026-12-18):**
  - A **misspelled skill name** in `db/re/skill_db.yml` is fixed in place like an item name, and the
    client's `new.grf` is rebuilt (`gen_rathena_skills.py build`, then `grf_replace.py`). First case:
    531 Cicada Skin Shedding. (User decision.)
  - "**Slotted** Circlet" keeps "Slotted": the DB has two items of that name, and it tells the player
    which one to bring.
  - Monster headings in the encyclopedias (`books.txt`) use the DB names ("Thief Bug Female", "Boa").
  - Joke and decoy spawn names (party arena exit room, Assassin test) are deliberate.
  - "Niflheim" (not Niffheim: 136 vs 5), "Geffenia" (not Gefenia), "Pharos Lighthouse", "Luanda",
    "Murnak Mijoul", "Mariposum", "Buy Market Permit", "Spiral Pierce" (not Clashing Spiral).
  - Check an agent's "most scripts spell it X" claim with a count: one had it backwards.
- **Settled in wave 5 (2026-12-18):**
  - Item 6304 is "Proof Of Sapha's Honor" (plural "Proofs Of Sapha's Honor") everywhere, story talk
    included. (User decision.)
  - An **incomplete item DB name** is fixed in place like a misspelled one ("17Carat Diamond", "Mora
    Mandar", "P.Huuma Suriken I"). (User decision.)
  - A **boss-floor spawn name** for a different mob (Endless Tower "Bone Guardian", "Wind Guardian",
    "Sword Edge Guardian") is deliberate. An old name of the same mob is not ("Sword Master" → Sword
    Guardian).
  - A name that tells two same-named mobs apart stays ("Flying Deleter").
  - A source hint before an item name stays ("Wootan Fighter's Shoulder Protector").
  - "Jaty Tribe" (not Dayak), "Kapellthaine", "Muriniel", "Ktullanux", "Lime Evenor" (not Laime),
    "Byalan", "Gold Trickle" (2843, not Golden Bell), "Keris" (13067, not Caress).
  - Check a short `old` against the whole word: "aswel" → "as well" inside "aswell" gives "as welll".
- **Settled in wave 6 (2026-12-18):**
  - A **wrong or misspelled DB name** is fixed in place for mobs too (3750 "Matte Drainliar"), and for an
    item whose AegisName shows what was meant (6010 "Pickaxe", was "Hoe"; 6757 "Memory Record", was "The Memory Recorder"). (User decision.)
  - **Ghost Palace** keeps its own spawn names ("Cursed Gatekeeper", "Broken Promise"...). (User decision.)
  - An adverb "everyday" becomes "every day".
  - "Gigantes" (not Giantes), "Celena" (Gunslinger guild leader, not Selena), "Calberine", "Briashen",
    "Karu", "Mao", "Wootan tribe", "Kanainne"/"Manainne", "Flavius" (not Flavian).
  - A missing space at a concatenation can go through `apply.py`: `old` "Hello,", `new` "Hello, ".
  - `killmonster` and `mobcount` compare event names case-sensitively; labels elsewhere are not.
- **Settled in wave 7 (2026-12-18, precedents applied by the orchestrator):**
  - An NPC that **introduces itself** under another spelling gets its header name ("I'm Lemaine" → Remain).
    A longer form of the header name stays ("[Sigmund Ting]" for Sigmund).
  - **Quiz questions** about skills and items use the DB names too (Kagerou/Oboro quiz).
  - Lasagna: "Gamberi", "Peperoncino", "Machie", "Shaman meow", "Con-Chliina", "Ravioli Plain"/"Ravioli
    Forest", "Basilac Clam" (not Basilrock or basil lock), "Kahluna Milk", "Kahlunac".
  - "Regenschirm", "Digotz", "Gushaar", "Weierstrass", "Hes O'Neil", "Kazien", "Ahman", "Rosimier", "Steel
    Box" (7491), "Girocker", "Lister", "Juno Monster Society", "Demon God Morocc".
  - "Prize Medal" (7515, not Marvelous Medal), "Cats Invest Certificate" (6489), "Thanks Invest Ticket"
    (6488), "Free Ticket for Flyship" (7311), "Malangdo Canned Specialties" (12636).
  - Story talk about imitation "Ymir Heart Pieces" and the spawn names "Thug" (1592) and "Bomb" (1745) stay.
- **Settled in wave 8 (2026-12-18):**
  - Port Malaya item names follow the monsters and dialog: "Buwaya", "Bakonawa" (not Bakunawa), "Silver Cross",
    "Cast Iron Cauldron", all fixed in the item DB. (User decision.)
  - The rest are precedents applied by the orchestrator:
  - Malaya monsters use the DB names: "Bungisngis" (not Bongisungisu), "Wakwak" (not Wokwok), "Mangkukulam" (not
    Mongkukurum), "Tiyanak" (not Tiucknuc), "Engkanto". Culvert spawns are "Deep Sea ..." like the quest text.
  - "Monster Ticket" (7514, not Racing Ticket), "Malangdo Canned Specialties" (12636, not Malangdo Can), "Ice Cubic"
    (7066, not Ice Pieces), "G Honor Certificate" (2872), "Written Oath Of Marriage" (6026, not Marriage
    Covenant), "Book of the Devil" (642), "Daenggie" (901), "Spell Book(...)" (100065-100072).
  - Skill quests use the DB skill names: "Ki Translation", "Ki Explosion", "Freeze Spell", "Reading Spellbook".
  - "Tomas" (Malangdo, not Thomas), "Maggi" in Maze of Oz (header), "Jotunheim", "Britoniah", "Dhong".
- **Settled in wave 9 (2026-12-19, precedents applied by the orchestrator):**
  - "Warrior's Ring" (2981, not Hero Ring), "Token Of Hero" (6684, not Hero Token; the NPC header keeps it), "Rune
    Spellstone" (2731) and "Death Loop" (2732), "Continental Guard Paper" (7826), "Mammi's Photo Album" (7795).
  - Ninja gear: "Khukri" (not Gokurin), "Asura" (not Ashura), "Huuma ... Shuriken" (not Fuuma Shuriken Beneki,
    Daisharin or Rekka), "Advanced Arm Guard", "... Wrist Guard", "Nachal Sword", "Tenebris Latitantes".
  - Biolab: "Warrior's Will", "Chills Of Death", "Energy Fragment". Also "Sharp Branch" (7882), "Iron Boots"
    (2429/2430), "Empty Test Tube" (1092), "Jitterbug's Tooth" (6719), "Octopus Hunting Skewer" (6442).
  - "Kobold" (not Cobold), "Csar Alexsay", "Marozka", "Morebna", "Momotoro" (header), "Moonho Ahn", "Magnifier".
- **Settled in wave 10 (2026-12-19, precedents applied by the orchestrator):**
  - "Seiyablem" (header, not Seyablem), "Mischna" (header, not Mishuna), "Hermanthorn Jr.", "Father Peter" (Priest quest, not
    Brother Peter), "Maia" (Soul Linker), "Karacas", "Vicente", "Heinrich", "Schmidtz", "Fenrith Fenrir", "Combat Square".
  - "Bomb Poring" and "Bomb Poring Box" (12258, not Bombring Capsule), "Job Change Flute" (12380), "Sky Fortress Ticket"
    (14505, not Dungeon Pass), "Sheriff's Left/Right Badge" (28495/28496), "Purple Ore Crate" (25248), "Juice Mix Package"
    (25246), "Emergency Magic Gear" (23277), "Majestic Goat" (2256), "Key Of Gaiety" (6268), "Yggdrasil Berry" (607).
  - Skills: "Create Elemental Converter", "Elemental Change Fire" (and Water, Earth, Wind), "Decorate Cart",
    "Thunderstorm", "Lightning Bolt", "Signum Crucis". Fenrir's shouted spells use the DB names too.
  - A misspelled **wrong answer** in a quiz is deliberate ("Naffleheim").
- **Settled in wave 11 (2026-12-19, precedents applied by the orchestrator):**
  - "Gaanan" and "Laichin" (The Sign), "Saraman", "Curdie", "Chamelepu" and "Bizlleta" (Veins), "Shurank" and "Muetro"
    (Swordsman tutorial), "Raulel" (Wizard), "Egnoloria" (Warlock), "Puchuchartan" (Umbala), "Almond", "Bagot", "Angrboda",
    "Jormungand" (not Yormungard), "Mjolnir" (not Mjornir), "Morroc" inside `TempleOfDemonGod.txt`.
  - "TE Woe ..." (WoE TE gear, not TE Siege), "Symbol of the Nine Realms" (7305), "Varmunt's Note" (11011), "Old Purple
    Box" (617), "3carat Diamond" (732), "Papila Ruba", "Papila Cae" and "Silva Papilia" (Water Garden).
  - Skills: "Pushcart", "Overcharge", "Enlarge Weight Limit", "Improve Dodge", "Moving HP-Recovery", "Mado License".
  - A singular DB name in a "10 Tooth of Bat" list stays as written.
- **"Swordsman"** (not Swordman; also "Swordsmen", "Swordsmanship") and **"Wootan"** (not Utan), everywhere,
  item names and NPC headers included. (User decision, 2026-12-18.)
- When searching for a word, remember that a color code can sit right before it: `\b` does not match in
  `^880088Swordsman`.
- **Plural of an "X of Y" item name** pluralizes the head noun: "10 Communication Chips of
  Automatic Doll", "10 Stones That Contained Sea".
- A **literal " ? "** where a dash was lost in conversion becomes " - ". Mojibake of CP949
  punctuation ("¡®", "ùé") is fixed to the plain ASCII character it stood for.
- **Raw CP949 bytes** in a script (untranslated Korean, Ω, °) display correctly in the Korean client.
  Never touch them; list untranslated text in `HANDOFF.md`. `apply.py` keeps them byte for byte.
- **Monster spawn names** in a `monster` command are shown over the monster and may be fixed
  ("Escaped Hillslion"). Agents leave NPC header display names alone, since events reference them. The
  orchestrator fixes misspelled ones together with every reference and speaker tag (user's go-ahead,
  2026-12-20). `spell.sh` can't find them: `names.dic` whitelists every header. The client shows only the
  first 23 characters of a name.
- **NPC names settled 2026-12-20:** "Nidhogg" (not Nydhog or Nydhogg), "Elena Volkova" (not Bolkova), "Hibba Agip"
  (not Hiba Ajif), "Abidal" (not Avidal), "Serious Venknick", "Truly Suspicious Dealer" (was Awfully, too long).
  A character spelled differently per episode takes the name in the item DB (cards, costumes), else the most common
  one (user decision): "Nihil", "Kaya Toss", "Shalosh", "Sarah Irene", "Bazett Teablack", "Maggi", "Mark Esha", "Alp Ocart".
  By user decision: "Philopontess" ("Tess" for short), "Jarute HesLanta", "Jarute Vyhannus" ("Jarute" is a title).
  The castles are "Vidblainn" and "Kafragarten". The priest in episode 18 is "Yus" (Yus Amal).
  Lasagna's captain is "Tomas" ("Tomei Tomas" in full) and his ship is "Navi", as in Malangdo.
- **Quest titles** in `db/re/quest_db.yml` use the names from the dialog and DBs, fixed in place with `# metaling: upstream
  has "..."` (user's go-ahead, 2026-12-20). The server never shows them; the client's quest text is separate.
- **Garbled translation leftovers** ("rethe arrangements = but", "MalangdoX Records on
  refinementO") are left alone and listed in `HANDOFF.md` for a later pass.

## Hand fixes `apply.py` can't do
`apply.py` only edits inside one string literal, so these are done with a reviewed `sed`:
- A missing space at a concatenation: `"Featuring"+ strcharinfo(0)` → `"Featuring "+ strcharinfo(0)`.
  A name used as a form of address before more text gets a comma: `strcharinfo(0) + ", I'd like"`.
- A string that has to change as a whole, e.g. a speaker label showing an NPC's internal name:
  `mes "Old Man#ep14_2";` → `mes "[Old Man]";`.
