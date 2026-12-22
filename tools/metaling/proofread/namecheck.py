"""Systematic name check: in each NPC block, compare the names of item/mob IDs the code uses
with the highlighted (color-coded) phrases its dialog shows, and find highlighted phrases that are
item names the client used before it switched to rAthena's names.

Usage (from the repo root, after mkref.py):
  tools/metaling/.venv/bin/python -I tools/metaling/proofread/namecheck.py . tools/metaling/proofread/work/ref \
      NAME_CHANGES.tsv FILE... > candidates.tsv

NAME_CHANGES.tsv: id, client name before, rAthena name. The client kit's gen_rathena_names.py writes it as
tools/metaling/client_kit/out/rathena_names.tsv when run on a build without forced/itemInfo_true.lua (the 2026-12-14
list, translation_kit/out/rathena_names_changes.tsv, was deleted with the old kit).

Output rows are candidates, not fixes: about half are plurals or loose descriptions. It only sees
names that sit next to an ID the code uses or are color-highlighted, so it supplements the agents'
reading and does not replace it."""
import sys, re, os, difflib, csv
root, ref, changes, files = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
def tsv(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
items = {int(r['Id']): r['Name'] for r in tsv(f'{ref}/items.tsv')}
aegis = {r['AegisName']: int(r['Id']) for r in tsv(f'{ref}/items.tsv')}
mobs = {int(r['Id']): r['Name'] for r in tsv(f'{ref}/mobs.tsv')}
cur = {n.lower() for n in items.values()} | {n.lower() for n in mobs.values()}
old = {}
for r in tsv(changes):
    if r['client'].lower() not in cur: old[r['client'].lower()] = (r['id'], r['rathena'])
HDR = re.compile(r'^(\S+,\d+,\d+,\d+|-|function)\t(script|duplicate|shop)')
ITEMCMD = re.compile(r'\b(?:countitem|delitem|getitem|getitem2|rentitem|getnameditem|checkweight|getitembound|countitem2|delitem2)\s*\(?\s*(\d{3,7}|[A-Z][A-Za-z0-9_]+)\b')
MOBCMD = re.compile(r'\b(?:monster|areamonster)\s*\(?\s*"[^"]*",[^;]*?,\s*"[^"]*",\s*(\d{4,5})\b|\bkilledrid\s*==\s*(\d{4,5})')
STR = re.compile(r'"((?:[^"\\]|\\.)*)"')
HL = re.compile(r'\^[0-9A-Fa-f]{6}(.+?)(?=\^[0-9A-Fa-f]{6}|$)')
def norm(s): return re.sub(r'\s+', ' ', s).strip(' .,!?:;\'"').lower()
def depl(s):  # crude singular
    return re.sub(r'(?<=[a-z])(ies)$', 'y', s) if s.endswith('ies') else re.sub(r'(?<=[a-z])s$', '', s)
print('file\tline\tkind\tid\tdb_name\tdialog_text\tratio')
for f in files:
    lines = open(os.path.join(root, f), encoding='utf-8', errors='replace').read().split('\n')
    starts = [i for i, l in enumerate(lines) if HDR.match(l)] + [len(lines)]
    blocks = [(0, starts[0])] + list(zip(starts, starts[1:]))
    for a, b in blocks:
        ids = {}
        phrases = []  # (lineno, phrase)
        for i in range(a, b):
            l = lines[i]
            if l.lstrip().startswith('//'): continue
            for m in ITEMCMD.finditer(l):
                v = m.group(1); iid = int(v) if v.isdigit() else aegis.get(v)
                if iid in items: ids[('item', iid)] = items[iid]
            for m in MOBCMD.finditer(l):
                v = int(m.group(1) or m.group(2))
                if v in mobs: ids[('mob', v)] = mobs[v]
            for s in STR.findall(l):
                for h in HL.findall(s):
                    p = norm(h)
                    if 2 < len(p) < 60: phrases.append((i + 1, p, h.strip()))
                    if p in old or depl(p) in old:
                        oid, new = old.get(p) or old[depl(p)]
                        print(f'{f}\t{i+1}\told_client_name\t{oid}\t{new}\t{h.strip()}\t')
        blocktext = norm(' '.join(' '.join(STR.findall(lines[i])) for i in range(a, b)))
        for (kind, iid), name in ids.items():
            n = name.lower()
            if n in blocktext: continue
            best = max(((max(difflib.SequenceMatcher(None, n, p).ratio(), difflib.SequenceMatcher(None, n, depl(p)).ratio()), ln, raw) for ln, p, raw in phrases), default=None)
            if best and best[0] >= 0.6:
                print(f'{f}\t{best[1]}\t{kind}\t{iid}\t{name}\t{best[2]}\t{best[0]:.2f}')
