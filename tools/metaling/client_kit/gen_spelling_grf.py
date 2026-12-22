#!/usr/bin/env python3
"""House spellings in new.grf: Swordsman (not Swordman) and Wootan (not Utan), as on the rAthena server.

usage (game closed): ../.venv/bin/python -I gen_spelling_grf.py GRF [--install]

Without --install it only writes the changed files to out/grf_spelling/ and prints the changed lines.
With --install it works on a copy of GRF: every changed file is replaced with grf_replace.py's method, read
back and compared, every other entry is checked to be unchanged, and only then does the copy take GRF's
place. Make a backup first. Rerunning it is harmless (nothing left to change).

Only text players see is touched. Names after "_" (Rising_Swordman, an item key) and upper-case IDs
(JT_SWORDMAN) are left alone. msgstringtable.csv holds base64 text: it is decoded, fixed and encoded again.
data.grf needs no change: new.grf overrides its text. Its navi_link_krpri.lub has six warp link names
("Swordman Associationi"...), which are compiled identifiers and are left alone.
"""
import base64, os, re, shutil, subprocess, sys, zlib
sys.dont_write_bytecode = True
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, K)
from grf_replace import read_table  # noqa: E402
SW = re.compile(rb'(?<!_)([Ss])wordm([ae]n)')
UT = re.compile(rb'(?:(?<=\^[0-9A-Fa-f]{6})|(?<![A-Za-z_]))(U|u)tan(?=s?(?![a-z]))')
def fix(b): return UT.sub(lambda m: b'Wootan' if m[1] == b'U' else b'wootan', SW.sub(rb'\1wordsm\2', b))
def fixcsv(d):
    L = d.split(b'\n')
    for i, l in enumerate(L):
        m = re.match(rb'([^,]*),([A-Za-z0-9+/=]+)(\r?)$', l)
        if not m: continue
        v = base64.b64decode(m[2], validate=True); n = fix(v)
        if n != v: L[i] = m[1] + b',' + base64.b64encode(n) + m[3]
    return b'\n'.join(L)
def read(f, e):
    f.seek(46 + e[5]); raw = zlib.decompress(f.read(e[2])[:e[1]])
    if len(raw) != e[3]: raise SystemExit('size mismatch %r' % e[0])
    return raw
def main():
    grf, install = sys.argv[1], '--install' in sys.argv
    out = os.path.join(K, 'out', 'grf_spelling'); os.makedirs(out, exist_ok=True); todo = {}
    with open(grf, 'rb') as f:
        _, ents, _ = read_table(f)
        for e in ents:
            n = e[0].lower()
            if not n.endswith((b'.txt', b'.lub', b'.csv', b'.xml')) or e[4] != 1: continue
            d = read(f, e)
            if d[:4] == b'\x1bLua': continue
            new = fixcsv(d) if n.endswith(b'msgstringtable.csv') else fix(d)
            if new != d: todo[e[0]] = (d, new)
    for name, (d, new) in todo.items():
        nm = name.decode('cp949'); p = os.path.join(out, nm.replace('\\', '__')); open(p, 'wb').write(new)
        dl, nl = d.split(b'\n'), new.split(b'\n'); assert len(dl) == len(nl)
        print('%4d lines  %s' % (sum(a != b for a, b in zip(dl, nl)), nm))
    if not install or not todo: return
    tmp = grf + '.tmp'; shutil.copy2(grf, tmp)
    for name in todo:
        nm = name.decode('cp949')
        subprocess.run([sys.executable, '-I', os.path.join(K, 'grf_replace.py'), tmp, nm, os.path.join(out, nm.replace('\\', '__'))], check=True, stdout=subprocess.DEVNULL)
    with open(grf, 'rb') as a, open(tmp, 'rb') as b:
        _, ea, _ = read_table(a); _, eb, _ = read_table(b)
        assert [e[0] for e in ea] == [e[0] for e in eb]
        for x, y in zip(ea, eb):
            if x[0] in todo: assert read(b, y) == todo[x[0]][1], x[0]
            else: assert x == y, x[0]
    os.replace(tmp, grf); print('installed %d files; %d other entries unchanged' % (len(todo), len(ea) - len(todo)))
main()
