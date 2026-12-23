"""Shared script scanner for the questnav tools: NPC positions and the NPCs that end each quest step.

An NPC "ends" quest Q when its code runs changequest Q,..., completequest Q or erasequest Q. Enders inside a floating
template ("-" NPC) count for every placed duplicate of it, and enders inside a function count for every placed NPC that
calls the function (two levels deep). Duplicates of a placed NPC count too.
"""
import collections
import os
import re
import struct

HDR = re.compile(r'^(?P<map>[a-z0-9_@\-]+),(?P<x>\d+),(?P<y>\d+)(?:,\d+)?\t(?P<kind>script|shop|cashshop|itemshop|'
                 r'pointshop|marketshop|duplicate\((?P<src>[^)]*)\)|warp\d?)\t(?P<name>[^\t]+)\t(?P<spr>[^,{\s]+)'
                 r'(?:,(?P<tx>\d+),(?P<ty>\d+))?')
FLOAT = re.compile(r'^-\t(?P<kind>script|duplicate\((?P<src>[^)]*)\))\t(?P<name>[^\t]+)\t')
FUNC = re.compile(r'^function\tscript\t(?P<name>[^\t]+)\t')
ENDCMD = re.compile(r'\b(changequest|completequest|erasequest)\b\s*\(?\s*(\d{3,})\b(?!\s*[+*-])')
CALLFUNC = re.compile(r'\bcallfunc\s*\(?\s*"([^"]+)"')
INVISIBLE = {'111', '139', '844', '32767', '-1', 'HIDDEN_NPC', 'CLEAR_NPC', 'HIDDEN_WARP_NPC'}


def display_name(name):
    """What the client shows over the NPC: the part before '#' and '::'."""
    return name.split('::')[0].split('#')[0].strip()


def unique_name(name):
    return name.split('::')[1] if '::' in name else name


class Npc:
    def __init__(self, f, line, m):
        self.file, self.line = f, line
        self.map, self.x, self.y = m['map'], int(m['x']), int(m['y'])
        self.name, self.sprite = m['name'], m['spr']
        self.touch = m['tx'] is not None
        self.label = display_name(self.name)

    @property
    def invisible(self):
        return self.sprite in INVISIBLE

    def key(self):
        return (self.map, self.x, self.y, self.name)


def scan(root, files):
    """Returns (npcs_by_map, enders) where enders[quest] is a list of placed Npc objects."""
    placed = []
    by_map = collections.defaultdict(list)
    templates = collections.defaultdict(list)     # template unique/name -> placed duplicates
    direct = collections.defaultdict(set)         # quest -> {('npc', Npc) | ('tpl', key) | ('func', name)}
    calls = collections.defaultdict(set)          # function name -> {('npc', Npc) | ('tpl', key) | ('func', name)}
    for f in files:
        ctx = None
        for no, line in enumerate(open(os.path.join(root, f), encoding='utf-8', errors='replace'), 1):
            m = HDR.match(line)
            if m:
                npc = Npc(f, no, m)
                placed.append(npc)
                by_map[npc.map].append(npc)
                if m['src']:
                    templates[m['src']].append(npc)
                ctx = None if m['kind'].startswith('warp') else ('npc', npc)
                continue
            m = FLOAT.match(line)
            if m:
                ctx = ('tpl', unique_name(m['name']))
                if m['src']:     # floating duplicate of a template: its own duplicates resolve to the source
                    ctx = ('tpl', m['src'])
                continue
            m = FUNC.match(line)
            if m:
                ctx = ('func', m['name'])
                continue
            if ctx is None:
                continue
            code = line.split('//')[0]
            for m in ENDCMD.finditer(code):
                direct[int(m.group(2))].add(ctx)
            for m in CALLFUNC.finditer(code):
                calls[m.group(1)].add(ctx)

    def resolve(ctx, depth=0):
        kind, val = ctx
        if kind == 'npc':      # a placed NPC's code also runs in its duplicates
            return [val] + templates.get(val.name, []) + templates.get(unique_name(val.name), [])
        if kind == 'tpl':
            return list(templates.get(val, []))
        if depth >= 2:
            return []
        out = []
        for c in calls.get(val, ()):
            out += resolve(c, depth + 1)
        return out

    enders = {}
    for q, ctxs in direct.items():
        seen, lst = set(), []
        for c in ctxs:
            for npc in resolve(c):
                if npc.key() not in seen:
                    seen.add(npc.key())
                    lst.append(npc)
        enders[q] = sorted(lst, key=lambda n: (n.map, n.x, n.y))
    return by_map, enders


