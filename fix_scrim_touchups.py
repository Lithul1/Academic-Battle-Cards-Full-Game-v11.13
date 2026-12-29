#!/usr/bin/env python3
"""fix_scrim_touchups.py -- two small fixes.

  * Lit Scrim map: your book stands on the node, in front of it, instead of beside and behind it.
  * Shop packs: an Ultra is a 5 percent chance per rare card. Before, packs dealt Ultras as often as ordinary First Editions.

Run from the repo root:   python3 fix_scrim_touchups.py
                          python3 build.py
Needs fix_scrim_cast.py (the kit books). Works before or after fix_corrupted_ultras.py. Undo: restore src/game.src.html from the .bak_touchups file this writes.
"""
import os, sys, shutil, datetime
TAG='[fix_scrim_touchups]'; SRC=os.path.join('src','game.src.html'); MARK='/* fix_scrim_touchups */'
E=[('book on the map', """const t=document.querySelector('.st-token'); if(t) t.innerHTML='<g transform="translate(29 24)">""",
    """/* fix_scrim_touchups */ const v=document.getElementById('smapLines'), t=v&&v.querySelector('.st-token'), o=document.getElementById('smapTop'); if(o) o.remove(); if(t){ const n=v.cloneNode(false); n.id='smapTop'; n.style.zIndex='3'; n.appendChild(t); v.after(n); } if(t) t.innerHTML='<g transform="translate(0 6)">"""),
   ('walking', "const tok=svg.querySelector('.st-token');", "const tok=document.querySelector('.st-token');"),
   ('headroom above Start', "</style>\n</head>", "/* fix_scrim_touchups: room for the book above Start */ .st-tome #smap.st-route{padding-top:32px!important}\n</style>\n</head>"),
   ('pack odds', "if(r==='C'){ var fresh=", "if(r==='R'){ var ul=function(o){ var f=o.k==='cmd'&&firstedById(o.id); return !!f&&f.tier==='ultra'; }, pl=a.filter(function(o){ return !ul(o); }), ut=a.filter(ul); if(pl.length&&ut.length) a=Math.random()<0.05?ut:pl; }   /* fix_scrim_touchups */\n    if(r==='C'){ var fresh=")]
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if 'fix_scrim_touchups' in s: die('Already applied -- nothing to do.')
if 'function scBook(' not in s: die('ERROR: run fix_scrim_cast.py first. Nothing written.')
for l,a,b in E:
    if s.count(a)!=1: die('ERROR: anchor "%s" found %d times (expected 1). Nothing written.'%(l,s.count(a)))
new=s
for l,a,b in E: new=new.replace(a,b,1)
bak=SRC+'.bak_touchups_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print(TAG+' Applied. Backup: '+bak); print(TAG+' Next: python3 build.py')
