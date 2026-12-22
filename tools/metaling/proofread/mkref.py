"""Build the reference tables the proofreading agents check names against.

Usage (from the repo root): tools/metaling/.venv/bin/python -I tools/metaling/proofread/mkref.py [SOURCE_DIR]

Writes into tools/metaling/proofread/work/ (gitignored):
  ref/items.tsv   Id, AegisName, Name         from db/re/item_db_{usable,equip,etc}.yml
  ref/mobs.tsv    Id, AegisName, Name, JapaneseName   from db/re/mob_db.yml
  ref/skills.tsv  Id, AegisName, Description  from db/re/skill_db.yml
  ref/npcs.tsv    DisplayName, FullName, Map, File:Line   every NPC header in the loaded scripts
  ref/maps.tsv    Map, DisplayName, SubTitle, MainTitle   the client's English map names
                  (SOURCE_DIR/SystemEN/mapInfo.lub: ROenglishRE's, fetched by the client kit;
                  default tools/metaling/client_kit/cache; not authoritative, see instructions.md)
  ref/names.dic   hunspell personal dictionary: every word of the names above
  files.tsv       mes_lines, total_lines, file   for every script the renewal map server loads
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
WORK = os.path.join(HERE, 'work')
CLIENT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'client_kit', 'cache')


def loaded_scripts():
    """Follow npc/re/scripts_main.conf (what map.cpp loads on renewal) through its imports."""
    seen, out = set(), []

    def walk(conf):
        if conf in seen or not os.path.exists(os.path.join(ROOT, conf)):
            return
        seen.add(conf)
        for line in open(os.path.join(ROOT, conf), encoding='utf-8', errors='replace'):
            m = re.match(r'\s*(npc|import):\s*(\S+)', line)
            if not m:
                continue
            if m.group(1) == 'import':
                walk(m.group(2))
            elif m.group(2).endswith('.txt') and m.group(2) not in out:
                out.append(m.group(2))

    walk('npc/re/scripts_main.conf')
    return out


def body(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return yaml.load(f, Loader=getattr(yaml, 'CSafeLoader', yaml.SafeLoader)).get('Body') or []


def main():
    ref = os.path.join(WORK, 'ref')
    os.makedirs(ref, exist_ok=True)
    words = set()

    def note(s):
        words.update(w for w in re.findall(r"[A-Za-z]{2,}", s))

    with open(f'{ref}/items.tsv', 'w') as o:
        o.write('Id\tAegisName\tName\n')
        for p in ['db/re/item_db_usable.yml', 'db/re/item_db_equip.yml', 'db/re/item_db_etc.yml']:
            for e in body(p):
                o.write(f"{e['Id']}\t{e['AegisName']}\t{e['Name']}\n"); note(e['Name'])
    with open(f'{ref}/mobs.tsv', 'w') as o:
        o.write('Id\tAegisName\tName\tJapaneseName\n')
        for e in body('db/re/mob_db.yml'):
            o.write(f"{e['Id']}\t{e['AegisName']}\t{e['Name']}\t{e.get('JapaneseName', '')}\n"); note(e['Name'])
    with open(f'{ref}/skills.tsv', 'w') as o:
        o.write('Id\tAegisName\tDescription\n')
        for e in body('db/re/skill_db.yml'):
            o.write(f"{e['Id']}\t{e['Name']}\t{e['Description']}\n"); note(e['Description'])

    scripts = loaded_scripts()
    hdr = re.compile(r'^([a-z0-9_@-]+),(\d+),(\d+),\d+\t(?:script|shop|cashshop|itemshop|pointshop|marketshop|barter|duplicate\([^)]*\))\t([^\t]+)\t')
    with open(f'{ref}/npcs.tsv', 'w') as o, open(f'{WORK}/files.tsv', 'w') as fo:
        o.write('DisplayName\tFullName\tMap\tFile:Line\n')
        fo.write('mes_lines\ttotal_lines\tfile\n')
        for p in scripts:
            full = os.path.join(ROOT, p)
            if not os.path.exists(full):
                print('missing:', p); continue
            lines = open(full, encoding='utf-8', errors='replace').read().split('\n')
            fo.write(f"{sum('mes \"' in l for l in lines)}\t{len(lines)}\t{p}\n")
            for i, l in enumerate(lines, 1):
                m = hdr.match(l)
                if m:
                    o.write(f"{m.group(4).split('#')[0]}\t{m.group(4)}\t{m.group(1)}\t{p}:{i}\n"); note(m.group(4).split('#')[0])

    mapinfo = os.path.join(CLIENT, 'SystemEN', 'mapInfo.lub')
    if os.path.exists(mapinfo):
        text = open(mapinfo, 'rb').read().decode('cp949', errors='replace')
        d, cur = {}, None
        for l in text.split('\n'):
            m = re.match(r'\s*\["([^"]+)\.rsw"\]\s*=', l)
            if m:
                cur = m.group(1); d[cur] = {}; continue
            m = re.match(r'\s*(displayName|subTitle|mainTitle)\s*=\s*"(.*)"', l)
            if m and cur:
                d[cur].setdefault(m.group(1), m.group(2))
        with open(f'{ref}/maps.tsv', 'w') as o:
            o.write('Map\tDisplayName\tSubTitle\tMainTitle\n')
            for k, v in d.items():
                o.write(f"{k}\t{v.get('displayName', '')}\t{v.get('subTitle', '')}\t{v.get('mainTitle', '')}\n")
                for x in v.values(): note(x)
    else:
        print('client mapInfo not found, maps.tsv not written:', mapinfo)

    with open(f'{ref}/names.dic', 'w') as o:
        o.write(f'{len(words)}\n' + '\n'.join(sorted(words)) + '\n')
    print(f'{len(scripts)} loaded scripts; tables in {ref}')


if __name__ == '__main__':
    main()
