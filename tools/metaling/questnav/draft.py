#!/usr/bin/env python3
"""Draft a quest guide file for one region (milestone step 4).

    tools/metaling/.venv/bin/python -I tools/metaling/questnav/draft.py NAME SCRIPT [SCRIPT...] [--client LUA] [--force]

Writes tools/metaling/questnav/guides/NAME.tsv with one row per link target of every quest step the scripts use.
The file is meant to be reviewed and edited by hand, then turned into client quest text by gen_client.py. It refuses
to overwrite an existing guide unless --force is given.

Columns:
  quest   quest ID
  action  link: add a link to this target; req: add the text as a requirement line; skip: nothing;
          item: an item the step takes (items.py drafts these), shown on one "Bring:" line with item tooltip links;
          review: undecided (gen_client.py refuses the file while any are left)
  label   link text, the NPC's display name by default
  map, x, y   link target
  area    where it is, in words ("in the north of Port Malaya"); shown after the link
  text    for link rows: the verb in front of the link ("Talk to", "Report to", "Search"); links of one quest
          with the same verb share a line. For req rows: the requirement.
  For item rows: label is "<item ID> <Name>" with the item DB's Name ("7097 Patrol Log") or "zeny", and text is the
  count. map, x, y and area stay empty.
  The rest is for the reviewer and ignored: kind, client (linked / no link), title, summary, description, npc,
  invisible, evidence (file:line in the scripts that backs a row the reviewer added or changed).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import npcscan  # noqa: E402

ROOT = os.getcwd()
CLIENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'client_kit', 'out', 'OngoingQuestInfoList_True.lua')
COLS = ['quest', 'action', 'label', 'map', 'x', 'y', 'area', 'text',
        'kind', 'client', 'title', 'summary', 'description', 'npc', 'invisible', 'evidence']
GM_MAPS = {'sec_in02', 'sec_pri'}     # GM rooms: test and admin NPCs, never a link target
INDOOR = re.compile(r'_in\d*$|_in\d|^in_|_i?n_|_house')


def map_names():
    """Client map names; a one-word name gets its region in front ("Forest" -> "Port Malaya Forest")."""
    names = {}
    for line in open(os.path.join(ROOT, 'tools/metaling/proofread/work/ref/maps.tsv'), encoding='utf-8'):
        r = line.rstrip('\n').split('\t') + ['', '']
        if r[0] and r[0] != 'Map':
            name = r[1] or r[0]
            if ' ' not in name and r[2] and r[2] != name:
                name = f'{r[2]} {name}'
            names[r[0]] = name
    return names


def area_words(mp, x, y, boxes, names):
    name = names.get(mp, mp)
    if INDOOR.search(mp):
        return f'indoors ({name})'
    box = boxes.get(mp)
    if not box or (box[2] - box[0] < 50 and box[3] - box[1] < 50):
        return f'in {name}'
    return f'in the {npcscan.area(box, x, y)} of {name}'


def client_quests(path):
    text = open(path, 'rb').read().decode('cp949', errors='replace')
    parts = re.split(r'\n\tT\[(\d+)\] = \{', text)
    out = {}
    for qid, body in zip(parts[1::2], parts[2::2]):
        s = re.search(r'Summary = "(.*)"', body)
        d = re.search(r'Description = \{\s*(.*?)\s*\},', body, re.S)
        out[int(qid)] = {
            'summary': s.group(1) if s else '',
            'description': re.sub(r'\s*\n\s*', ' ', d.group(1)) if d else '',
            'linked': '<NAVI>' in body,
            'cooldown': bool(re.search(r'CoolTimeQuest = [1-9]', body)),
        }
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    force = '--force' in sys.argv
    client_path = CLIENT
    if '--client' in sys.argv:
        client_path = sys.argv[sys.argv.index('--client') + 1]
        args.remove(client_path)
    if len(args) < 2:
        sys.exit(__doc__)
    name, scripts = args[0], args[1:]
    out = os.path.join(HERE, 'guides', name + '.tsv')
    if os.path.exists(out) and not force:
        sys.exit(f'{out} exists (hand-edited?); use --force to overwrite')

    files = [l.split('\t')[2].strip() for l in
             open(os.path.join(ROOT, 'tools/metaling/proofread/work/files.tsv')).read().splitlines()[1:]]
    _, enders = npcscan.scan(ROOT, files)
    client = client_quests(client_path)
    titles, timelimit, cur = {}, set(), None
    for line in open(os.path.join(ROOT, 'db/re/quest_db.yml'), encoding='utf-8'):
        m = re.match(r'\s*- Id: (\d+)', line)
        if m:
            cur = int(m.group(1))
        m = re.match(r'\s+Title: (.*)', line)
        if m and cur:
            titles[cur] = m.group(1).split(' # ')[0].strip().strip('"')
        if re.match(r'\s+TimeLimit:', line):
            timelimit.add(cur)

    used = set()
    qref = re.compile(r'\b(?:setquest|changequest|completequest|erasequest|checkquest|isbegin_quest)\b\s*\(?\s*([^;]*)')
    for f in scripts:
        for line in open(os.path.join(ROOT, f), encoding='utf-8', errors='replace'):
            for m in qref.finditer(line.split('//')[0]):
                used.update(int(n) for n in re.findall(r'(?<![\w.$@])(\d{3,})(?![\w+*-])', m.group(1)))
    used &= set(titles)

    # quests another guide already covers are skipped here (gen_client.py refuses a quest guided twice)
    import glob
    elsewhere = {}
    for g in glob.glob(os.path.join(HERE, 'guides', '*.tsv')):
        if os.path.abspath(g) == os.path.abspath(out):
            continue
        for line in open(g, encoding='utf-8').read().splitlines()[1:]:
            r = line.split('\t')
            if len(r) > 1 and r[1] in ('link', 'req', 'note', 'review'):
                elsewhere[int(r[0])] = os.path.basename(g)

    wanted_maps = {n.map for q in used for n in enders.get(q, [])}
    boxes = npcscan.map_sizes(ROOT, wanted_maps)
    names = map_names()
    rows = []
    for q in sorted(used):
        c = client.get(q, {'summary': '', 'description': '', 'linked': False, 'cooldown': False})
        kind = 'cooldown' if q in timelimit or c['cooldown'] else 'step'
        state = 'linked' if c['linked'] else 'no link'
        e = [n for n in enders.get(q, []) if n.map not in GM_MAPS]
        base = {'quest': q, 'kind': kind, 'client': state, 'title': titles.get(q, ''),
                'summary': c['summary'], 'description': c['description']}
        if q in elsewhere:
            rows.append(dict(base, action='skip', text=f'guided in {elsewhere[q]}'))
            continue
        if kind == 'cooldown' or c['linked']:
            rows.append(dict(base, action='skip'))
            continue
        if not e:
            rows.append(dict(base, action='review', text='no NPC ends this step in the scripts'))
            continue
        action = 'link' if len(e) <= 3 else 'review'
        for n in e:
            label = n.label if n.label and not n.label.startswith('?') else ''
            rows.append(dict(base, action=action if label else 'review', label=label, map=n.map, x=n.x, y=n.y,
                             area=area_words(n.map, n.x, n.y, boxes, names), npc=n.name,
                             text='Search' if n.invisible else 'Talk to',
                             invisible='Y' if n.invisible else ''))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write('\t'.join(COLS) + '\n')
        for r in rows:
            fh.write('\t'.join(str(r.get(k, '')).replace('\t', ' ') for k in COLS) + '\n')
    acts = {}
    for r in rows:
        acts[r['action']] = acts.get(r['action'], 0) + 1
    print(f'{out}: {len(rows)} rows, {len(used)} quests;', ', '.join(f'{k} {v}' for k, v in sorted(acts.items())))


if __name__ == '__main__':
    main()
