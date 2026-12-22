#!/usr/bin/env python3
"""List the maps the client's navigation knows, for gen_client.py (milestone step 4).

    tools/metaling/.venv/bin/python -I tools/metaling/questnav/navi_maps.py

Reads data.grf's navigation\\navi_map_krpri.lub from the game folder (the client kit's client.conf, GAME), loads it
with the kit's Lua 5.1 and writes tools/metaling/questnav/navi_maps.txt: one map name per line. The navigation can only
route to these maps, so gen_client.py writes a link to any other map (most instances, some interiors) as plain text.
The list is committed so the generator runs without the game folder. Rerun it when data.grf changes.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, '..', 'client_kit')
sys.path.insert(0, KIT)
import kitpaths  # noqa: E402
from grf_replace import read_table, read_entry  # noqa: E402

INNER = b'data\\luafiles514\\lua files\\navigation\\navi_map_krpri.lub'
OUT = os.path.join(HERE, 'navi_maps.txt')


def main():
    with open(os.path.join(kitpaths.game(), 'data.grf'), 'rb') as f:
        _, ents, _ = read_table(f)
        hits = [e for e in ents if e[0].lower() == INNER]
        if len(hits) != 1:
            sys.exit(f'data.grf has {len(hits)} entries named {INNER.decode()}')
        lub = read_entry(f, hits[0])
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'navi_map.lub')
        open(path, 'wb').write(lub)
        names = subprocess.run(
            [os.path.join(KIT, 'bin', 'lua'), '-e',
             f'dofile([[{path}]]) for _, m in ipairs(Navi_Map) do print(m[1]) end'],
            check=True, capture_output=True, text=True, encoding='latin-1').stdout.split()
    names = sorted(set(names))
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('# Maps the client navigation can route to: data.grf navi_map_krpri.lub (written by navi_maps.py)\n')
        fh.write('\n'.join(names) + '\n')
    print(f'{OUT}: {len(names)} maps')


if __name__ == '__main__':
    main()
