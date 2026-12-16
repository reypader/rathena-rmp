"""Validate (and with --apply, apply) proposal TSVs.
Usage: apply.py ROOT [--apply] [--include-unsure] TSV...  Rows with empty `new` are never applied."""
import sys, os, csv, re, collections
args = sys.argv[1:]; root = args.pop(0)
do_apply = '--apply' in args; unsure = '--include-unsure' in args
tsvs = [a for a in args if not a.startswith('--')]
STR = re.compile(r'"(?:[^"\\]|\\.)*"')
cache, bad, ok, skipped = {}, [], collections.Counter(), collections.Counter()
edits = collections.defaultdict(list)
for t in tsvs:
    for n, r in enumerate(csv.DictReader(open(t, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE), 2):
        where = f'{os.path.basename(t)}:{n}'
        try:
            f, ln, old, new = r['file'], int(r['line']), r['old'], r['new']
        except (KeyError, ValueError, TypeError):
            bad.append((where, 'malformed row', r)); continue
        if f not in cache: cache[f] = open(os.path.join(root, f), encoding='utf-8', errors='surrogateescape', newline='').read().split('\n')
        L = cache[f]
        if not (1 <= ln <= len(L)): bad.append((where, 'line out of range', r)); continue
        line = L[ln - 1]
        if not new: skipped['flag (no new)'] += 1; continue
        if r['confidence'] != 'sure' and not unsure: skipped['unsure'] += 1; continue
        if old == new: bad.append((where, 'old == new', r)); continue
        if line.count(old) != 1: bad.append((where, f'old occurs {line.count(old)}x on line', r)); continue
        pos = line.index(old)
        if not any(m.start() < pos and pos + len(old) <= m.end() for m in STR.finditer(line)):
            bad.append((where, 'old not inside a string literal', r)); continue
        if re.findall(r'\^[0-9A-Fa-f]{6}', old) != re.findall(r'\^[0-9A-Fa-f]{6}', new):
            bad.append((where, 'color codes changed', r)); continue
        edits[(f, ln)].append((old, new)); ok[r['category']] += 1
for (f, ln), es in edits.items():
    line = cache[f][ln - 1]
    for old, new in es:
        if line.count(old) != 1: bad.append((f'{f}:{ln}', 'conflicts with another edit on the line', {'old': old, 'new': new})); continue
        line = line.replace(old, new)
    cache[f][ln - 1] = line
print('valid by category:', dict(ok)); print('skipped:', dict(skipped)); print('rejected:', len(bad))
for w, why, r in bad: print(f'  {w}: {why}: {r.get("old")!r} -> {r.get("new")!r}')
if do_apply:
    for f in {f for f, _ in edits}:
        open(os.path.join(root, f), 'w', encoding='utf-8', errors='surrogateescape', newline='').write('\n'.join(cache[f]))
    print('applied to', len({f for f, _ in edits}), 'files')
