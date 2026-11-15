#!/usr/bin/env python3
"""
fix_crucible_buffs.py — Crucible buffs (Act cards; the base cards come from the catalog sync).

  Hale's line            Hale 110 (catalog) -> The Witch Hunter 130 -> The Broken Minister 150 HP
  Voice of the Court     Mark Them 30/2 -> 50/2
  Mary Warren            60/2 (catalog)
  Proctor 1E             Righteous Denunciation: +30 for every fallen ally, to +90 (catalog)

  Also fixes: "for every fallen ally" bonuses counted an archived Critical Lens as
  a fallen ally (an unfulfilled Lens thesis is filed in the same pile as knocked-
  out characters). Now only knocked-out characters count. A commander that
  returns to your hand is not a fallen ally.

USAGE (repo root, after fix_cm_followups.py):
  python3 fix_crucible_buffs.py
  python3 tools/sync_catalog.py --catalog catalog.xlsx --decks crucible,macbeth --apply
  python3 build.py
Writes src/game.src.html.bak.  Refuses to run twice.
"""
import os, shutil, sys
SRC = os.path.join('src', 'game.src.html')
EDITS = [
 [
  "The Witch Hunter (Hale II): 100 -> 130 HP",
  "name:\"The Witch Hunter\", hp:100,",
  "name:\"The Witch Hunter\", hp:130,",
  1
 ],
 [
  "The Broken Minister (Hale III): 130 -> 150 HP",
  "name:\"The Broken Minister\", hp:130,",
  "name:\"The Broken Minister\", hp:150,",
  1
 ],
 [
  "Voice of the Court: 30/2 -> 50/2",
  "Inflict 🪢 Tear.\", cost:2, dmg:30, inflict:\"tear\", label:\"30/2\"}, blk:{n:\"",
  "Inflict 🪢 Tear.\", cost:2, dmg:50, inflict:\"tear\", label:\"50/2\"}, blk:{n:\"",
  1
 ],
 [
  "fallen-ally bonuses count knocked-out characters only",
  "  if(ps.koStep) bonus += (P.grave?P.grave.length:0)*ps.koStep;",
  "  if(ps.koStep) bonus += (P.grave?P.grave.filter(function(g){ return !g._critArchive; }).length:0)*ps.koStep;   /* fix_crucible_buffs: archived Lenses are not fallen allies */",
  1
 ]
]
def main():
    if not os.path.exists(SRC): sys.exit('Run from the repo root: %s not found.' % SRC)
    s = open(SRC, encoding='utf-8').read()
    if 'romeojuliet' not in s: sys.exit('This is not the live src/game.src.html.')
    if 'fix_crucible_buffs' in s: sys.exit('Already applied. Nothing changed.')
    if 'fix_cm_followups' not in s: sys.exit('Run fix_cm_followups.py first. Nothing changed.')
    for label, a, _, n in EDITS:
        if s.count(a) != n: sys.exit('Anchor "%s" found %d times (need %d). Nothing changed.' % (label, s.count(a), n))
    for _, a, b, _ in EDITS: s = s.replace(a, b)
    shutil.copy2(SRC, SRC + '.bak')
    open(SRC, 'w', encoding='utf-8').write(s)
    print('fix_crucible_buffs: Hale line HP, Voice of the Court 50/2, fallen-ally count fixed. Backup: %s.bak' % SRC)
if __name__ == '__main__': main()
