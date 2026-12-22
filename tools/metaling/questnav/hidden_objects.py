#!/usr/bin/env python3
"""Invisible quest objects (milestone step 4, "finding" quests).

Lists NPCs in quest, job and instance scripts that use an invisible sprite (111, 139, 844, ...) and give items or
change variables. "click to search" ones have dialog; "walk-in trigger" ones only react to OnTouch. "cue" means the
object already shows an effect when the player comes close (OnTouch specialeffect), as in Thanatos Tower.
Run from the repo root after the proofread mkref.py:  tools/metaling/.venv/bin/python -I tools/metaling/questnav/hidden_objects.py .
Rough heuristic: check any object by reading its script.
"""
import re, sys, collections
repo=sys.argv[1]
files=[l.split('\t')[2].strip() for l in open(f'{repo}/tools/metaling/proofread/work/files.tsv').read().splitlines()[1:]]
INV={'111','139','844','32767','-1','HIDDEN_NPC','CLEAR_NPC','HIDDEN_WARP_NPC'}
hdr=re.compile(r'^([a-z0-9_@\-]+),(\d+),(\d+)(?:,\d+)?\t(script|duplicate\(([^)]*)\))\t([^\t]+)\t([^,{\s]+)(?:,(\d+),(\d+))?')
npcs={}; bodies=collections.defaultdict(str); order=[]
for f in files:
    if not re.search(r'/(quests|jobs|instances)/',f): continue
    cur=None
    for line in open(f'{repo}/{f}',encoding='utf-8',errors='replace'):
        m=hdr.match(line)
        if m:
            name=m.group(6); cur=(f,name)
            npcs[cur]=dict(map=m.group(1),x=m.group(2),y=m.group(3),spr=m.group(7),touch=bool(m.group(8)),dup=m.group(5))
            order.append(cur); continue
        if re.match(r'^(-|function)\t|^\S+\t(script|function)\t',line): cur=None; continue
        if cur: bodies[cur]+=line.split('//')[0]
# duplicates inherit body
for k,v in npcs.items():
    if v['dup']:
        src=[b for (ff,n),b in bodies.items() if ff==k[0] and n==v['dup']]
        if src: bodies[k]=src[0]
cls=collections.Counter(); perfile=collections.defaultdict(collections.Counter); ex=collections.defaultdict(list)
for k in order:
    v=npcs[k]; b=bodies[k]
    if v['spr'] not in INV: continue
    prog=re.search(r'\b(getitem|setquest|changequest|completequest|set\s+[a-zA-Z]\w*\s*,|\b[a-zA-Z]\w*\s*[+-]?=\s*[\d\w]|\+\+)',b) and not re.search(r'^\s*\$',b)
    if not prog: continue
    dialog=bool(re.search(r'\bmes\b',re.sub(r'OnTouch\w*:.*?(?=\n\w+:|\Z)','',b,flags=re.S)))
    kind='click to search' if dialog else 'walk-in trigger'
    cue = 'cue' if (v['touch'] and re.search(r'OnTouch\w*:[^}]*?specialeffect', b, re.S)) else 'nocue'
    if kind=='click to search': cls[('search',cue)]+=1
    cls[kind]+=1; perfile[k[0]][kind]+=1; ex[(k[0],kind)].append(f"{k[1]} {v['map']},{v['x']},{v['y']}")
for k,n in cls.items(): print(k,n)
print()
for f,c in sorted(perfile.items(), key=lambda x:-x[1]['click to search'])[:35]:
    print(f"{c['click to search']:3d} search {c['walk-in trigger']:3d} trigger  {f}  e.g. {', '.join(ex[(f,'click to search')][:3])}")
