#!/usr/bin/env python3
"""Quest guidance survey (milestone step 4).

For every quest ID that the loaded scripts use, report what points the player onward:
- the client quest window text (OngoingQuestInfoList_True) and its <NAVI> links or NpcNavi fields,
- navigateto calls and <NAVI> links in the script file that uses the quest,
- the NPC that ends the step (changequest/completequest/erasequest), as a candidate link target.

Run from the repo root after `tools/metaling/proofread/mkref.py` (it reads work/files.tsv there):
    python3 -I tools/metaling/questnav/assess.py [CLIENT_ONGOING_LUA]
The default client file is translation_kit/out/OngoingQuestInfoList_True.lua in the game folder.
Writes tools/metaling/questnav/work/quests.tsv and files.tsv and prints a summary.
"""
import collections
import os
import re
import sys

ROOT = os.getcwd()
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, 'work')
CLIENT = sys.argv[1] if len(sys.argv) > 1 else \
    '/run/media/charchar/internal_1tb_a/games/metaling/translation_kit/out/OngoingQuestInfoList_True.lua'

HDR = re.compile(r'^([a-z0-9_@\-]+),(\d+),(\d+)(?:,\d+)?\t(script|shop|cashshop|itemshop|pointshop|marketshop|'
                 r'duplicate\([^)]*\)|warp\d?)\t([^\t]+)')
FLOATING = re.compile(r'^(-|function)\t|^\S+\t(script|function)\t')
QCMD = re.compile(r'\b(setquest|changequest|completequest|erasequest|checkquest|isbegin_quest)\b\s*\(?\s*([^;]*)')
ENDCMD = re.compile(r'\b(changequest|completequest|erasequest)\b\s*\(?\s*(\d{3,})\b(?!\s*[+*-])')
LITERAL = re.compile(r'(?<![\w.$@])(\d{3,})(?![\w+*-])')


def loaded_files():
    path = os.path.join(ROOT, 'tools/metaling/proofread/work/files.tsv')
    return [l.split('\t')[2].strip() for l in open(path).read().splitlines()[1:]]


def read_quest_db():
    qdb, cur = {}, None
    for line in open(os.path.join(ROOT, 'db/re/quest_db.yml'), encoding='utf-8', errors='replace'):
        m = re.match(r'\s*- Id: (\d+)', line)
        if m:
            cur = int(m.group(1))
            qdb[cur] = {'title': '', 'targets': False, 'timelimit': False}
        elif cur is not None:
            m = re.match(r'\s+Title: (.*)', line)
            if m:
                qdb[cur]['title'] = m.group(1).strip().strip('"')
            if re.match(r'\s+Targets:', line):
                qdb[cur]['targets'] = True
            if re.match(r'\s+TimeLimit:', line):
                qdb[cur]['timelimit'] = True
    return qdb


def scan_scripts(files):
    npcs = collections.defaultdict(list)            # map -> [(x, y, name)]
    uses = collections.defaultdict(set)             # quest -> {file}
    enders = collections.defaultdict(set)           # quest -> {(map, x, y, name) or 'floating'}
    var_cmds, nav, navi = collections.Counter(), collections.Counter(), collections.Counter()
    for f in files:
        cur = None
        for line in open(os.path.join(ROOT, f), encoding='utf-8', errors='replace'):
            m = HDR.match(line)
            if m:
                npcs[m.group(1)].append((int(m.group(2)), int(m.group(3)), m.group(5)))
                cur = (m.group(1), int(m.group(2)), int(m.group(3)), m.group(5)) \
                    if not m.group(4).startswith('warp') else None
                continue
            if FLOATING.match(line):
                cur = 'floating'
            code = line.split('//')[0]
            if 'navigateto' in code:
                nav[f] += 1
            if '<NAVI>' in line:
                navi[f] += 1
            for m in QCMD.finditer(code):
                args = m.group(2)
                if m.group(1) in ('checkquest', 'isbegin_quest'):
                    args = args.split(')')[0]
                nums = LITERAL.findall(args)
                if not nums:
                    var_cmds[f] += 1
                for n in (nums if m.group(1) == 'changequest' else nums[:1]):
                    uses[int(n)].add(f)
            for m in ENDCMD.finditer(code):
                enders[int(m.group(2))].add(cur or 'floating')
    return npcs, uses, enders, var_cmds, nav, navi


def read_client(path):
    text = open(path, 'rb').read().decode('cp949', errors='replace')
    parts = re.split(r'\n\tT\[(\d+)\] = \{', text)
    client = {}
    for qid, body in zip(parts[1::2], parts[2::2]):
        targets = []
        for info in re.findall(r'<NAVI>[^<]*<INFO>([^<]*)</INFO>', body):
            fs = [x.strip() for x in info.split(',')]
            if len(fs) >= 3 and fs[1].lstrip('-').isdigit() and fs[2].lstrip('-').isdigit():
                targets.append((fs[0], int(fs[1]), int(fs[2])))
            else:
                targets.append((info, None, None))
        m = re.search(r'NpcNavi = "([^"]*)",\s*NpcPosX = (\d+),\s*NpcPosY = (\d+)', body)
        if m:
            targets.append((m.group(1), int(m.group(2)), int(m.group(3))))
        client[int(qid)] = {'targets': targets, 'items': len(re.findall(r'<ITEM>', body)),
                            'cooldown': bool(re.search(r'CoolTimeQuest = [1-9]', body))}
    return client


