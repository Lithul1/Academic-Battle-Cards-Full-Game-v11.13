#!/usr/bin/env python3
"""fix_duo_cardview.py -- iPhone Duo, open sideways: a card opened from the hand fits the right page.

Run from the repo root:   python3 fix_duo_cardview.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak this writes.
Needs:                    fix_duo_layout.py, fix_dragdrop_cards.py.

WHAT IT FIXES
  Sideways on the Duo, a card opened from the hand reads on the right page. The card view lays the card and its
  buttons side by side, so a Lens (468 pt) crossed the fold onto the battlefield, and Bookmark and Act cards
  (436 pt) reached within 5 pt of it. On that page only, the buttons now sit under the card, and a Lens is sized to
  the page's height (about 344 pt wide; its text keeps its readable size). Trivia cards were already fine.
"""
import os, sys, shutil, datetime
TAG='[fix_duo_cardview]'; SRC=os.path.join('src','game.src.html'); MARK='/* fix_duo_cardview */'
P='body.abc-duo-l[data-screen="play"] .modal-bg:has(>.hand-view)>.hand-view'
CSS=('\n'+MARK+'\n/* sideways Duo: the card view stacks its buttons under the card so it fits the right page */\n'
  +P+' .hv2-row{flex-direction:column;align-items:center;gap:10px}\n'
  +P+' .hv2-acts{flex-direction:row;gap:10px;padding:0}\n'
  +P+' .hv2-lens{width:min(392px,calc((96vh - 120px)*1524/2180),calc(50vw - 48px))!important}\n'
  +P+' .hc:not(.hv2-lens){max-width:min(360px,calc(50vw - 48px))!important}\n')
def apply(s):
    if MARK in s: sys.exit(f'{TAG} Already applied -- nothing to do.')
    for need,who in [('/* fix_duo_layout */','fix_duo_layout.py'),('.hv2-row{','fix_dragdrop_cards.py')]:
        if need not in s: sys.exit(f'{TAG} ERROR: run {who} first. Nothing written.')
    a="</style>\n</head>"
    if s.count(a)!=1: sys.exit(f'{TAG} ERROR: anchor "end of <head> styles" found {s.count(a)} times (expected 1). Nothing written.')
    s=s.replace(a,CSS+a,1)
    if MARK not in s: sys.exit(f'{TAG} ERROR: post-check failed. Nothing written.')
    return s
if __name__=='__main__':
    if not os.path.exists(SRC): sys.exit(f'{TAG} ERROR: run from the repo root (src/game.src.html not found).')
    s=apply(open(SRC,encoding='utf-8').read())
    bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
    open(SRC,'w',encoding='utf-8').write(s)
    print(f'{TAG} Applied.  Backup:',bak); print(f'{TAG} Next: python3 build.py')
