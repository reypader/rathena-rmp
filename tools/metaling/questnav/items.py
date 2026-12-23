#!/usr/bin/env python3
"""Draft item rows for one guide: what each quest step takes when it ends (milestone step 4, item requirements).

    tools/metaling/.venv/bin/python -I tools/metaling/questnav/items.py GUIDE [--dry-run]
    tools/metaling/.venv/bin/python -I tools/metaling/questnav/items.py --unclaimed GUIDE...

For every quest that guides/GUIDE.tsv guides (it has a link, req or note row there), or lists only as skip while no
other guide lists it (most such quests were linked in the client already; cooldown markers are left out), finds each literal
`changequest Q` / `completequest Q` / `erasequest Q` in the loaded scripts and reads the code around it: back to the start of its
branch (another quest command, a `case`, a label or a header, at most 40 lines) and on to the end of the dialog
(`close`, `end`, `return`, at most 10 lines). There it collects `delitem` and `countitem` comparisons with literal
items and counts, and Zeny payments. Each item becomes an `item` row (see draft.py), inserted after the quest's
last row; anything it cannot read (a variable item or count, counts that differ between branches) becomes a `review`
row whose label starts with "item: ", for the reviewer to settle.

Left alone: quests that already have an item row, or a skip/review row with an item label (so a rerun adds nothing,
and an item row the reviewer turned into `skip` stays dropped), and quests whose client text already has an item
tooltip link for every item found (and takes no Zeny). --dry-run prints the new rows instead of writing them.
--unclaimed lists, for the review's step 3, the `delitem` lines of the guides' scripts (files with a quest command for
one of their quests) that no guide's `evidence` names, each with the nearest quest command above it and the guides that
list that quest (left out when that quest's client text links the item already). Most belong to other guides, or are crafting or shops; the rest are steps the scan missed.
Quest steps ended through a variable ID (`callsub L_Quest,12073`) are not found; see HANDOFF.md.
"""
import collections
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_client  # noqa: E402

ROOT = os.getcwd()
ENDER = re.compile(r'\b(changequest|completequest|erasequest)\b\s*\(?\s*(\d{3,})\b')
QUESTCMD = re.compile(r'\b(setquest|changequest|completequest|erasequest|checkquest|isbegin_quest)\b')
STOP = re.compile(r'^\s*(case\s+[^:]+:|default\s*:|[A-Za-z_][A-Za-z0-9_]*:\s*$|function\b)|^[^\t/ ].*\t(script|duplicate)')
BOOKKEEPING = re.compile(r'^\s*((setquest|changequest|completequest|erasequest)\b[^;{}]*;\s*)+$')
END = re.compile(r'\b(close|end|return|close2|close3)\s*;')
ITEM = r'([0-9]+|[A-Z][A-Za-z0-9_]*)'
DELITEM = re.compile(r'\bdelitem\b\s*\(?\s*([^,;)]+?)\s*,\s*([^,;)]+?)\s*[,;)]')
COUNTITEM = re.compile(r'\bcountitem\s*\(\s*([^)]+?)\s*\)\s*(<=|>=|==|!=|<|>)?\s*(\d+)?')
ZENY = re.compile(r'\bZeny\s*-=\s*(\w+)|\bset\s+Zeny\s*,\s*Zeny\s*-\s*(\w+)|\bZeny\s*=\s*Zeny\s*-\s*(\w+)'
                  r'|\bZeny\s*<\s*(\w+)')


def aegis_ids():
    """{AegisName: item ID} from the renewal item DB."""
    out = {}
    for path in sorted(glob.glob(os.path.join(ROOT, 'db', 're', 'item_db_*.yml'))):
        iid = None
        for line in open(path, encoding='utf-8'):
            m = re.match(r'  - Id: (\d+)\s*(#.*)?$', line)
            if m:
                iid = int(m.group(1))
            elif iid is not None and line.startswith('    AegisName: '):
                out[line[15:].strip()] = iid
                iid = None
    return out


def loaded_files():
    return [l.split('\t')[2].strip() for l in
            open(os.path.join(ROOT, 'tools/metaling/proofread/work/files.tsv')).read().splitlines()[1:]]


def needed(op, n):
    """How many countitem(X) <op> n asks for, or None when the comparison doesn't say."""
    n = int(n)
    return {'<': n, '>=': n, '>': n + 1, '<=': n + 1}.get(op)


def code_of(line):
    """The line without comments and string literals (braces in dialog text don't count)."""
    return re.sub(r'"(?:[^"\\]|\\.)*"', '""', line.split('//')[0])


