#!/bin/bash
# One-time setup, safe to rerun (each step is skipped when its result exists):
#   0. the Python venv tools/metaling/.venv, with the packages in tools/metaling/requirements.txt (updated every run)
#   1. build the patched Lua 5.1 and 5.0 compilers into bin/ and bin50/ (from lua.org tarballs + patches/)
#   2. fetch ROenglishRE's text sources into cache/SystemEN (fetch_roenglishre.sh)
#   3. back up the client's Korean System/ to System_KR_backup/ (the build reads the Korean originals from there)
#   4. keep the untouched new.grf as NEW_GRF_ORIG (every new.grf build starts from it)
#   5. extract ROenglishRE's skill sources from NEW_GRF_ORIG into grf_src/ (gen_rathena_skills.py extract)
# Steps 3 and 4 must run on a fresh client, before anything is installed: they refuse files this kit has built.
set -e
. "$(dirname "$0")/kitenv.sh"

# 0. Python venv, so no tool depends on the system Python's packages
[ -x "$PY" ] || { python3 -m venv "$VENV"; echo "Created the venv $VENV"; }
"$PY" -m pip install -q --disable-pip-version-check -r "$REPO/tools/metaling/requirements.txt"

# 1. compilers. The client wants 32-bit size_t headers: Lua 5.1 "1B 4C 75 61 51 00 01 04 04 04 08 00",
# Lua 5.0 "1B 4C 75 61 50 01 04 04 04 06 08 09" (the 5.0 patch also makes Instruction 4 bytes).
lua_build() { # lua_build VERSION SHA256 PATCH DEST MAKE_TARGET
	local v=$1 sum=$2 patch=$3 dest=$4 target=$5 src=$K/cache/lua
	[ -x "$K/$dest/luac" ] && [ -x "$K/$dest/lua" ] && return
	mkdir -p "$src" "$K/$dest"
	[ -f "$src/lua-$v.tar.gz" ] || curl -sSf -o "$src/lua-$v.tar.gz" "https://www.lua.org/ftp/lua-$v.tar.gz"
	local got; got=$(sha256sum "$src/lua-$v.tar.gz" | cut -d' ' -f1)  # no -c: macOS's sha256sum lacks --quiet
	[ "$got" = "$sum" ] || { echo "lua-$v.tar.gz: sha256 $got, expected $sum" >&2; exit 1; }
	rm -rf "$src/lua-$v"; tar -xzf "$src/lua-$v.tar.gz" -C "$src"
	(cd "$src" && patch -s -p1 < "$K/patches/$patch")
	make -s -C "$src/lua-$v" $target > "$src/lua-$v.log" 2>&1 || { echo "Lua $v build failed: see $src/lua-$v.log" >&2; exit 1; }
	local bin=$src/lua-$v/src; [ -f "$bin/luac" ] || bin=$src/lua-$v/bin  # 5.0 builds into bin/
	cp "$bin/lua" "$bin/luac" "$K/$dest/"
	echo "Built Lua $v into $dest/"
}
lua_build 5.1.5 2640fc56a795f29d28ef15e13c34a47e223960b0240e8cb0a82d9b0738695333 lua-5.1.5-32bit-sizet.patch bin posix
lua_build 5.0.3 1193a61b0e08acaa6eee0eecf29709179ee49c71baebc59b682a25c3b5a45671 lua-5.0.3-32bit.patch bin50 ""
t=$(mktemp -d); echo 'x = 1' > "$t/t.lua"
"$K/bin/luac" -o "$t/t51" "$t/t.lua"; "$K/bin50/luac" -o "$t/t50" "$t/t.lua"
[ "$(head -c 12 "$t/t51" | xxd -p)" = 1b4c75615100010404040800 ] && [ "$(head -c 12 "$t/t50" | xxd -p)" = 1b4c75615001040404060809 ] \
	|| { echo "compiler headers are wrong: check patches/" >&2; rm -rf "$t"; exit 1; }
rm -rf "$t"

# 2. ROenglishRE
[ -f "$EN/OngoingQuests.lub" ] || "$K/fetch_roenglishre.sh"

# 3. Korean originals. Gravity's builds name their source with a Windows path ("@c:\PatchTemp\..."); ours never do.
if [ ! -d "$KR" ]; then
	head -c 300 "$GAME/System/itemInfo_true.lub" | grep -qa '\\' \
		|| { echo "$GAME/System/itemInfo_true.lub is not the client's Korean original: restore System/ first" >&2; exit 1; }
	cp -a "$GAME/System" "$KR"; echo "Backed up System/ to $KR"
fi

# 4 and 5. new.grf. gen_rathena_skills.py extract refuses a GRF that already holds our skill files.
if [ ! -f "$NEW_GRF_ORIG" ]; then
	"$PY" -I "$K/gen_rathena_skills.py" extract "$GAME/new.grf"
	cp -a "$GAME/new.grf" "$NEW_GRF_ORIG"; echo "Kept the untouched new.grf as $NEW_GRF_ORIG"
fi
[ -f "$K/grf_src/skillinfoz/skillinfolist.lub" ] || "$PY" -I "$K/gen_rathena_skills.py" extract "$NEW_GRF_ORIG"
echo "Setup done. Next: build_all.sh, then install.py (game closed)."
