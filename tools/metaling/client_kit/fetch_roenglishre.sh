#!/bin/bash
# Fetches the ROenglishRE text sources the build uses into cache/SystemEN/, at the commit and Git blob hashes recorded in
# upstream_manifest.tsv (line 1: repo URL and commit; then local path, upstream path, size, blob). Uses a blobless clone
# in cache/ROenglishRE.git, so only the listed files are downloaded. Every file is checked against its blob hash.
#
# How the paths were chosen: Translation/Renewal/SystemEN/ is the base, and Translation/Compatibility/<date>/[Renewal/]SystemEN/
# holds files that changed for clients from that date on. For this 2026-02-19 client, every folder dated on or before
# 2026-02-19 applies over the base, newest wins. To move to a newer ROenglishRE, update the commit and the rows (see
# README.md, "Updating ROenglishRE"), then rebuild and run the regression checks.
#
# ROenglishRE files are third-party code: build.lua runs them in a sandbox. Scan a new version as text for io, os,
# dofile, require and load* before building with it.
set -e
K=$(cd "$(dirname "$0")" && pwd)
M=$K/upstream_manifest.tsv
IFS=$'\t' read -r _ URL COMMIT _ < "$M"
[ ${#COMMIT} = 40 ] || { echo "upstream_manifest.tsv line 1 must hold the repo URL and commit" >&2; exit 1; }
R=$K/cache/ROenglishRE.git; DST=$K/cache/SystemEN
if [ ! -d "$R" ]; then git clone --quiet --bare --filter=blob:none "$URL" "$R"; fi
if ! git -C "$R" cat-file -e "$COMMIT^{commit}" 2>/dev/null; then git -C "$R" fetch --quiet origin; fi
mkdir -p "$DST"
n=0
while IFS=$'\t' read -r local up size blob; do
	case $local in '#'*|'') continue ;; esac
	got=$(git -C "$R" rev-parse "$COMMIT:$up")
	[ "$got" = "$blob" ] || { echo "$up: blob $got at $COMMIT, manifest says $blob" >&2; exit 1; }
	mkdir -p "$(dirname "$DST/$local")"
	git -C "$R" cat-file blob "$blob" > "$DST/$local.tmp"
	[ "$(git hash-object "$DST/$local.tmp")" = "$blob" ] && [ "$(wc -c < "$DST/$local.tmp" | tr -d ' ')" = "$size" ] \
		|| { echo "$local: content check failed" >&2; exit 1; }
	mv "$DST/$local.tmp" "$DST/$local"; n=$((n + 1))
done < "$M"
echo "Fetched $n files from ROenglishRE ${COMMIT:0:7} into $DST"
