#!/usr/bin/env python3
"""Make the client show rAthena's skill names.

usage:
  python3 -I gen_rathena_skills.py extract GRF   copy the English skill sources out of GRF into grf_src/
  python3 -I gen_rathena_skills.py build         write out/grf/skillinfolist.lub and skilldescript.lub

The rAthena server (~/Downloads/ragnarok_references/rathena, branch metaling) is authoritative for
skill names (user's decision, 2026-12-14). Its db/re/skill_db.yml `Description` is the skill's name.

Skill names live in the GRF, not in System/: new.grf holds ROenglishRE's plain-text Lua sources for
data\\luafiles514\\lua files\\skillinfoz\\*.lub, and those override data.grf's Korean ones.
`extract` keeps pristine copies in grf_src/ (run it on a GRF that still has ROenglishRE's files, i.e.
before the first install, or on a fresh ROenglishRE update). `build` always starts from grf_src/, so
rerunning it gives the same result.

For every skill in both, with a different name:
  - skillinfolist.lub: the `SkillName = "..."` line is replaced.
  - skilldescript.lub: the first line (the tooltip title) is replaced, unless it is prose (ends in
    ':' or '.'). This also catches titles like "Pharmacy (Prepare Potion)" and skills whose
    SkillName already matched.
Only those lines change; every other byte is kept. rAthena names must be ASCII.
Writes out/rathena_skills_changes.tsv: id, AegisName, client name before, rAthena name, old title if replaced.

Install (game closed; back up new.grf first):
  python3 -I grf_replace.py ../new.grf "data\\luafiles514\\lua files\\skillinfoz\\skillinfolist.lub" out/grf/skillinfolist.lub
  python3 -I grf_replace.py ../new.grf "data\\luafiles514\\lua files\\skillinfoz\\skilldescript.lub" out/grf/skilldescript.lub
"""
import os, re, sys, zlib

sys.dont_write_bytecode = True
K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, K)
from grf_replace import read_table  # noqa: E402

RATHENA = os.path.expanduser("~/Downloads/ragnarok_references/rathena/db/re/skill_db.yml")
INNER = "data\\luafiles514\\lua files\\skillinfoz\\"
FILES = ("skillid.lub", "skillinfolist.lub", "skilldescript.lub", "skilltreeview.lub")
SRC = os.path.join(K, "grf_src", "skillinfoz")
OUT = os.path.join(K, "out")

def extract(grf):
    os.makedirs(SRC, exist_ok=True)
    got = {}
    with open(grf, "rb") as f:
        _, ents, _ = read_table(f)
        for name in FILES:
            want = (INNER + name).encode("cp949").lower()
            hits = [e for e in ents if e[0].lower() == want]
            if len(hits) != 1: raise SystemExit(f"{name}: {len(hits)} entries in {grf}")
            e = hits[0]
            f.seek(46 + e[5]); raw = zlib.decompress(f.read(e[1]))
            if len(raw) != e[3]: raise SystemExit(f"{name}: size mismatch")
            if not raw.startswith(b"--"): raise SystemExit(f"{name}: not Lua source (already compiled?)")
            if b"metaling" in raw[:400]: raise SystemExit(f"{name}: this is our own build, not ROenglishRE's")
            got[name] = raw
    for name, raw in got.items():  # write only once every file passed
        open(os.path.join(SRC, name), "wb").write(raw)
        print("extracted", name, len(raw))

def rathena_names():
    names, cur = {}, None
    for line in open(RATHENA, encoding="utf-8"):
        m = re.match(r"  - Id: (\d+)\s*$", line)
        if m: cur = int(m.group(1)); continue
        m = re.match(r"    Description: (.*?)\s*$", line)
        if m and cur is not None:
            v = m.group(1)
            if v.startswith('"'): v = re.match(r'"((?:[^"\\]|\\.)*)"', v).group(1)
            else: v = re.sub(r"\s+#.*$", "", v)
            names[cur] = v.strip(); cur = None
    return names