def check_target(npcs, mp, x, y):
    if x is None:
        return 'malformed'
    near = min(((max(abs(nx - x), abs(ny - y)), name) for nx, ny, name in npcs.get(mp, [])), default=None)
    if near is None:
        return 'no NPC on map'
    return 'ok' if near[0] <= 5 else f'{near[0]} cells from {near[1]}'


def main():
    files = loaded_files()
    qdb = read_quest_db()
    npcs, uses, enders, var_cmds, nav, navi = scan_scripts(files)
    client = read_client(CLIENT)
    os.makedirs(WORK, exist_ok=True)

    stats, by_file = collections.Counter(), collections.defaultdict(collections.Counter)
    rows = []
    for q in sorted(uses):
        if q not in qdb:
            stats['used but missing from quest_db'] += 1
            rows.append((q, '', 'MISSING FROM quest_db', '', '', '', '', ' '.join(sorted(uses[q])), '', ''))
            continue
        c = client.get(q)
        kind = 'cooldown' if qdb[q]['timelimit'] or (c and c['cooldown']) else 'step'
        state = 'no client entry' if c is None else ('linked' if c['targets'] else 'no link')
        stats[(kind, state)] += 1
        if c and c['items']:
            stats[(kind, 'has <ITEM> links')] += 1
        notes = []
        for mp, x, y in (c['targets'] if c else []):
            res = check_target(npcs, mp, x, y)
            if res != 'ok':
                stats['link target: ' + res.split(' cells')[0].replace('from', '').strip()
                      if 'cells' not in res else 'link target: over 5 cells from any NPC'] += 1
                notes.append(f'{mp},{x},{y}: {res}')
        e = enders.get(q, set())
        placed = sorted(x for x in e if x != 'floating')
        ender = '' if not e else ('; '.join(f'{m},{x},{y} {n}' for m, x, y, n in placed) +
                                 (' +floating' if 'floating' in e else ''))
        if kind == 'step' and state == 'no link':
            stats['unlinked step ender: ' + ('none' if not e else 'one placed NPC' if len(e) == 1 and placed
                                             else 'floating only' if not placed else 'several')] += 1
        for f in uses[q]:
            by_file[f][(kind, state)] += 1
        rows.append((q, qdb[q]['title'], state, kind, 'Y' if qdb[q]['targets'] else '',
                     'Y' if any(nav[f] for f in uses[q]) else '', 'Y' if any(navi[f] for f in uses[q]) else '',
                     ' '.join(sorted(uses[q])), ender, ' | '.join(notes)))

    with open(os.path.join(WORK, 'quests.tsv'), 'w') as fh:
        fh.write('quest\ttitle\tclient\tkind\tdb_targets\tfile_navigateto\tfile_NAVI\tfiles\tended_by\tlink_problems\n')
        for r in rows:
            fh.write('\t'.join(map(str, r)) + '\n')
    quest_files = set(f for fs in uses.values() for f in fs)
    with open(os.path.join(WORK, 'files.tsv'), 'w') as fh:
        fh.write('file\tsteps_linked\tsteps_no_link\tcooldowns\tnavigateto\tNAVI\tnon_literal_quest_cmds\n')
        for f in sorted(quest_files, key=lambda f: -by_file[f][('step', 'no link')]):
            b = by_file[f]
            fh.write(f"{f}\t{b[('step', 'linked')]}\t{b[('step', 'no link')]}\t"
                     f"{b[('cooldown', 'linked')] + b[('cooldown', 'no link')]}\t{nav[f]}\t{navi[f]}\t{var_cmds[f]}\n")
    no_log = []
    for f in files:
        if re.search(r'/(quests|jobs)/', f) and f not in quest_files:
            n = sum(1 for l in open(os.path.join(ROOT, f), encoding='utf-8', errors='replace') if re.search(r'\bmes\b', l))
            no_log.append((n, f))
    with open(os.path.join(WORK, 'no_quest_log.tsv'), 'w') as fh:
        fh.write('mes_lines\tfile\n')
        for n, f in sorted(no_log, reverse=True):
            fh.write(f'{n}\t{f}\n')

    print(f'quest IDs used by loaded scripts: {len(uses)} (quest_db has {len(qdb)})')
    for k, v in sorted(stats.items(), key=lambda kv: str(kv[0])):
        print(f'  {k}: {v}')
    print(f'files with quest commands: {len(quest_files)}; non-literal quest commands: '
          f'{sum(var_cmds.values())} in {len(var_cmds)} files')
    print(f'files with navigateto: {len(nav)}; with <NAVI> dialog links: {len(navi)}')
    print(f'quest/job files with no quest log at all: {len(no_log)} '
          f'({sum(n for n, _ in no_log)} mes lines); see work/no_quest_log.tsv')


if __name__ == '__main__':
    main()
