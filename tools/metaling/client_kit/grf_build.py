#!/usr/bin/env python3
"""Build out/new.grf: the client download's new.grf (NEW_GRF_ORIG) with every change this kit makes to it.

usage: ../.venv/bin/python -I grf_build.py

Steps, in order, on a copy of NEW_GRF_ORIG:
  1. data\\clientinfo.xml: the login server <address> becomes SERVER_ADDRESS (skipped when that setting is empty).
  2. data\\msgstringtable.csv: the keys in msgstringtable_fill.tsv get our text. Each row names the download's text
     (blank if left out), and the build stops if the download holds something else.
     The .csv is base64 KEY,text; the client reads it, not the .txt copy.
  3. Skill names: out/grf/skillinfolist.lub and skilldescript.lub from `gen_rathena_skills.py build` (run it first).
  4. House spellings (Swordsman, Wootan) in every text file: `gen_spelling_grf.py --install` on the copy.
Every step starts from the download, so the result doesn't depend on what new.grf held before. install.py copies
out/new.grf into the game. Entries are appended (see grf_replace.py), so compare GRFs entry by entry (verify.py),
not byte by byte.
"""
import base64, os, re, shutil, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grf_replace import read_entry, read_table, replace  # noqa: E402
from kitpaths import K, OUT, game, setting  # noqa: E402

SKILLS = 'data\\luafiles514\\lua files\\skillinfoz\\'


def entry(grf, name):
    with open(grf, 'rb') as f:
        _, ents, _ = read_table(f)
        hits = [e for e in ents if e[0].lower() == name.encode('cp949').lower()]
        if len(hits) != 1:
            raise SystemExit(f'{name}: {len(hits)} entries in {grf}')
        return read_entry(f, hits[0])


def clientinfo(grf, address):
    xml = entry(grf, 'data\\clientinfo.xml')
    new, n = re.subn(rb'<address>[^<]*</address>', b'<address>' + address.encode('ascii') + b'</address>', xml)
    if n != 1:
        raise SystemExit(f'clientinfo.xml: {n} <address> elements, expected 1')
    if new != xml:
        replace(grf, b'data\\clientinfo.xml', new)
    print(f'clientinfo.xml: address {address}')


def msgstrings(grf):
    fill = {}
    for line in open(os.path.join(K, 'msgstringtable_fill.tsv'), encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        key, text, *old = line.rstrip('\n').split('\t')
        fill[key.encode('ascii')] = text.encode('cp949'), (old[0] if old else '').encode('cp949')
    csv = entry(grf, 'data\\msgstringtable.csv')
    lines, done = csv.split(b'\n'), set()
    for i, line in enumerate(lines):
        m = re.match(rb'([A-Za-z0-9+/=]+),([A-Za-z0-9+/=]*)(\r?)$', line)
        if not m:
            continue
        key = base64.b64decode(m[1])
        if key in fill:
            text, old = fill[key]
            if base64.b64decode(m[2]) != old:
                raise SystemExit(f'msgstringtable.csv: {key.decode()} has other text in the download; check msgstringtable_fill.tsv')
            lines[i] = m[1] + b',' + base64.b64encode(text) + m[3]
            done.add(key)
    if done != set(fill):
        raise SystemExit(f'msgstringtable.csv: keys not found: {sorted(k.decode() for k in set(fill) - done)}')
    replace(grf, b'data\\msgstringtable.csv', b'\n'.join(lines))
    print(f'msgstringtable.csv: {len(done)} keys set')


def skills(grf):
    for name in ('skillinfolist.lub', 'skilldescript.lub'):
        path = os.path.join(OUT, 'grf', name)
        if not os.path.exists(path):
            raise SystemExit(f'{path} is missing: run gen_rathena_skills.py build first')
        replace(grf, (SKILLS + name).encode('cp949'), open(path, 'rb').read())
    print('skill names: skillinfolist.lub, skilldescript.lub')


def main():
    orig = setting('NEW_GRF_ORIG') or os.path.join(game(), 'new.grf.orig')
    if not os.path.exists(orig):
        raise SystemExit(f'{orig} is missing: run setup.sh')
    os.makedirs(OUT, exist_ok=True)
    out, tmp = os.path.join(OUT, 'new.grf'), os.path.join(OUT, 'new.grf.tmp')
    shutil.copyfile(orig, tmp)
    address = setting('SERVER_ADDRESS')
    if address:
        clientinfo(tmp, address)
    msgstrings(tmp)
    skills(tmp)
    subprocess.run([sys.executable, '-I', os.path.join(K, 'gen_spelling_grf.py'), tmp, '--install'], check=True)
    os.replace(tmp, out)
    print(f'Built {out}')


if __name__ == '__main__':
    main()