def lua_str(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

def unlua(b):  # body of a "..." Lua literal, bytes -> bytes
    return re.sub(rb"\\(.)", rb"\1", b)

def build():
    rd = lambda n: open(os.path.join(SRC, n), "rb").read()
    skid = {m.group(1).decode(): int(m.group(2)) for m in re.finditer(rb"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(\d+)\s*,?", rd("skillid.lub"), re.M)}
    rath = rathena_names()
    bad = {i: n for i, n in rath.items() if not n.isascii()}
    if bad: raise SystemExit(f"non-ASCII rAthena names: {bad}")
    # pass 1: skillinfolist names
    info = rd("skillinfolist.lub")
    head = re.compile(rb"^\t\[SKID\.([A-Za-z0-9_]+)\] = \{[ \t]*\r?\n", re.M)
    name_re = re.compile(rb'^(\t\tSkillName = )"((?:[^"\\]|\\.)*)"', re.M)
    starts = [m for m in head.finditer(info)]
    changes, old_names, edits = {}, {}, []
    for k, m in enumerate(starts):
        end = starts[k + 1].start() if k + 1 < len(starts) else len(info)
        aegis = m.group(1).decode()
        if aegis not in skid: raise SystemExit(f"skillinfolist: SKID.{aegis} not in skillid.lub")
        i = skid[aegis]
        n = name_re.search(info, m.end(), end)
        if not n: continue
        old = unlua(n.group(2)); old_names[i] = old
        if i in rath and rath[i].encode() != old:
            edits.append((n.start(), n.end(), n.group(1) + lua_str(rath[i]).encode()))
            changes[i] = [aegis, old.decode("cp949", "replace"), rath[i], "no"]
    info = splice(info, edits)
    # pass 2: skilldescript titles. The first line is the tooltip title, normally the skill's name, sometimes
    # "Old (New)" or a spelling variant. It becomes the rAthena name unless it is prose (ends in ':' or '.').
    desc = rd("skilldescript.lub")
    title_re = re.compile(rb'^\t\[SKID\.([A-Za-z0-9_]+)\] = \{[ \t]*\r?\n(\t\t)"((?:[^"\\]|\\.)*)"', re.M)
    edits, kept, titles = [], [], {}
    for m in title_re.finditer(desc):
        i = skid.get(m.group(1).decode())
        if i not in rath: continue
        t = unlua(m.group(3))
        if t == rath[i].encode(): continue
        if t.rstrip().endswith((b":", b".")): kept.append((i, t.decode("cp949", "replace"))); continue
        edits.append((m.start(3) - 1, m.end(3) + 1, lua_str(rath[i]).encode()))
        titles[i] = t.decode("cp949", "replace")
        if i not in changes: changes[i] = [m.group(1).decode(), old_names.get(i, b"").decode("cp949", "replace"), rath[i], "no"]
    for i, row in changes.items(): row[3] = titles.get(i, "")
    desc = splice(desc, edits)
    mark = b"-- metaling: skill names replaced with rAthena's by translation_kit/gen_rathena_skills.py\n"
    info, desc = mark + info, mark + desc
    os.makedirs(os.path.join(OUT, "grf"), exist_ok=True)
    open(os.path.join(OUT, "grf", "skillinfolist.lub"), "wb").write(info)
    open(os.path.join(OUT, "grf", "skilldescript.lub"), "wb").write(desc)
    with open(os.path.join(OUT, "rathena_skills_changes.tsv"), "w", encoding="utf-8") as f:
        f.write("id\taegis\tclient name\trathena\told title (if replaced)\n")
        for i, row in sorted(changes.items()): f.write(f"{i}\t" + "\t".join(row) + "\n")
    print(f"skills changed {len(changes)}: names {sum(r[1] != r[2] for r in changes.values())}, titles {len(edits)}; "
          f"prose first lines kept {len(kept)}")
    for i, t in kept: print(f"  kept {i}: {t}")

def splice(b, edits):
    out, last = [], 0
    for s, e, new in sorted(edits):
        out.append(b[last:s]); out.append(new); last = e
    out.append(b[last:])
    return b"".join(out)

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "extract": extract(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] == "build": build()
    else: raise SystemExit(__doc__)
