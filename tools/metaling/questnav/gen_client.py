#!/usr/bin/env python3
"""Turn the reviewed guides into client quest window text (milestone step 4).

    tools/metaling/.venv/bin/python -I tools/metaling/questnav/gen_client.py [--no-hidden-links] [--check]

Reads every tools/metaling/questnav/guides/*.tsv (see draft.py for the columns) and the client's current English
build (tools/metaling/client_kit/out/OngoingQuestInfoList_True.lua and OngoingQuestInfoList.lua), and writes
tools/metaling/client_kit/forced/<same name>.lua. build.lua applies those after the merge (FORCE=); the kit's
build_all.sh runs this, then rebuilds (see tools/metaling/client_kit/README.md).

Each guided quest gets extra Description lines, after the original text:
    Talk to: [Imelda] in the north of Port Malaya          (links of one verb share a line)
    Bring: 20 [Patrol Log], 10,000 zeny                      (item rows, with item tooltip links)
    Requires: ...                                            (req rows)
    Note: ...                                                (note rows)
The verb is drawn in GUIDE_COLOR; that color also marks the lines as generated, so a rerun first drops the lines an
earlier run added (the input build may already contain them).
--no-hidden-links writes invisible targets as plain text (label and area) instead of links.
new_quests.tsv holds our own entries (65000 and up), which the client doesn't have.
rewrites.tsv replaces the title, summary and text of entries that describe another quest; link_fixes.tsv corrects wrong
links in the client's own text.
Targets on maps the client navigation doesn't know (navi_maps.txt, from navi_maps.py: most instances, some
interiors) are always plain text: the client can't route there.
--check validates the guides and prints what would change, without writing.
--validate FILE... checks only those guide files and prints their lines as the player will read them (for reviewers).
"""
import collections
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import npcscan  # noqa: E402
KIT = os.path.join(HERE, '..', 'client_kit')
TARGETS = ['OngoingQuestInfoList_True', 'OngoingQuestInfoList']
GUIDE_COLOR = '^1d6b3a'
RESET = '^000000'
# Windows-1252 symbols the English translation left in the CP949 text (the client can't draw them) -> readable ones
STRAY = {'\udcbb': '-', '\udca4': '*', '\udcb0': '°', '\udc85': '...', '\udcad': '', '\udcf8': 'o', '\udcf6': 'o',
         '\udcf1': 'n'}


def navi_maps():
    """Maps the client navigation can route to (navi_maps.txt)."""
    return {l.strip() for l in open(os.path.join(HERE, 'navi_maps.txt'), encoding='utf-8')
            if l.strip() and not l.startswith('#')}


