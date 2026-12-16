#!/bin/bash
# Recall check: list words hunspell doesn't know in the strings of FILE lines FROM..TO, most
# frequent first. Item, monster, skill, NPC and map names are whitelisted via work/ref/names.dic
# (run mkref.py first). Compare the output with an agent's proposals to see what it skipped.
# Usage (from the repo root): tools/metaling/proofread/spell.sh FILE FROM TO
here=$(dirname "$(readlink -f "$0")")
sed -n "$2,$3p" "$1" | awk -v o="$2" '!/^\s*\/\// {n=split($0,a,"\""); for(i=2;i<=n;i+=2){s=a[i]; gsub(/\^[0-9A-Fa-f]{6}/," ",s); print (NR+o-1)"\t"s}}' \
  | cut -f2 | hunspell -d en_US -p "$here/work/ref/names.dic" -l | sort | uniq -c | sort -rn
