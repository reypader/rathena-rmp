#!/usr/bin/env python3
"""Generate extra/itemnames.lua: English names for items whose names are still Korean after the merge.

usage: ../.venv/bin/python -I gen_itemnames.py BUILT_itemInfo_true.lub
  BUILT_itemInfo_true.lub must be a build made WITHOUT extra/itemnames.lua (otherwise the gaps are
  already filled and nothing is generated for them).

Sources, in priority order, for each item whose identified name is still Korean:
  1. The same Korean name on another item ID that already has an English name in the build
     (keeps ROenglishRE's conventions: e.g. 제네릭 -> Genetic, 성제 -> Star Emperor).
  2. rAthena's db/re/item_db*.yml Name (this repo), skipping names cut off at rAthena's 50-character limit.
  3. CORRECTIONS below override both (truncated or inconsistent names).
Unidentified names: same as the identified name if they were the same in Korean, otherwise the
English type word the build uses most often for that Korean type word (투구 -> Unidentified Helmet).

The generated Lua only fills a field while it still contains Hangul, so a later ROenglishRE
translation always wins. Names are ASCII; non-ASCII names are rejected.
"""
import collections, glob, os, re, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitpaths import K, OUT, RATHENA_DB, kr  # noqa: E402
HANGUL = re.compile(r"[가-힣]")

CORRECTIONS = {
    1002186: "ROS Representative Tournament Participation Certificate",      # rAthena truncated
    1002187: "Guaranteed Ticket for 5Lv Weapon 13 Refining [ROS]",          # truncated / matches 2Lv armor tickets
    1002189: "Guaranteed Ticket for 5Lv Weapon 14 Refining [ROS]",
    1002191: "Guaranteed Ticket for 5Lv Weapon 15 Refining [ROS]",
    1001215: "Episode 21 Clear Ticket",                                     # rAthena "Eps 21", vs "Episode 21 Pass Ticket"
    17968: "Infinity Box II (10)",                                           # keep the Korean "(10)" format
    # 천공의 -> "Sky" (ROenglishRE uses it 19 times); 혼령사 -> "Spirit Handler" (ROenglishRE's job name)
    401059: "Sky Rune Crown (Abyss Chaser)",
    401058: "Sky Rune Crown (Imperial Guard)",
    401060: "Sky Rune Crown (Spirit Handler)",
}

DUMP = r'''
local function dump(path, out)
  local e = setmetatable({}, {__index = _G}); local c = assert(loadfile(path)); setfenv(c, e); c()
  local f = io.open(out, "wb")
  for id, d in pairs(e.tbl) do
    f:write(id, "\t", d.identifiedDisplayName or "", "\t", d.unidentifiedDisplayName or "", "\n")
  end
  f:close()
end
dump(arg[1], arg[3]); dump(arg[2], arg[4])
'''

def dump(korean_lub, built_lub, tmpdir):
    script = os.path.join(tmpdir, "dump_names.lua")
    open(script, "w").write(DUMP)
    a, b = os.path.join(tmpdir, "kr_names.tsv"), os.path.join(tmpdir, "built_names.tsv")
    subprocess.run([os.path.join(K, "bin", "lua"), script, korean_lub, built_lub, a, b], check=True)
    def rd(p):
        out = {}
        for line in open(p, "rb").read().decode("cp949", "replace").splitlines():
            parts = line.split("\t")
            if len(parts) == 3:
                out[int(parts[0])] = (parts[1], parts[2])
        return out
    return rd(a), rd(b)

def rathena_names():
    names = {}
    for f in sorted(glob.glob(os.path.join(RATHENA_DB, "item_db*.yml"))):
        cur = None
        for line in open(f, encoding="utf-8"):
            m = re.match(r"\s*- Id:\s*(\d+)\s*$", line)
            if m:
                cur = int(m.group(1)); continue
            m = re.match(r"\s{4}Name:\s*(.*?)\s*$", line)
            if m and cur is not None and cur not in names:
                raw = re.sub(r"\s+#.*$", "", m.group(1)).strip()
                if len(raw) > 1 and raw[0] == raw[-1] and raw[0] in "\"'":
                    raw = raw[1:-1]
                names[cur] = raw
    return names

def main():
    built = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    kr_names, en = dump(os.path.join(kr(), "itemInfo_true.lub"), built, OUT)
    known, uknown = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for i, (kn, ku) in kr_names.items():
        if i not in en: continue
        en_n, en_u = en[i]
        if kn and en_n and not HANGUL.search(en_n): known[kn][en_n] += 1
        if ku and en_u and not HANGUL.search(en_u): uknown[ku][en_u] += 1
    rath = rathena_names()
    plan, stats = {}, collections.Counter()
    for i, (n, u) in sorted(en.items()):
        if not (HANGUL.search(n) or HANGUL.search(u)): continue
        kn, ku = kr_names.get(i, (n, u))
        new = {}
        if HANGUL.search(n):
            if i in CORRECTIONS: new["identifiedDisplayName"] = CORRECTIONS[i]; stats["name: correction"] += 1
            elif known[kn]: new["identifiedDisplayName"] = known[kn].most_common(1)[0][0]; stats["name: same Korean name"] += 1
            elif i in rath and not HANGUL.search(rath[i]) and len(rath[i]) < 49: new["identifiedDisplayName"] = rath[i]; stats["name: rAthena"] += 1
            else: stats["name: no source"] += 1
        if HANGUL.search(u):
            if ku == kn and "identifiedDisplayName" in new: new["unidentifiedDisplayName"] = new["identifiedDisplayName"]; stats["unid: same as name"] += 1
            elif uknown[ku]: new["unidentifiedDisplayName"] = uknown[ku].most_common(1)[0][0]; stats["unid: type word"] += 1
            else: stats["unid: no source"] += 1
        for v in new.values():
            if not v.isascii() or HANGUL.search(v): raise SystemExit(f"non-ASCII name for {i}: {v!r}")
        if new: plan[i] = new
    lines = [
        "-- GENERATED by gen_itemnames.py: English names for items still Korean after the ROenglishRE merge.",
        "-- Sources: same Korean name elsewhere in the build, then rAthena item_db, then hand corrections.",
        "-- Runs in build.lua's sandbox after ROenglishRE's itemInfo.lua; only fills fields that still contain Hangul.",
        "local function hangul(s)",
        "\tif type(s) ~= \"string\" then return true end",
        "\tlocal i, n = 1, #s",
        "\twhile i <= n do local b = s:byte(i)",
        "\t\tif b >= 0x81 and i < n then local t = s:byte(i + 1) if b >= 0xB0 and b <= 0xC8 and t >= 0xA1 then return true end i = i + 2 else i = i + 1 end",
        "\tend",
        "\treturn false",
        "end",
        "local function fill(id, f)",
        "\tlocal t = tbl[id]; if not t then t = {}; tbl[id] = t end",
        "\tfor k, v in pairs(f) do if hangul(t[k]) then t[k] = v end end",
        "end",
    ]
    def q(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    for i, f in sorted(plan.items()):
        lines.append("fill(%d, { %s })" % (i, ", ".join("%s = %s" % (k, q(v)) for k, v in sorted(f.items()))))
    os.makedirs(os.path.join(K, "extra"), exist_ok=True)
    open(os.path.join(K, "extra", "itemnames.lua"), "w").write("\n".join(lines) + "\n")
    print("items:", len(plan), dict(stats))

if __name__ == "__main__":
    main()
