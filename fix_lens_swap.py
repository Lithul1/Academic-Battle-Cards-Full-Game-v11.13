#!/usr/bin/env python3
"""fix_lens_swap.py -- restores Critical Lens swapping (a regression from fix_dragdrop_cards).

Run from the repo root:   python3 fix_lens_swap.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak this writes.
Needs:                    fix_dragdrop_cards.py.

WHAT IT DOES
  The game has always let you play a new Lens while one is active: the old Lens is archived with no reward
  (playCrit). fix_dragdrop_cards greyed out Play in the card view and stopped Lenses from dragging while one
  was active, so the swap became impossible. This patch:
  * Card view: the button reads "Swap" (icon "⇄") and is enabled; the note says which Lens will be archived.
  * Drag: a Lens drags onto the Lens slot while one is active; the chip reads "Swap Lens · archives <old>".
  * Hand: Lens cards stay lit during your Strategize phase, with "Tap to swap" instead of "A Lens is already active".
  The swap itself is the game's own playCrit -- unchanged.
"""
import os, sys, shutil, datetime
TAG='[fix_lens_swap]'; SRC=os.path.join('src','game.src.html'); MARK='/* fix_lens_swap */'
R=[
 ('drag kind', 1,
  "if(c.cat==='crit') return (S&&S.you&&!S.you.crit)?'lens':'';",
  "if(c.cat==='crit') return (S&&S.you)?'lens':'';   "+MARK),
 ('drop chip', 1,
  "label:'Equip Lens'});",
  "label:(S.you&&S.you.crit)?('Swap Lens \\u00b7 archives '+abcDdShort(S.you.crit.name)):'Equip Lens'});"),
 ('card-view button', 1,
  "B('hv2-play','playhand','▶','Play','',lensBusy,lensBusy?'A Lens is already active':'Play card');",
  "B('hv2-play'+(lensBusy?' hv2-swap':''),'playhand',lensBusy?'⇄':'▶',lensBusy?'Swap':'Play','',false,lensBusy?('Swap Lenses: '+S.you.crit.name+' is archived with no reward'):'Play card');"),
 ('card-view note', 1,
  "${lensBusy?'<div class=\"hv2-note\">A Lens is already active</div>':''}",
  "${lensBusy?'<div class=\"hv2-note\">Swapping archives <b>'+String(S.you.crit.name).replace(/</g,'&lt;')+'</b> \\u2014 no reward, and its thesis progress is lost.</div>':''}"),
 ('hand lens lit', 2,
  "cp=straty && !you.crit;",
  "cp=straty;"),
 ('hand lens footer', 2,
  "you.crit?'A Lens is already active':'Tap to deploy'",
  "you.crit?'Tap to swap':'Tap to deploy'"),
]
def apply(s):
    if MARK in s: sys.exit(f'{TAG} Already applied -- nothing to do.')
    if 'function abcDdKind(' not in s: sys.exit(f'{TAG} ERROR: run fix_dragdrop_cards.py first. Nothing written.')
    for l,n,a,b in R:
        if s.count(a)!=n: sys.exit(f'{TAG} ERROR: anchor "{l}" found {s.count(a)} times (expected {n}). Nothing written.')
    for l,n,a,b in R: s=s.replace(a,b)
    if MARK not in s or 'A Lens is already active' in s: sys.exit(f'{TAG} ERROR: post-check failed. Nothing written.')
    return s
if __name__=='__main__':
    if not os.path.exists(SRC): sys.exit(f'{TAG} ERROR: run from the repo root (src/game.src.html not found).')
    s=apply(open(SRC,encoding='utf-8').read())
    bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
    open(SRC,'w',encoding='utf-8').write(s)
    print(f'{TAG} Applied.  Backup:',bak); print(f'{TAG} Next: python3 build.py')
