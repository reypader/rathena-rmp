#!/bin/bash
# Builds every client file from this repo into out/, then compares the result with the game (install.py --check).
# Run setup.sh once first. Nothing in the game folder changes: install.py does that.
#   1. System/ files: generators, then rebuild.sh
#      - gen_rathena_names.py: rAthena's item names (db/re/item_db_*.yml) -> forced/itemInfo_true.lua
#      - questnav's gen_client.py: quest guidance (tools/metaling/questnav/guides/*.tsv) -> forced/OngoingQuestInfoList*.lua
#      Both read a previous build in out/ and give the same result whether or not it already had their lines, so a
#      fresh kit builds once without them first.
#   2. new.grf: gen_rathena_skills.py build (rAthena's skill names), then grf_build.py
set -e
. "$(dirname "$0")/kitenv.sh"
cd "$REPO"
if [ ! -f "$OUT/itemInfo_true.lub" ] || [ ! -f "$OUT/OngoingQuestInfoList_True.lua" ]; then
	echo "== First build, without generated names and guidance"; "$K/rebuild.sh"
fi
echo "== Generators"
python3 -I "$K/gen_rathena_names.py" "$OUT/itemInfo_true.lub"
[ -f tools/metaling/proofread/work/files.tsv ] || python3 -I tools/metaling/proofread/mkref.py
python3 -I tools/metaling/questnav/gen_client.py
echo "== System/ files"
"$K/rebuild.sh"
echo "== new.grf"
python3 -I "$K/gen_rathena_skills.py" build
python3 -I "$K/grf_build.py"
echo "== Compared with the game"
python3 -I "$K/install.py" --check
