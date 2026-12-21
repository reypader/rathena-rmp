#!/usr/bin/env python3
"""Turn the reviewed guides into client quest window text (milestone step 4).

    python3 -I tools/metaling/questnav/gen_client.py [--no-hidden-links] [--check]

Reads every tools/metaling/questnav/guides/*.tsv (see draft.py for the columns) and the client's current English
build (translation_kit/out/OngoingQuestInfoList_True.lua and OngoingQuestInfoList.lua), and writes
translation_kit/forced/<same name>.lua. build.lua applies those after the merge (FORCE=), so rerun rebuild.sh, check
and install afterwards (see the client's SystemEN/HANDOFF.md).

Each guided quest gets extra Description lines, after the original text:
    Talk to: [Imelda] in the north of Port Malaya          (links of one verb share a line)
    Requires: ...                                            (req rows)
    Note: ...                                                (note rows)
The verb is drawn in GUIDE_COLOR; that color also marks the lines as generated, so a rerun first drops the lines an
earlier run added (the input build may already contain them).
--no-hidden-links writes invisible targets as plain text (label and area) instead of links.
--check validates the guides and prints what would change, without writing.
"""
import collections
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = '/run/media/charchar/internal_1tb_a/games/metaling/translation_kit'
TARGETS = ['OngoingQuestInfoList_True', 'OngoingQuestInfoList']
GUIDE_COLOR = '^1d6b3a'
RESET = '^000000'


def lua_unescape(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c != '\\':
            out.append(c)
            i += 1
            continue
        n = s[i + 1]
        if n.isdigit():
            j = i + 1
            while j < len(s) and j < i + 4 and s[j].isdigit():
                j += 1
            out.append(chr(int(s[i + 1:j])))
            i = j
            continue
        out.append({'n': '\n', 'r': '\r', 't': '\t', '\n': '\n'}.get(n, n))
        i += 2
    return ''.join(out)


def lua_quote(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r') + '"'


def read_descriptions(path):
    """{quest: [description lines]} from a built Lua file (CP949, %q strings)."""
    text = open(path, 'rb').read().decode('cp949', errors='surrogateescape')   # a few stray bytes exist
    out = {}
    for m in re.finditer(r'\n\tT\[(\d+)\] = \{\n\t\tDescription = \{\n(.*?)\n\t\t\}', text, re.S):
        out[int(m.group(1))] = [lua_unescape(s) for s in re.findall(r'"((?:[^"\\]|\\.|\\\n)*)"', m.group(2))]
    return out


def read_guides():
    rows, problems = [], []
    for path in sorted(glob.glob(os.path.join(HERE, 'guides', '*.tsv'))):
        lines = open(path, encoding='utf-8').read().splitlines()
        cols = lines[0].split('\t')
        for no, line in enumerate(lines[1:], 2):
            r = dict(zip(cols, line.split('\t')))
            r['where'] = f'{os.path.basename(path)}:{no}'
            a = r.get('action', '')
            if a == 'review':
                problems.append(f"{r['where']}: quest {r['quest']} still marked review")
            elif a == 'link':
                if not (r.get('label') and r.get('map') and r.get('x', '').isdigit() and r.get('y', '').isdigit()):
                    problems.append(f"{r['where']}: link row needs label, map, x, y")
                if any(ch in r.get('label', '') for ch in '[]<>'):
                    problems.append(f"{r['where']}: label must not contain [ ] < >")
            elif a in ('req', 'note'):
                if not r.get('text'):
                    problems.append(f"{r['where']}: {a} row needs text")
            elif a != 'skip':
                problems.append(f"{r['where']}: unknown action {a!r}")
            rows.append(r)
    return rows, problems


def guide_lines(rows, hidden_links):
    by_quest = collections.OrderedDict()
    for r in rows:
        if r['action'] in ('link', 'req', 'note'):
            by_quest.setdefault(int(r['quest']), []).append(r)
    out = {}
    for q, rs in by_quest.items():
        verbs = collections.OrderedDict()
        for r in rs:
            if r['action'] == 'link':
                verbs.setdefault(r.get('text') or 'Talk to', []).append(r)
        lines = []
        for verb, links in verbs.items():
            items = []
            for r in links:
                if r.get('invisible') == 'Y' and not hidden_links:
                    item = r['label']
                else:
                    item = f"<NAVI>[{r['label']}]<INFO>{r['map']},{r['x']},{r['y']},0,101,0</INFO></NAVI>"
                items.append(item + (' ' + r['area'] if r.get('area') else ''))
            lines.append(f'{GUIDE_COLOR}{verb}:{RESET} ' + ', '.join(items))
        for r in rs:
            if r['action'] in ('req', 'note'):
                lines.append(f"{GUIDE_COLOR}{'Requires' if r['action'] == 'req' else 'Note'}:{RESET} {r['text']}")
        out[q] = lines
    return out


def main():
    hidden_links = '--no-hidden-links' not in sys.argv
    check = '--check' in sys.argv
    rows, problems = read_guides()
    if problems:
        print('\n'.join(problems))
        sys.exit(f'{len(problems)} problem(s); nothing written')
    extra = guide_lines(rows, hidden_links)
    for target in TARGETS:
        desc = read_descriptions(os.path.join(KIT, 'out', target + '.lua'))
        forced, missing = {}, []
        for q, lines in sorted(extra.items()):
            if q not in desc:
                missing.append(q)
                continue
            base = [s for s in desc[q] if not s.startswith(GUIDE_COLOR)]
            if any(re.search(r'[\udc80-\udcff]', s) for s in base):
                sys.exit(f'{target} quest {q}: its text has bytes that are not CP949; fix it in the client first')
            forced[q] = base + lines
        # quests guided before but no longer: restore their original text
        for q, lines in desc.items():
            if q not in extra and any(s.startswith(GUIDE_COLOR) for s in lines):
                forced[q] = [s for s in lines if not s.startswith(GUIDE_COLOR)]
        print(f'{target}: {len(forced)} quests get guide lines; {len(missing)} guided quests not in this file')
        if check:
            for q in list(forced)[:3]:
                print(f'  {q}:', ' | '.join(forced[q][-3:]))
            continue
        path = os.path.join(KIT, 'forced', target + '.lua')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write('-- GENERATED by rAthena tools/metaling/questnav/gen_client.py from its guides/*.tsv: quest guidance\n'
                     '-- lines added to the quest window. Applied by build.lua (FORCE=...). Do not edit; edit the guides.\n'
                     'return { QuestInfoList = {\n')
            for q, lines in sorted(forced.items()):
                fh.write(f'\t[{q}] = {{ Description = {{\n')
                for s in lines:
                    fh.write(f'\t\t{lua_quote(s)},\n')
                fh.write('\t} },\n')
            fh.write('} }\n')
        # every character must survive the CP949 conversion in rebuild.sh
        open(path, encoding='utf-8').read().encode('cp949')
        print(f'  wrote {path}')


if __name__ == '__main__':
    main()
