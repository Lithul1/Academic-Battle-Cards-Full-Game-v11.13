#!/usr/bin/env python3
"""
fix_block_multigrant.py — a block's "grant" may list several statuses.

  Rebecca Nurse's block text: "Gain ✨ Highlight and 🛡️ Laminate after a successful
  block." With this patch her catalog blk_extra_json can be
      {"grant": ["highlight", "laminate"]}
  and both are granted whenever she blocks (the block is charged and used). A single
  status ("grant": "laminate") still works exactly as before. The log now names the
  status properly ("Laminate" instead of "laminate").

USAGE (repo root):  python3 fix_block_multigrant.py   then sync + build.
Writes src/game.src.html.bak.  Refuses to run twice.
"""
import os, shutil, sys
SRC = os.path.join('src', 'game.src.html')
A = "    if(b.grant){ grant(def,b.grant); pushLog(`${def.name} gains ${b.grant}.`); }"
B = "    if(b.grant){ [].concat(b.grant).forEach(function(k){ if(grant(def,k)!==false) pushLog(`${def.name} gains ${statusName(k)}.`); }); }   /* fix_block_multigrant */"
def main():
    if not os.path.exists(SRC): sys.exit('Run from the repo root: %s not found.' % SRC)
    s = open(SRC, encoding='utf-8').read()
    if 'fix_block_multigrant' in s: sys.exit('Already applied. Nothing changed.')
    if s.count(A) != 1: sys.exit('Anchor found %d times (need 1). Nothing changed.' % s.count(A))
    shutil.copy2(SRC, SRC + '.bak')
    open(SRC, 'w', encoding='utf-8').write(s.replace(A, B))
    print('fix_block_multigrant: blocks can grant several statuses. Backup: %s.bak' % SRC)
if __name__ == '__main__': main()
