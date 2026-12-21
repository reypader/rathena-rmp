"""Paths shared by the kit's Python scripts (kitenv.sh does the same for shell).

Settings come from the environment, else client.conf next to this file (see client.conf.example).
GAME is only looked up when a script asks for it, so tools that don't touch the game folder run without it.
"""
import os

K = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(K, '..', '..', '..'))
OUT = os.path.join(K, 'out')
EN = os.path.join(K, 'cache', 'SystemEN')
RATHENA_DB = os.path.join(REPO, 'db', 're')


def setting(name, default=None):
    if os.environ.get(name):
        return os.environ[name]
    value = default
    conf = os.path.join(K, 'client.conf')
    if os.path.exists(conf):
        for line in open(conf, encoding='utf-8'):
            key, sep, v = line.strip().partition('=')
            if sep and not key.startswith('#') and key.strip() == name:
                value = v.strip()
    return value


def game():
    g = setting('GAME')
    if not g:
        raise SystemExit(f'GAME is not set: copy {K}/client.conf.example to client.conf and edit it')
    if not os.path.isdir(os.path.join(g, 'System')):
        raise SystemExit(f'GAME={g} has no System/ folder')
    return g


def kr():
    """The client's own Korean System/ files (backed up by setup.sh before anything is installed)."""
    return os.path.join(game(), 'System_KR_backup')
