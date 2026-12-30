#!/usr/bin/env python3
"""tidy_backups.py -- move patch backups out of the repo, and stop new ones being uploaded.

Run from the repo root:   python3 tidy_backups.py
Look first, change nothing: python3 tidy_backups.py --list

  * Moves every backup (game.src.html.bak_..., assets.json.bak_..., and so on) to a folder
    called ABC-backups, beside the repo folder. Nothing is deleted.
  * Adds two lines to .gitignore so git skips backups from now on.
  * Never touches the game, the pictures or dist. Safe to run again any time.
"""
import os, re, shutil, sys
TAG='[tidy_backups]'; BAK=re.compile(r'\.(bak|BACKUP)([._-].*)?$'); SKIP={'.git','node_modules'}; RULES=['*.bak_*','*.bak.*']
def die(m): sys.exit(TAG+' '+m)
root=os.getcwd(); look='--list' in sys.argv[1:]
if [a for a in sys.argv[1:] if a!='--list']: die('ERROR: the only option is --list.')
if not (os.path.exists(os.path.join('src','game.src.html')) and os.path.exists('.gitignore') and os.path.isdir('.git')): die('ERROR: run this from the repo root (the folder that holds src, assets and dist). Nothing changed.')
dest=os.path.join(os.path.dirname(root),'ABC-backups'); found=[]
for d,ds,fs in os.walk(root):
    ds[:]=[x for x in ds if x not in SKIP]
    for f in fs:
        p=os.path.join(d,f)
        if BAK.search(f) and not os.path.islink(p): found.append(os.path.relpath(p,root))
found.sort(); mb=lambda n:'%.0f MB'%(n/1e6); total=sum(os.path.getsize(f) for f in found)
if look:
    for f in found: print('  %7.1f MB  %s'%(os.path.getsize(f)/1e6,f))
    print(TAG+' %d backups, %s. They would move to %s'%(len(found),mb(total),dest)); print(TAG+' Nothing changed.'); sys.exit()
moved=0
for f in found:
    to=os.path.join(dest,f); base=to; n=2
    while os.path.exists(to): to='%s (%d)'%(base,n); n+=1
    size=os.path.getsize(f)
    try:
        os.makedirs(os.path.dirname(to),exist_ok=True); shutil.move(f,to)
    except OSError as e: die('ERROR: could not move %s (%s). %d of %d moved; run this again to finish.'%(f,e,moved,len(found)))
    if os.path.getsize(to)!=size: die('ERROR: %s does not match after the move. Stopped.'%to)
    moved+=1
with open('.gitignore',encoding='utf-8',newline='') as h: g=h.read()
add=[r for r in RULES if r not in [l.strip() for l in g.splitlines()]]
if add:
    with open('.gitignore','a',encoding='utf-8',newline='') as h: h.write(('' if not g or g.endswith('\n') else '\n')+'\n# patch backups (moved to ../ABC-backups by tidy_backups.py)\n'+'\n'.join(add)+'\n')
print(TAG+' Moved %d backups (%s) to %s'%(moved,mb(total),dest) if moved else TAG+' No backups in the repo.')
print(TAG+' .gitignore '+('updated: new backups will not be uploaded.' if add else 'was already set.'))
if moved or add: print(TAG+' Next: commit and push in GitHub Desktop.')