def scan_block(lines, i, quest):
    """The code around the ender on line i: [(kind, item or expression, count or None, line no)]. Walking back, lines
    inside blocks that closed before the ender (other branches) are left out; the condition that opens such a block
    (`if (countitem(X) < 10) { ... close; }`) is kept."""
    # the quest commands written next to the ender (setquest A; erasequest Q; setquest B;) are one change
    a = b = i
    while a > 0 and BOOKKEEPING.match(code_of(lines[a - 1])):
        a -= 1
    while b + 1 < len(lines) and BOOKKEEPING.match(code_of(lines[b + 1])):
        b += 1
    keep = list(range(a, b + 1))
    depth = 0
    for j in range(a - 1, max(-1, a - 41), -1):
        code = code_of(lines[j])
        for ch in reversed(code):
            if ch == '}':
                depth += 1
            elif ch == '{':
                depth = max(0, depth - 1)
        if depth:
            continue
        if STOP.search(lines[j]):
            break
        if QUESTCMD.search(code):
            if re.search(rf'\b{quest}\b', code):
                keep.append(j)
            break
        keep.append(j)
    # walking on: stop at the end of the dialog, or where the ender's own block closes (the next branch begins)
    depth = 0
    for j in range(b, min(len(lines), b + 11)):
        code = code_of(lines[j])
        if j > b and (QUESTCMD.search(code) or STOP.search(lines[j])):
            break
        if j > b:
            for ch in code:
                depth += {'{': 1, '}': -1}.get(ch, 0)
                if depth < 0:
                    break
            if depth < 0:
                break
        keep.append(j)
        if END.search(code):
            break
    found = []
    for j in sorted(set(keep)):
        code = code_of(lines[j])
        if re.match(r'\s*mes\b', code):
            continue
        for m in DELITEM.finditer(code):
            found.append(('del', m.group(1), m.group(2), j + 1))
        for m in COUNTITEM.finditer(code):
            found.append(('count', m.group(1), (m.group(2), m.group(3)), j + 1))
        for m in ZENY.finditer(code):
            found.append(('zeny', 'zeny', next(g for g in m.groups() if g), j + 1))
    return found


def collect(files, quests, aegis):
    """{quest: {key: {'counts': set, 'where': [file:line], 'raw': str}}} where key is an item ID, 'zeny' or a
    raw expression the scanner couldn't read."""
    out = collections.defaultdict(lambda: collections.defaultdict(lambda: {'counts': set(), 'where': [], 'raw': ''}))
    for f in files:
        lines = open(os.path.join(ROOT, f), encoding='latin-1').read().split('\n')
        for i, line in enumerate(lines):
            for m in ENDER.finditer(line.split('//')[0]):
                q = int(m.group(2))
                if q not in quests:
                    continue
                for kind, what, count, no in scan_block(lines, i, q):
                    if kind == 'count':
                        op, n = count
                        if op is None or n is None:
                            continue        # countitem(X) used as a number, or with a variable: delitem says more
                        count = needed(op, n)
                        if count is None:
                            continue        # == / != tests: whether the player still has it, not how many
                    key = what if what == 'zeny' else (int(what) if what.isdigit() else aegis.get(what, what))
                    if isinstance(key, str) and key != 'zeny' or not str(count).isdigit():
                        key = f'{kind} {what},{count}' if kind != 'count' else f'countitem({what})'
                        count = None
                    e = out[q][key]
                    if count is not None:
                        e['counts'].add(int(count))
                    e['where'].append(f'{f}:{no}')
                    e['raw'] = what
    return out


def guide_rows(name):
    path = os.path.join(HERE, 'guides', name + '.tsv')
    text = open(path, encoding='utf-8').read().splitlines()
    cols = text[0].split('\t')
    return [dict(zip(cols, l.split('\t'))) for l in text[1:]]


def unclaimed(guides):
    everyone = {os.path.basename(p)[:-4]: guide_rows(os.path.basename(p)[:-4])
                for p in sorted(glob.glob(os.path.join(HERE, 'guides', '*.tsv')))}
    claimed, owners = set(), collections.defaultdict(set)
    for g, rows in everyone.items():
        for r in rows:
            owners[r['quest']].add(g)
            for w in (r.get('evidence') or '').split(','):
                if w.strip():
                    claimed.add(w.strip())
    mine = {r['quest'] for g in guides for r in everyone[g]}
    names, aegis = gen_client.item_names(), aegis_ids()
    desc = gen_client.read_descriptions(os.path.join(gen_client.KIT, 'out', 'OngoingQuestInfoList_True.lua'))
    anycmd = re.compile(QUESTCMD.pattern + r'\s*\(?\s*(\d{3,})')
    for f in loaded_files():
        lines = open(os.path.join(ROOT, f), encoding='latin-1').read().split('\n')
        if not any(m.group(2) in mine for l in lines for m in anycmd.finditer(code_of(l))):
            continue
        for i, line in enumerate(lines):
            code = code_of(line)
            for m in DELITEM.finditer(code):
                if f'{f}:{i + 1}' in claimed:
                    continue
                what = m.group(1)
                iid = int(what) if what.isdigit() else aegis.get(what)
                near = ''
                # the ender usually follows the delitem; else the nearest quest command above it
                c, j = None, i
                for j in range(i + 1, min(len(lines), i + 7)):
                    c = ENDER.search(code_of(lines[j]))
                    if c or END.search(code_of(lines[j])):
                        break
                if not c:
                    for j in range(i, max(-1, i - 80), -1):
                        c = anycmd.search(code_of(lines[j]))
                        if c:
                            break
                if c:
                    q = c.group(2)
                    if iid and f'<INFO>{iid}</INFO></ITEM>' in ' '.join(desc.get(int(q), [])):
                        continue        # the quest's client text links the item already
                    near = f'{c.group(1)} {q} (line {j + 1}; {",".join(sorted(owners.get(q, ()))) or "no guide"})'
                name = names.get(iid, what) if iid else what
                print(f'{f}:{i + 1}\tdelitem {name},{m.group(2)}\t{near or "no quest command within 80 lines"}')


