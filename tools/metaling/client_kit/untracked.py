#!/usr/bin/env python3
"""Report changes to game files that the game folder's git repo does not track (vendor files, new.grf, backups).

usage: ../.venv/bin/python -I untracked.py            list what changed since the baseline
       ../.venv/bin/python -I untracked.py --accept   make the current state the new baseline (after the user decided)
       ... untracked.py --hook                        Claude Code hook (.claude/settings.json): event JSON on stdin

Git says nothing about ignored files, so this keeps its own baseline (size and modification time of every untracked
file) in the game folder's .git/metaling-untracked.json. As a hook it asks before Edit/Write touches an untracked game
file, and warns after a tool call, or at session start, when one was added, changed or deleted. A session start repeats
everything not yet accepted; a tool call reports only what is new since the last warning.
Files the client or Wine writes by itself (RUNTIME) are left out.
"""
import json, os, subprocess, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitpaths import setting  # noqa: E402

RUNTIME = ('wineprefix/', 'GLCache/', 'ScreenShot/', 'Replay/', 'memo/', 'savedata/OptionInfo.lua',
           'savedata/UIInfo.lua', 'savedata/MiniPartyInfo.lua', 'savedata/OngoingSimpleViewList.lua')
SHOWN = 15


def git(g, *args):
    return subprocess.run(['git', '-C', g, *args], capture_output=True)


def scan(g):
    r = git(g, 'ls-files', '-o', '-z')
    r.check_returncode()
    files = {}
    for name in r.stdout.decode('utf-8', 'surrogateescape').split('\0'):
        if not name or name.startswith(RUNTIME) or os.path.basename(name) == '.DS_Store':
            continue
        try:
            st = os.lstat(os.path.join(g, name))
        except FileNotFoundError:
            continue
        files[name] = [st.st_size, st.st_mtime_ns]
    return files


def diff(old, new):
    """{file: [what happened, its current state]}"""
    out = {}
    for n in sorted(old.keys() | new.keys()):
        if old.get(n) != new.get(n):
            out[n] = ['added' if n not in old else 'deleted' if n not in new else 'changed', new.get(n)]
    return out


def save(path, baseline, warned):
    with open(path + '.tmp', 'w') as f:
        json.dump({'baseline': baseline, 'warned': warned}, f)
    os.replace(path + '.tmp', path)


def describe(changes):
    lines = [f'  {what}: {n}' for n, (what, _) in list(changes.items())[:SHOWN]]
    if len(changes) > SHOWN:
        lines.append(f'  ... and {len(changes) - SHOWN} more')
    return '\n'.join(lines).encode('utf-8', 'replace').decode()


def before_edit(g, event):
    path = event.get('tool_input', {}).get('file_path') or event.get('tool_input', {}).get('notebook_path')
    if not path:
        return
    path = os.path.join(event.get('cwd') or os.getcwd(), path)
    rel = os.path.relpath(os.path.realpath(path), os.path.realpath(g))
    if rel.split(os.sep)[0] in ('..', '.git') or git(g, 'ls-files', '--error-unmatch', '--', rel).returncode == 0:
        return
    print(json.dumps({'hookSpecificOutput': {
        'hookEventName': 'PreToolUse', 'permissionDecision': 'ask',
        'permissionDecisionReason': f'{rel} is a game file that git does not track, so this change cannot be undone '
                                    'from git. Allow it?'}}))


def main():
    hook = '--hook' in sys.argv
    event = json.load(sys.stdin) if hook else {}
    name = event.get('hook_event_name')
    g = setting('GAME')
    if not g or not os.path.isdir(os.path.join(g, '.git')):
        if hook:
            return
        raise SystemExit('GAME is not set in client.conf, or the game folder is not a git repo')
    if name == 'PreToolUse':
        return before_edit(g, event)
    state = os.path.join(g, '.git', 'metaling-untracked.json')
    now = scan(g)
    if '--accept' in sys.argv or not os.path.exists(state):
        save(state, now, {})
        if not hook:
            print(f'Baseline saved: {len(now)} untracked files')
        return
    with open(state) as f:
        s = json.load(f)
    changes = diff(s['baseline'], now)
    if not hook:
        print(f'{len(changes)} untracked file(s) differ from the baseline\n{describe(changes)}' if changes
              else 'No untracked file changed')
        return
    new = changes if name == 'SessionStart' else {n: c for n, c in changes.items() if s['warned'].get(n) != c}
    if changes != s['warned']:
        save(state, s['baseline'], changes)
    if new:
        text = f'Game files that git does not track have changed ({len(new)}):\n{describe(new)}'
        print(json.dumps({'systemMessage': text, 'hookSpecificOutput': {
            'hookEventName': name, 'additionalContext':
                text + '\nFollow "Untracked game files" in CLAUDE.md: tell the user and let them decide.'}}))


if __name__ == '__main__':
    main()