def lua_unescape(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c != '\\':
            out.append(c)
            i += 1
            continue
        n = s[i + 1]
        if n.isdigit():
            j = i + 1
            while j < len(s) and j < i + 4 and s[j].isdigit():
                j += 1
            out.append(chr(int(s[i + 1:j])))
            i = j
            continue
        out.append({'n': '\n', 'r': '\r', 't': '\t', '\n': '\n'}.get(n, n))
        i += 2
    return ''.join(out)


def lua_quote(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r') + '"'


def read_descriptions(path):
    """{quest: [description lines]} from a built Lua file (CP949, %q strings)."""
    text = open(path, 'rb').read().decode('cp949', errors='surrogateescape')   # a few stray bytes exist
    out = {}
    for m in re.finditer(r'\n\tT\[(\d+)\] = \{\n(?:\t\tCoolTimeQuest = \d+,\n)?\t\tDescription = \{\n(.*?)\n\t\t\}', text, re.S):
        out[int(m.group(1))] = [lua_unescape(s) for s in re.findall(r'"((?:[^"\\]|\\.|\\\n)*)"', m.group(2))]
    return out


def read_link_fixes():
    """{quest: [(old target, new target)]} from link_fixes.tsv: wrong links in the client's own quest text."""
    out = collections.defaultdict(list)
    for line in open(os.path.join(HERE, 'link_fixes.tsv'), encoding='utf-8').read().splitlines()[1:]:
        q, old, new = line.split('\t')[:3]
        out[int(q)].append((old, new))
    return out


def read_rewrites():
    """{quest: {field: value}} from rewrites.tsv: whole client entries that describe another quest. kRO gave some
    quest IDs to newer quests; this server still uses them for the old ones. False removes a field."""
    out = {}
    for line in open(os.path.join(HERE, 'rewrites.tsv'), encoding='utf-8').read().splitlines()[1:]:
        q, title, summary, description = line.split('\t')
        standby = title.startswith('[Standby]')
        out[int(q)] = {'Title': title, 'Summary': summary, 'Description': [description],
                       'IconName': 'ico_dq.bmp' if standby else 'ico_nq.bmp', 'CoolTimeQuest': 1 if standby else False}
    return out


def read_new_quests():
    """{quest: {field: value}} from new_quests.tsv: our own entries, for older quests that only use a variable
    (npc/custom/metaling/quest_log.txt). New tells build.lua to create the entry."""
    out = {}
    for line in open(os.path.join(HERE, 'new_quests.tsv'), encoding='utf-8').read().splitlines()[1:]:
        q, title, summary, description = line.split('\t')
        out[int(q)] = {'Title': title, 'Summary': summary, 'Description': [description], 'IconName': 'ico_nq.bmp',
                       'New': True}
    return out


_ITEM_NAMES = {}


def item_names(root=None):
    """{item ID: Name} from the renewal item DB (db/re/item_db_*.yml), the names the client shows too."""
    if not _ITEM_NAMES:
        import yaml
        root = root or os.getcwd()
        for path in sorted(glob.glob(os.path.join(root, 'db', 're', 'item_db_*.yml'))):
            iid = None
            for line in open(path, encoding='utf-8'):
                m = re.match(r'  - Id: (\d+)\s*(#.*)?$', line)
                if m:
                    iid = int(m.group(1))
                elif iid is not None and line.startswith('    Name: '):
                    _ITEM_NAMES[iid] = str(yaml.safe_load(line[10:]))
                    iid = None
    return _ITEM_NAMES


def item_problem(r):
    """What is wrong with an item row (label "<ID> <Name>" or "zeny", text = count), or None."""
    label, count = r.get('label', ''), r.get('text', '')
    if not count.isdigit() or int(count) < 1:
        return f'item row needs a count above 0 in text, not {count!r}'
    if label == 'zeny':
        return None
    if any(ch in label for ch in '[]<>'):
        return 'label must not contain [ ] < >'
    m = re.match(r'(\d+) (.+)$', label)
    if not m:
        return f'item row label must be "<item ID> <Name>" or "zeny", not {label!r}'
    name = item_names().get(int(m.group(1)))
    if name is None:
        return f'item {m.group(1)} is not in the item DB'
    if name != m.group(2):
        return f'item {m.group(1)} is named {name!r} in the item DB, not {m.group(2)!r}'
    return None


def bring_line(items):
    """The Bring: line of a quest's item rows, in row order."""
    out = []
    for r in items:
        n = f"{int(r['text']):,}"
        if r['label'] == 'zeny':
            out.append(f'{n} zeny')
        else:
            iid = r['label'].split(' ', 1)[0]
            out.append(f"{n} <ITEM>[{item_names()[int(iid)]}]<INFO>{iid}</INFO></ITEM>")
    return f'{GUIDE_COLOR}Bring:{RESET} ' + ', '.join(out)


def built_new(target):
    """The new_quests.tsv IDs the last run wrote for this target: the build in out/ may already have them."""
    path = os.path.join(KIT, 'forced', target + '.lua')
    if not os.path.exists(path):
        return set()
    return {int(q) for q in re.findall(r'\n\t\[(\d+)\] = \{(?:(?!\n\t\[).)*?, New = true \}', open(path, encoding='utf-8').read(), re.S)}


def fix_links(q, lines, fixes, target):
    """The description lines with their wrong links corrected (they may be already, in the last build)."""
    for old, new in fixes:
        if any(f'<INFO>{old},' in s for s in lines):
            lines = [s.replace(f'<INFO>{old},', f'<INFO>{new},') for s in lines]
        elif not any(f'<INFO>{new},' in s for s in lines):
            print(f'  warning: {target} quest {q} has no link to {old}; check link_fixes.tsv')
    return lines


def read_guides(paths=None):
    rows, problems = [], []
    for path in paths or sorted(glob.glob(os.path.join(HERE, 'guides', '*.tsv'))):
        lines = open(path, encoding='utf-8').read().splitlines()
        cols = lines[0].split('\t')
        for no, line in enumerate(lines[1:], 2):
            r = dict(zip(cols, line.split('\t')))
            r['where'] = f'{os.path.basename(path)}:{no}'
            a = r.get('action', '')
            if a == 'review':
                problems.append(f"{r['where']}: quest {r['quest']} still marked review")
            elif a == 'link':
                if not (r.get('label') and r.get('map') and r.get('x', '').isdigit() and r.get('y', '').isdigit()):
                    problems.append(f"{r['where']}: link row needs label, map, x, y")
                if any(ch in r.get('label', '') for ch in '[]<>'):
                    problems.append(f"{r['where']}: label must not contain [ ] < >")
            elif a in ('req', 'note'):
                if not r.get('text'):
                    problems.append(f"{r['where']}: {a} row needs text")
            elif a == 'item':
                p = item_problem(r)
                if p:
                    problems.append(f"{r['where']}: {p}")
            elif a != 'skip':
                problems.append(f"{r['where']}: unknown action {a!r}")
            rows.append(r)
    # a quest guided in two files would get its lines twice
    owner = {}
    for r in rows:
        if r.get('action') in ('link', 'req', 'note', 'item'):
            f = r['where'].split(':')[0]
            if owner.setdefault(r['quest'], f) != f:
                problems.append(f"{r['where']}: quest {r['quest']} is also guided in {owner[r['quest']]}")
    problems += check_targets([r for r in rows if r.get('action') == 'link'])
    return rows, problems


def check_targets(links):
    """Every link must point at a placed NPC (within 5 cells) or at least at a walkable cell of a known map."""
    root = os.getcwd()
    files = [l.split('\t')[2].strip() for l in
             open(os.path.join(root, 'tools/metaling/proofread/work/files.tsv')).read().splitlines()[1:]]
    by_map, _ = npcscan.scan(root, files)
    good = [r for r in links if r.get('x', '').isdigit() and r.get('y', '').isdigit()]
    cells = npcscan.load_cells(root, {r['map'] for r in good})
    problems = []
    for r in good:
        x, y = int(r['x']), int(r['y'])
        near = any(max(abs(n.x - x), abs(n.y - y)) <= 5 for n in by_map.get(r['map'], []))
        if r['map'] not in cells:
            problems.append(f"{r['where']}: map {r['map']} is not in the map cache")
        elif not near and not npcscan.walkable(cells, r['map'], x, y):
            problems.append(f"{r['where']}: {r['map']},{x},{y} is neither near an NPC nor walkable")
        elif not near:
            r['_far'] = True
    known = navi_maps()
    plain = [r for r in good if r['map'] not in known]
    if plain:
        print(f'note: {len(plain)} link(s) target maps the client navigation does not know; they are written as plain '
              f'text, so their area words must say how to get there:')
        for r in plain:
            print(f"  {r['where']}: quest {r['quest']} [{r['label']}] {r['map']},{r['x']},{r['y']}")
    far = [r for r in good if r.get('_far')]
    if far:
        print(f'note: {len(far)} link(s) point at a walkable cell with no NPC within 5 cells (fine for search spots '
              f'and walk-in triggers; check the others):')
        for r in far:
            print(f"  {r['where']}: quest {r['quest']} [{r['label']}] {r['map']},{r['x']},{r['y']}")
    return problems


def guide_lines(rows, hidden_links):
    known = navi_maps()
    # The client finds no route to a cell nobody can stand on (seen in game, 2026-12-23), and many NPCs are on one
    # (counters, furniture, statues): link the nearest walkable cell. The guides keep the NPC's own position.
    links = [r for r in rows if r['action'] == 'link' and r['map'] in known]
    cells = npcscan.load_cells(os.getcwd(), {r['map'] for r in links})
    spot, moved = {}, 0
    for r in links:
        at = (r['map'], int(r['x']), int(r['y']))
        if at not in spot:
            spot[at] = npcscan.standable(cells, *at)
            if not spot[at]:
                print(f"note: {r['where']}: no walkable cell near {at}; the link may not navigate")
                spot[at] = at[1:]
        moved += spot[at] != at[1:]
    print(f'{moved} link(s) moved to the nearest walkable cell')
    by_quest = collections.OrderedDict()
    for r in rows:
        if r['action'] in ('link', 'req', 'note', 'item'):
            by_quest.setdefault(int(r['quest']), []).append(r)
    out = {}
    for q, rs in by_quest.items():
        verbs = collections.OrderedDict()
        for r in rs:
            if r['action'] == 'link':
                verbs.setdefault(r.get('text') or 'Talk to', []).append(r)
        lines = []
        for verb, links in verbs.items():
            items = []
            for i, r in enumerate(links):
                if (r.get('invisible') == 'Y' and not hidden_links) or r['map'] not in known:
                    item = r['label']
                else:
                    x, y = spot[r['map'], int(r['x']), int(r['y'])]
                    item = f"<NAVI>[{r['label']}]<INFO>{r['map']},{x},{y},0,101,0</INFO></NAVI>"
                # an area shared by the next link is said once, after the last of them
                shared = i + 1 < len(links) and links[i + 1].get('area') == r.get('area')
                items.append(item + (' ' + r['area'] if r.get('area') and not shared else ''))
            lines.append(f'{GUIDE_COLOR}{verb}:{RESET} ' + ', '.join(items))
        bring = [r for r in rs if r['action'] == 'item']
        if bring:
            lines.append(bring_line(bring))
        for r in rs:
            if r['action'] in ('req', 'note'):
                lines.append(f"{GUIDE_COLOR}{'Requires' if r['action'] == 'req' else 'Note'}:{RESET} {r['text']}")
        out[q] = lines
    return out


def main():
    if '--validate' in sys.argv:
        paths = sys.argv[sys.argv.index('--validate') + 1:]
        rows, problems = read_guides(paths)
        print('\n'.join(problems) or 'no problems')
        for q, lines in guide_lines(rows, True).items():
            print(q)
            for line in lines:
                print('   ', re.sub(r'<INFO>[^<]*</INFO>|</?NAVI>|</?ITEM>|\^[0-9a-fA-F]{6}', '', line))
        sys.exit(1 if problems else 0)
    hidden_links = '--no-hidden-links' not in sys.argv
    check = '--check' in sys.argv
    rows, problems = read_guides()
    if problems:
        print('\n'.join(problems))
        sys.exit(f'{len(problems)} problem(s); nothing written')
    extra = guide_lines(rows, hidden_links)
    fixes = read_link_fixes()
    rewrites = read_rewrites()
    new_quests = read_new_quests()
    for target in TARGETS:
        desc = read_descriptions(os.path.join(KIT, 'out', target + '.lua'))
        clash = [q for q in new_quests if q in desc and desc[q][0] != new_quests[q]['Description'][0]
                 and q not in built_new(target)]
        if clash:
            sys.exit(f'{target}: new_quests.tsv IDs the client already uses: {clash}')
        for q, fields in new_quests.items():
            desc[q] = list(fields['Description'])
        for q in set(rewrites) & set(desc):
            desc[q] = list(rewrites[q]['Description'])
        forced, missing = {}, []
        for q, lines in sorted(extra.items()):
            if q not in desc:
                missing.append(q)
                continue
            base = [''.join(STRAY.get(c, c) for c in s) for s in desc[q] if not s.startswith(GUIDE_COLOR)]
            if any(re.search(r'[\udc80-\udcff]', s) for s in base):
                sys.exit(f'{target} quest {q}: its text has bytes that are not CP949; fix it in the client first')
            forced[q] = fix_links(q, base, fixes.get(q, []), target) + lines
        # quests guided before but no longer: restore their original text
        for q, lines in desc.items():
            if q not in extra and any(s.startswith(GUIDE_COLOR) for s in lines):
                forced[q] = [s for s in lines if not s.startswith(GUIDE_COLOR)]
        guided = len(forced)
        for q in sorted(fixes):
            if q in desc and q not in extra:
                forced[q] = fix_links(q, forced.get(q, desc[q]), fixes[q], target)
        for q in set(rewrites) & set(desc):
            forced.setdefault(q, desc[q])
        for q in new_quests:
            forced.setdefault(q, desc[q])
        print(f'{target}: {guided} quests get guide lines; {len(missing)} guided quests not in this file')
        if check:
            for q in list(forced)[:3]:
                print(f'  {q}:', ' | '.join(forced[q][-3:]))
            continue
        path = os.path.join(KIT, 'forced', target + '.lua')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write('-- GENERATED by rAthena tools/metaling/questnav/gen_client.py from its guides/*.tsv: quest guidance\n'
                     '-- lines added to the quest window. Applied by build.lua (FORCE=...). Do not edit; edit the guides.\n'
                     'return { QuestInfoList = {\n')
            for q, lines in sorted(forced.items()):
                fh.write(f'\t[{q}] = {{ Description = {{\n')
                for s in lines:
                    fh.write(f'\t\t{lua_quote(s)},\n')
                fh.write('\t}')
                for field, v in {**rewrites.get(q, {}), **new_quests.get(q, {})}.items():
                    if field != 'Description':
                        fh.write(f', {field} = ' + (str(v).lower() if isinstance(v, bool) else str(v) if v == 1 else lua_quote(v)))
                fh.write(' },\n')
            fh.write('} }\n')
        # every character must survive the CP949 conversion in rebuild.sh
        open(path, encoding='utf-8').read().encode('cp949')
        print(f'  wrote {path}')


if __name__ == '__main__':
    main()
