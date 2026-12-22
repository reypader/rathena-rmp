# Sourced by the kit's shell scripts: sets K, REPO, GAME, KR, EN, OUT, NEW_GRF_ORIG, SERVER_ADDRESS, VENV, PY.
# Settings come from the environment, else client.conf (see client.conf.example). kitpaths.py does the same for Python.
K=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=$(cd "$K/../../.." && pwd)
_kitconf() { # _kitconf NAME: print NAME's value from client.conf
	[ -f "$K/client.conf" ] && sed -n "s/^[[:space:]]*$1[[:space:]]*=[[:space:]]*\(.*[^[:space:]]\)[[:space:]]*$/\1/p" "$K/client.conf" | tail -n 1
}
GAME=${GAME:-$(_kitconf GAME)}
NEW_GRF_ORIG=${NEW_GRF_ORIG:-$(_kitconf NEW_GRF_ORIG)}
SERVER_ADDRESS=${SERVER_ADDRESS:-$(_kitconf SERVER_ADDRESS)}
if [ -z "$GAME" ]; then echo "GAME is not set: copy $K/client.conf.example to client.conf and edit it" >&2; exit 1; fi
if [ ! -d "$GAME/System" ]; then echo "GAME=$GAME has no System/ folder" >&2; exit 1; fi
NEW_GRF_ORIG=${NEW_GRF_ORIG:-$GAME/new.grf.orig}
KR=$GAME/System_KR_backup   # the client's own Korean System/ files, untouched
EN=$K/cache/SystemEN        # ROenglishRE's text sources, fetched by fetch_roenglishre.sh
OUT=$K/out
VENV=$REPO/tools/metaling/.venv   # Python for every metaling tool (setup.sh makes it from ../requirements.txt)
PY=$VENV/bin/python
export K REPO GAME NEW_GRF_ORIG SERVER_ADDRESS