def main():
    if '--unclaimed' in sys.argv:
        return unclaimed([a for a in sys.argv[1:] if not a.startswith('--')])
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 1:
        sys.exit(__doc__)
    dry = '--dry-run' in sys.argv
    path = os.path.join(HERE, 'guides', args[0] + '.tsv')
    text = open(path, encoding='utf-8').read().splitlines()
    cols = text[0].split('\t')
    rows = [dict(zip(cols, l.split('\t'))) for l in text[1:]]
    if 'evidence' not in cols:          # the first guides (malaya, lasagna) predate the column
        cols.append('evidence')
        text[0] += '\tevidence'
    item_label = re.compile(r'^(\d+ |zeny$|item: )')
    done = {r['quest'] for r in rows if r['action'] == 'item' or
            (r['action'] in ('skip', 'review') and item_label.match(r.get('label', '')))}
    owned = {int(r['quest']) for r in rows if r['action'] in ('link', 'req', 'note') and r['quest'] not in done}
    # quests this guide lists only as skip (most: the client linked them already) are its too, unless another guide
    # lists them; cooldown markers never take items
    elsewhere = set()
    for other in glob.glob(os.path.join(HERE, 'guides', '*.tsv')):
        if os.path.abspath(other) != os.path.abspath(path):
            elsewhere |= {l.split('\t', 1)[0] for l in open(other, encoding='utf-8').read().splitlines()[1:]}
    listed = collections.defaultdict(set)
    for r in rows:
        listed[r['quest']].add(r['action'])
    owned |= {int(q) for q, acts in listed.items() if acts == {'skip'} and q not in elsewhere and q not in done
              and next(r for r in rows if r['quest'] == q).get('kind') != 'cooldown'}
    names, aegis = gen_client.item_names(), aegis_ids()
    desc = gen_client.read_descriptions(os.path.join(gen_client.KIT, 'out', 'OngoingQuestInfoList_True.lua'))
    found = collect(loaded_files(), owned, aegis)
    new = collections.defaultdict(list)
    for q in sorted(found):
        text_q = ' '.join(s for s in desc.get(q, []) if not s.startswith(gen_client.GUIDE_COLOR))
        ids = [k for k in found[q] if isinstance(k, int)]
        if ids and len(ids) == len(found[q]) and all(f'<INFO>{k}</INFO></ITEM>' in text_q for k in ids):
            print(f'  {q}: the client text links every item already', file=sys.stderr)
            continue
        first = next(r for r in rows if r['quest'] == str(q))
        # in the order the script takes them (its last mention is usually the delitem), Zeny last
        def order(kv):
            f, no = kv[1]['where'][-1].rsplit(':', 1)
            return (kv[0] == 'zeny', f, int(no))
        for key, e in sorted(found[q].items(), key=order):
            r = dict.fromkeys(cols, '')
            for c in ('kind', 'client', 'title', 'summary', 'description'):
                r[c] = first.get(c, '')
            r.update(quest=str(q), evidence=', '.join(dict.fromkeys(e['where'])))
            if isinstance(key, int) and key not in names:
                r.update(action='review', label=f'item: {key} is not in the item DB', text='')
            elif isinstance(key, int) or key == 'zeny':
                label = f'{key} {names[key]}' if isinstance(key, int) else 'zeny'
                if len(e['counts']) == 1:
                    r.update(action='item', label=label, text=str(next(iter(e['counts']))))
                else:
                    r.update(action='review', label=f'item: {label}',
                             text='counts differ: ' + '/'.join(map(str, sorted(e['counts']))))
            else:
                r.update(action='review', label=f'item: {key}', text='not a literal item or count')
            new[str(q)].append('\t'.join(r[c] for c in cols))
    if dry:
        for q in new:
            print('\n'.join(new[q]))
        return
    out, pending = [text[0]], dict(new)
    for i, (line, r) in enumerate(zip(text[1:], rows)):
        out.append(line)
        last = i + 1 == len(rows) or rows[i + 1]['quest'] != r['quest']
        if last and r['quest'] in pending:
            out.extend(pending.pop(r['quest']))
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(f'{path}: {sum(len(v) for v in new.values())} rows added for {len(new)} quests')


if __name__ == '__main__':
    main()
