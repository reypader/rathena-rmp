"""Split the remaining dialog into agent-sized batches.

Usage (from the repo root, after mkref.py): tools/metaling/.venv/bin/python -I tools/metaling/proofread/plan.py [BUDGET]

Reads work/files.tsv and done.txt, writes work/batches.tsv:
  batch  file  from  to  mes_lines
One batch = one agent. BUDGET is the target number of `mes` lines per batch (default 2800, which
took a Sonnet agent 1-2 minutes and 80-130k tokens in the Eclage pilot). Files are ordered by
region (quests_eclage, cities/eclage and guides_eclage sort together) and packed in that order.
Files bigger than 1.3 x BUDGET are split at NPC header lines into near-equal ranges.
"""
import math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
WORK = os.path.join(HERE, 'work')
BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 2800
HDR = re.compile(r'^(\S+,\d+,\d+,\d+|-|function)\t(script|duplicate|shop)')


def region(path):
    stem = os.path.splitext(os.path.basename(path))[0].lower()
    stem = re.sub(r'^(quests?|guides?|merchants?|instances?)_', '', stem)
    return (stem, path)


def split(path, mes_total):
    lines = open(os.path.join(ROOT, path), encoding='utf-8', errors='replace').read().split('\n')
    n = math.ceil(mes_total / BUDGET)
    cum, c = [], 0
    for l in lines:
        c += 'mes "' in l; cum.append(c)
    bounds = [i + 1 for i, l in enumerate(lines) if HDR.match(l)]
    cuts = []
    for k in range(1, n):
        target = mes_total * k / n
        best = min(bounds, key=lambda b: abs(cum[b - 2] - target) if b > 1 else 1e9)
        if best not in cuts:
            cuts.append(best)
    edges = [1] + sorted(cuts) + [len(lines) + 1]
    return [(a, b - 1, cum[b - 2] - (cum[a - 2] if a > 1 else 0)) for a, b in zip(edges, edges[1:])]


def main():
    done = set()
    if os.path.exists(os.path.join(HERE, 'done.txt')):
        done = {l.split('#')[0].strip() for l in open(os.path.join(HERE, 'done.txt'))} - {''}
    files = []
    for l in list(open(os.path.join(WORK, 'files.tsv')))[1:]:
        mes, total, path = l.rstrip('\n').split('\t')
        if int(mes) > 0 and path not in done:
            files.append((path, int(mes), int(total)))
    files.sort(key=lambda f: region(f[0]))

    batches, cur, cur_mes = [], [], 0
    for path, mes, total in files:
        if mes > BUDGET * 1.3:
            for a, b, m in split(path, mes):
                batches.append([(path, a, b, m)])
            continue
        if cur and cur_mes + mes > BUDGET:
            batches.append(cur); cur, cur_mes = [], 0
        cur.append((path, 1, total, mes)); cur_mes += mes
    if cur:
        batches.append(cur)

    with open(os.path.join(WORK, 'batches.tsv'), 'w') as o:
        o.write('batch\tfile\tfrom\tto\tmes_lines\n')
        for i, b in enumerate(batches, 1):
            for path, a, z, m in b:
                o.write(f'{i:03d}\t{path}\t{a}\t{z}\t{m}\n')
    print(f'{len(files)} files left ({len(done)} done), {sum(f[1] for f in files)} mes lines, '
          f'{len(batches)} batches -> {os.path.join(WORK, "batches.tsv")}')


if __name__ == '__main__':
    main()
