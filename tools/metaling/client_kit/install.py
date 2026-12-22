#!/usr/bin/env python3
"""Compare the kit's builds with the game, and install them.

usage: ../.venv/bin/python -I install.py --check     report which files differ from the game; change nothing
       ../.venv/bin/python -I install.py             install every file that differs (the client must be closed)

Files: the System/ .lub files rebuild.sh writes (TARGETS) and out/new.grf (grf_build.py). Before a file is replaced,
the game's copy is saved: System/ files under out/installed_before/<time>/, new.grf as new.grf.bak-<time> in the game
folder. GRFs are compared entry by entry (names, flags and contents), because grf_replace.py appends.

A .lub that "differs only in its source name" holds the same bytecode under another chunk name (luac records the
source file's path). Builds made before the kit moved into the repo carry an absolute path there.
"""
import datetime, os, shutil, struct, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grf_replace import read_entry, read_table  # noqa: E402
from kitpaths import OUT, game  # noqa: E402

TARGETS = ['achievement_list.lub', 'mapInfo_true.lub', 'tipbox.lub', 'Towninfo.lub', 'spopup.lub',
           'QuestClassificationInfo.lub', 'OngoingQuestInfoList_True.lub', 'OngoingQuestInfoList.lub',
           'RecommendedQuestInfoList_True.lub', 'RecommendedQuestInfoList.lub', 'itemInfo_true.lub',
           'Rune/rune_desc.lub', 'Rune/runeset_desc.lub', 'LuaFiles514/MsgString.lub', 'MsgString.lub']


def split_source(b):
    """(header, source name, rest) of a Lua 5.1 or 5.0 chunk with 4-byte size_t."""
    if b[:5] == b'\x1bLuaQ':
        h = 12
    elif b[:5] == b'\x1bLuaP':
        h = 22  # 5.0: 12 bytes, then sizeof(lua_Number) and an 8-byte test number
    else:
        raise ValueError('not Lua 5.0/5.1 bytecode')
    n = struct.unpack('<I', b[h:h + 4])[0]
    return b[:h], b[h + 4:h + 4 + n], b[h + 4 + n:]


def compare_lub(a, b):
    if a == b:
        return 'same'
    try:
        (ha, _, ra), (hb, _, rb) = split_source(a), split_source(b)
        if ha == hb and ra == rb:
            return 'differs only in its source name'
    except (ValueError, struct.error):
        pass
    return 'DIFFERS'


def grf_entries(path):
    with open(path, 'rb') as f:
        _, ents, _ = read_table(f)
        return [(e[0], e[4], read_entry(f, e) if e[4] & 1 else None) for e in ents]


def compare_grf(a, b):
    ea, eb = grf_entries(a), grf_entries(b)
    if [e[:2] for e in ea] != [e[:2] for e in eb]:
        return 'DIFFERS (entry list)', []
    diff = [x[0].decode('cp949') for x, y in zip(ea, eb) if x[2] != y[2]]
    return ('DIFFERS' if diff else 'same'), diff


def client_running():
    # ps, not /proc: macOS has no /proc. -ww keeps long Wine command lines whole on both systems.
    cmds = subprocess.run(['ps', '-A', '-ww', '-o', 'command='], capture_output=True, check=True).stdout
    return b'Ragexe' in cmds


def main():
    check = '--check' in sys.argv
    g = game()
    todo = []
    for t in TARGETS:
        src, dst = os.path.join(OUT, t), os.path.join(g, 'System', t)
        if not os.path.exists(src):
            raise SystemExit(f'{src} is missing: run build_all.sh')
        state = compare_lub(open(src, 'rb').read(), open(dst, 'rb').read()) if os.path.exists(dst) else 'missing in System/'
        print(f'{state:34} System/{t}')
        if state != 'same':
            todo.append((src, dst, t))
    grf_src, grf_dst = os.path.join(OUT, 'new.grf'), os.path.join(g, 'new.grf')
    if os.path.exists(grf_src):
        state, diff = compare_grf(grf_src, grf_dst)
        print(f'{state:34} new.grf' + ''.join(f'\n{"":34}   {d}' for d in diff))
        if state != 'same':
            todo.append((grf_src, grf_dst, 'new.grf'))
    else:
        print('out/new.grf not built (grf_build.py): new.grf left alone')
    if check or not todo:
        print(f'{len(todo)} file(s) to install' if todo else 'Nothing to install')
        return
    if client_running():
        raise SystemExit('The client is running: close it first (it may rewrite files on exit)')
    stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S')
    for src, dst, t in todo:
        if t == 'new.grf':
            shutil.copy2(dst, f'{dst}.bak-{stamp}')
        elif os.path.exists(dst):
            keep = os.path.join(OUT, 'installed_before', stamp, t)
            os.makedirs(os.path.dirname(keep), exist_ok=True)
            shutil.copy2(dst, keep)
        shutil.copyfile(src, dst + '.tmp')
        os.replace(dst + '.tmp', dst)
    print(f'Installed {len(todo)} file(s). Previous copies: out/installed_before/{stamp}/'
          + (f', new.grf.bak-{stamp}' if any(t == 'new.grf' for *_, t in todo) else ''))


if __name__ == '__main__':
    main()
