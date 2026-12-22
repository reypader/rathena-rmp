"""Merge agents' proposal TSVs into one review list.

Usage: tools/metaling/.venv/bin/python -I tools/metaling/proofread/merge.py OUT.tsv PROPOSAL.tsv...

Keeps every distinct (file, line, old) row and adds a `source` column naming the proposal file(s).
Rows whose old == new are dropped. Two agents proposing different fixes for the same `old` are
printed as DISAGREE (the first file wins). Overlapping fixes on one line (same typo, different
context) are both kept: apply.py applies the first and reports the other as a conflict.
"""
import csv, os, sys
from collections import Counter

FIELDS = ['file', 'line', 'category', 'confidence', 'old', 'new', 'reason', 'source']
out_path, srcs = sys.argv[1], sys.argv[2:]
out, seen = [], {}
for src in srcs:
    name = os.path.splitext(os.path.basename(src))[0]
    for r in csv.DictReader(open(src, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r.get('old') == r.get('new'):
            continue
        k = (r['file'], r['line'], r['old'])
        if k in seen:
            if seen[k]['new'] != r['new']:
                print('DISAGREE', k[0], k[1], repr(k[2]), '->', repr(seen[k]['new']), '|', repr(r['new']))
            seen[k]['source'] += '+' + name
            continue
        r['source'] = name
        seen[k] = r
        out.append(r)
out.sort(key=lambda r: (r['file'], int(r['line'])))
with open(out_path, 'w', encoding='utf-8') as f:
    f.write('\t'.join(FIELDS) + '\n')
    for r in out:
        f.write('\t'.join((r.get(c) or '').replace('\t', ' ') for c in FIELDS) + '\n')
print(len(out), 'rows:', dict(Counter(r['category'] + '/' + (r['confidence'] if r['new'] else 'flag') for r in out)))
