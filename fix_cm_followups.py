#!/usr/bin/env python3
"""
fix_cm_followups.py — the three open Crucible/Macbeth calls.

  1. Hecate 1E (Dark Magic) now does what the catalog says: her attack and block
     take either ABC type. Any ABC attached to her charges her attack until it is
     full, then her block (a Block ABC fills her attack; an Attack ABC spills
     into her block once the attack is full). Replaces the old "overflow only"
     rule. Card text comes from the catalog sync (run it WITHOUT --skip now).
  2. Renames so "Out, Damned Spot" belongs only to Lady Macbeth's base block:
       The Undone (Lady Macbeth III) attack  -> Here's the Smell of Blood
       Bookmark outdamnedspot                -> What's Done Is Done (id unchanged)
  3. Bug fix: "X+ per charged ABC" attacks ignored their printed base, so a
     40+/2 card dealt 30 at two charges. They now start at the base: Hale (new
     20+/2), Othello (40+/2), Desdemona (20+/1), Emilia (30+/2).
  4. Proctor and Hale buffs are catalog edits (catalog_edits_cm_followups.tsv),
     written into the game by the sync.

USAGE (repo root, after fix_precon_cm_engine.py):
  python3 fix_cm_followups.py
  python3 tools/sync_catalog.py --catalog catalog.xlsx --decks crucible,macbeth --apply
  python3 build.py
Writes src/game.src.html.bak.  Refuses to run twice.
"""
import os, shutil, sys
SRC = os.path.join('src', 'game.src.html')
EDITS = [
 [
  "Hecate 1E: either-type flag",
  "crossCharge:true,bookmarkCapActive:0}",
  "anyTypeCharge:true,bookmarkCapActive:0}",
  1
 ],
 [
  "Hecate 1E: either-type charging",
  "    if(act.fe && act.passive && act.passive.crossCharge){",
  "    /* Dark Magic, catalog version (fix_cm_followups): Hecate's moves take either ABC type.\n       Any ABC charges her attack until it is full, then her block. */\n    if(act.fe && act.passive && act.passive.anyTypeCharge){\n      const aNeed=(act.atk&&act.atk.cost!=null)?attackCostFor(side,act.atk):Infinity;\n      const bNeed=(act.blk&&act.blk.cost!=null)?blockCostFor(act,act.blk):Infinity;\n      const aRoom=act.atkCharge.length<aNeed, bRoom=act.blkCharge.length<bNeed;\n      if(card.type==='BLOCK' && aRoom){ pile=act.atkCharge; pushLog(`Dark Magic \\u2014 ${act.name} turns a \\u26DB into \\u2694.`); }\n      else if(card.type==='ATTACK' && !aRoom && bRoom){ pile=act.blkCharge; pushLog(`Dark Magic \\u2014 ${act.name} turns a \\u2694 into \\u26DB.`); }\n    }\n    if(act.fe && act.passive && act.passive.crossCharge){",
  1
 ],
 [
  "The Undone: attack renamed",
  "n:\"Out, Damned Spot\", t:\"“Screw your courag",
  "n:\"Here's the Smell of Blood\", t:\"“Screw your courag",
  1
 ],
 [
  "Bookmark renamed",
  "id:\"outdamnedspot\", name:\"Out, Damned Spot\"",
  "id:\"outdamnedspot\", name:\"What's Done Is Done\"",
  1
 ],
 [
  "perABC attacks honour their base",
  "  else if(ab.dmgType==='perABC') d=(ab.step||10)*ch.atkCharge.length;",
  "  else if(ab.dmgType==='perABC') d=(ab.base||0)+(ab.step||10)*ch.atkCharge.length;   /* fix_cm_followups: base was ignored */",
  1
 ]
]
def main():
    if not os.path.exists(SRC): sys.exit('Run from the repo root: %s not found.' % SRC)
    s = open(SRC, encoding='utf-8').read()
    if 'romeojuliet' not in s: sys.exit('This is not the live src/game.src.html.')
    if 'fix_cm_followups' in s: sys.exit('Already applied. Nothing changed.')
    if 'fix_precon_cm_engine' not in s: sys.exit('Run fix_precon_cm_data.py and fix_precon_cm_engine.py first. Nothing changed.')
    for label, a, _, n in EDITS:
        if s.count(a) != n: sys.exit('Anchor "%s" found %d times (need %d). Nothing changed.' % (label, s.count(a), n))
    for _, a, b, _ in EDITS: s = s.replace(a, b)
    shutil.copy2(SRC, SRC + '.bak')
    open(SRC, 'w', encoding='utf-8').write(s)
    print('fix_cm_followups: Hecate either-type charging, two renames, perABC base fix. Backup: %s.bak' % SRC)
if __name__ == '__main__': main()
