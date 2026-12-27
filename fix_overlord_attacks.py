#!/usr/bin/env python3
"""fix_overlord_attacks.py -- lets the Sensory Over-lord actually attack.

Run from the repo root:   python3 fix_overlord_attacks.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak file this writes.

THE BUG
  His Sensory Overload and Disorient are written to cost 0 ABC, but attackCostFor() raises every attack to at least 1.
  He never holds ABC cards, so the game says "Opponent cannot pay for Sensory Overload" and passes his turn.
  Only Amplify and Recalibrate ever happened.

THE FIX
  One line in attackCostFor(): the minimum of 1 no longer applies to a zero-cost attack by the Over-lord.
  Every other attack in the game costs what it did before.

  This makes the final boss much harder than he has been: 40 damage a hit, 50 below two thirds health, 65 below one
  third, and 20 more after Amplify. Those are the numbers already written in the game.
"""
import os, sys, shutil, datetime
TAG='[fix_overlord_attacks]'; SRC=os.path.join('src','game.src.html'); MARK='/* fix_overlord_attacks */'
OLD="    cost=Math.max(1,cost);\n  }\n  return cost;\n}\nfunction playCrit(side,idx){\n"
NEW="    cost=Math.max((act&&act._overlord&&ab.cost===0)?0:1,cost);   /* fix_overlord_attacks */\n  }\n  return cost;\n}\nfunction playCrit(side,idx){\n"
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if MARK in s: die('Already applied -- nothing to do.')
if 'function overlordTurn(' not in s: die('ERROR: overlordTurn() not found. Nothing written.')
if s.count(OLD)!=1: die('ERROR: anchor "attackCostFor minimum" found %d times (expected 1). Nothing written.'%s.count(OLD))
new=s.replace(OLD,NEW,1); stamp=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
shutil.copyfile(SRC,SRC+'.bak_'+stamp)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print('%s Applied. Backup: %s.bak_%s'%(TAG,SRC,stamp)); print(TAG+' Next: python3 build.py')
