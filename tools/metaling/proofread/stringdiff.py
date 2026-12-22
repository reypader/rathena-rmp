"""Check that uncommitted changes under npc/ touch only the contents of string literals.

Usage (from the repo root): tools/metaling/.venv/bin/python -I tools/metaling/proofread/stringdiff.py
Exit status 1, with the offending line pairs printed, if any code outside "..." changed or a
change added or removed lines.
"""
import re, subprocess, sys

diff = subprocess.run(['git', 'diff', '-U0', '--', 'npc/'], capture_output=True, text=True, errors='surrogateescape', check=True).stdout
STR = re.compile(r'"(?:[^"\\]|\\.)*"')
bad, minus, plus, n = [], [], [], 0


def flush():
    global n
    if len(minus) != len(plus):
        bad.append(('line count changed', '\n'.join(minus), '\n'.join(plus)))
    else:
        for a, b in zip(minus, plus):
            n += 1
            if STR.sub('""', a) != STR.sub('""', b):
                bad.append(('code changed', a, b))
    minus.clear(); plus.clear()


for l in diff.split('\n'):
    if l.startswith('@@'):
        flush()
    elif l.startswith('-') and not l.startswith('---'):
        minus.append(l[1:])
    elif l.startswith('+') and not l.startswith('+++'):
        plus.append(l[1:])
flush()
print(f'{n} changed lines, {len(bad)} problems')
for why, a, b in bad:
    print(f'{why}:\n  - {a}\n  + {b}')
sys.exit(1 if bad else 0)