# The map server loads these in this order and keeps the first copy of each map (map.cpp map_readallmaps):
# the renewal cache holds its own Prontera, Alberta and prt_in.
MAP_CACHES = ('db/import/map_cache.dat', 'db/re/map_cache.dat', 'db/map_cache.dat')


def _map_cache(root, wanted):
    """Yield (name, xs, ys, cells) for each wanted map, from the copy the renewal map server uses."""
    import zlib
    seen = set()
    for rel in MAP_CACHES:
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            continue
        d = open(path, 'rb').read()
        _, count = struct.unpack_from('<IH', d, 0)
        off = 8
        for _ in range(count):
            name = d[off:off + 12].split(b'\0')[0].decode()
            xs, ys, ln = struct.unpack_from('<hhi', d, off + 12)
            if name in wanted and name not in seen:
                seen.add(name)
                yield name, xs, ys, zlib.decompress(d[off + 20:off + 20 + ln])
            off += 20 + ln


def map_sizes(root, wanted):
    """Walkable bounding box of each wanted map, from the map caches: {map: (x0, y0, x1, y1)}."""
    out = {}
    for name, xs, ys, cells in _map_cache(root, wanted):
        walk = bytes(0 if c in (1, 5) else 1 for c in cells)                 # 1 wall, 5 cliff
        rows = [sum(walk[i:i + xs]) for i in range(0, len(walk), xs)]
        cols = [sum(walk[x::xs]) for x in range(xs)]
        # ignore stray cells: a row or column needs 3 walkable cells to count
        ry = [y for y, n in enumerate(rows) if n >= 3] or [0, ys - 1]
        rx = [x for x, n in enumerate(cols) if n >= 3] or [0, xs - 1]
        out[name] = (rx[0], ry[0], rx[-1], ry[-1])
    return out


def area(box, x, y):
    """Compass ninth of the walkable area: 'north-west', 'centre', ..."""
    x0, y0, x1, y1 = box
    cx = 0 if x < x0 + (x1 - x0) / 3 else 2 if x > x0 + 2 * (x1 - x0) / 3 else 1
    cy = 0 if y < y0 + (y1 - y0) / 3 else 2 if y > y0 + 2 * (y1 - y0) / 3 else 1
    ns, ew = ['south', '', 'north'][cy], ['west', '', 'east'][cx]
    return (ns + '-' + ew if ns and ew else ns or ew or 'centre')


def load_cells(root, wanted):
    """Cell types of each wanted map from the map caches: {map: (xs, ys, bytes)}; 1 = wall, 5 = cliff."""
    return {name: (xs, ys, cells) for name, xs, ys, cells in _map_cache(root, wanted)}


def walkable(cells, mp, x, y):
    if mp not in cells:
        return False
    xs, ys, c = cells[mp]
    return 0 <= x < xs and 0 <= y < ys and c[y * xs + x] not in (1, 5)


def standable(cells, mp, x, y, reach=10, room=40):
    """(x, y) itself if walkable, else the nearest walkable cell within `reach` that isn't in a closed pocket (fewer than
    `room` connected cells, such as the space behind a counter) unless every one is. None if there is none."""
    if walkable(cells, mp, x, y):
        return x, y

    def roomy(start):
        seen, todo = {start}, [start]
        while todo and len(seen) < room:
            cx, cy = todo.pop()
            for n in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if n not in seen and walkable(cells, mp, *n):
                    seen.add(n)
                    todo.append(n)
        return len(seen) >= room

    near = sorted((dx * dx + dy * dy, x + dx, y + dy) for dx in range(-reach, reach + 1) for dy in range(-reach, reach + 1))
    free = [(cx, cy) for _, cx, cy in near if walkable(cells, mp, cx, cy)]
    return next((c for c in free if roomy(c)), free[0] if free else None)
