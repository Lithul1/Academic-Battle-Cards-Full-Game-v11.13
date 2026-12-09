#!/usr/bin/env python3
"""fix_duo_layout.py -- iPhone Duo layouts: the cover screen, and the open screen sideways and upright.

Run from the repo root:   python3 fix_duo_layout.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak this writes.
Needs:                    the board redesign (fix_board_layout_v1..v6).

WHAT IT DOES
  * Cover (about 466x678 pt): each page of the book is one row -- Backstage 2x2, Active, moves, deck and discard --
    so the squat cover fills edge to edge. Each Lens becomes a slim pill (opponent's at the top, yours over End Turn).
  * Open, sideways (about 890x626 pt): a two-page book. Left page: the battlefield. Right page: your desk --
    Inspect, End Turn and your hand. The phase tracker runs down the spine, on the hinge; nothing to tap sits there.
    A card opened from the hand reads on the right page and leaves the battlefield in view.
  * Open, upright (about 626x890 pt): the opponent above the hinge, you below; the phase spine lies on the fold.
  * Picked from the window size; every other phone, tablet and desktop keeps its current layout.
    Test on any browser with ?duo=c, ?duo=l or ?duo=p (or ?duo=off) after the address.
"""
import os, sys, shutil, datetime
JS=r'''/* fix_duo_layout */
/* fix_duo_layout: iPhone Duo postures. The cover (about 466x678), the open screen held sideways (about 890x626:
   battlefield on the left page, your desk on the right, phase spine on the hinge) and the open screen held upright
   (about 626x890: opponent above the hinge, you below). Each is one more grid for the same scaled stage; the parts and
   behaviour are the phone stage's. Other devices are untouched.
   Force a posture for testing: ?duo=c|l|p (or off) in the address, or localStorage abc_duo = c|l|p|off. */
const ABC_DUO_STAGE={ c:[466,678], l:[890,626], p:[626,890] };
function abcDuoForced(){
  try{ const q=(location.search.match(/[?&]duo=(c|l|p|off)\b/)||[])[1]; if(q) return q; }catch(e){}
  try{ const v=localStorage.getItem('abc_duo'); if(v==='c'||v==='l'||v==='p'||v==='off') return v; }catch(e){}
  return '';
}
function abcDuoPosture(){
  try{ if(localStorage.getItem('abc_layout')==='classic') return ''; }catch(e){}
  const f=abcDuoForced(); if(f==='off') return ''; if(f) return f;
  const w=window.innerWidth, h=window.innerHeight;
  if(h>w){ const r=h/w;
    if(w>=420 && w<=540 && r>=1.15 && r<=1.75) return 'c';     /* cover: wider and squatter than any iPhone */
    if(w>=560 && w<=720 && r>=1.15 && r<=1.75) return 'p';     /* open, upright */
    return ''; }
  const r=w/h;
  if(w>=780 && w<=1000 && h>=460 && h<=700 && r>=1.2 && r<=1.8) return 'l';   /* open, sideways */
  return '';
}
/* every Duo posture runs on the phone stage's parts (touch sizes, Inspect sheet, no tilt) */
const abcDuoPhoneBase=abcPhoneOn;
abcPhoneOn=function(){ if(abcDuoPosture()) return true; return abcDuoPhoneBase.apply(this,arguments); };
let abcDuoLast='';
function abcDuoSync(){
  const p=(S && APP.screen==='play' && document.body.classList.contains('abc-arena'))?abcDuoPosture():'', b=document.body.classList;
  b.toggle('abc-duo', !!p); b.toggle('abc-duo-c', p==='c'); b.toggle('abc-duo-l', p==='l'); b.toggle('abc-duo-p', p==='p');
  if(p) b.remove('abc-tilt');
  const st=document.querySelector('.abc-stage');
  if(st && p){ const d=ABC_DUO_STAGE[p]; st.style.setProperty('--abc-k', Math.min(window.innerWidth/d[0], window.innerHeight/d[1]).toFixed(4)); }
  if(p!==abcDuoLast){ abcDuoLast=p; try{ fitNames(); }catch(e){} }
  return p;
}
const abcDuoFitBase=abcArenaFit;
abcArenaFit=function(){ const r=abcDuoFitBase.apply(this,arguments); if(r) abcDuoSync(); return r; };
const abcDuoSyncBase=abcLayoutSync;
abcLayoutSync=function(){ const on=abcDuoSyncBase.apply(this,arguments); if(!on){ const b=document.body.classList; b.remove('abc-duo','abc-duo-c','abc-duo-l','abc-duo-p'); abcDuoLast=''; } return on; };
if(typeof window!=='undefined') window.ABC_DUOX={ posture:abcDuoPosture, sync:abcDuoSync, stage:ABC_DUO_STAGE };
'''
CSS=r'''
/* fix_duo_layout */
/* ===== iPhone Duo postures: three more grids for the same stage (see the fix_duo_layout script block) ===== */
/* ---------- C: cover, 466x678. Each page is one row: Backstage 2x2 | Active | moves | piles ---------- */
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .abc-stage{width:466px;height:678px;grid-template-columns:8px 118px 140px 124px 68px 8px;grid-template-rows:48px 176px 34px 176px 42px 50px 152px}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .board::before{grid-column:2/6;grid-row:2}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .board::after{grid-column:2/6;grid-row:4}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .side-meta{grid-column:2;grid-row:1}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .tb-btns{grid-column:3/6;grid-row:1;margin-right:58px}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .logtoggle{grid-column:5;grid-row:1}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .bench{grid-column:2;display:grid!important;grid-template-columns:repeat(2,54px);justify-content:center;align-content:center;gap:5px!important;padding-left:0}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .bench{grid-row:2}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .you-side .bench{grid-row:4}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .bench-mini{width:54px!important;height:80px!important}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .side .char{grid-column:3;justify-self:center;align-self:center}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .char{grid-row:2}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .you-side .char{grid-row:4}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .piles{grid-column:5;flex-direction:column!important;justify-self:center;align-self:center!important;margin:0!important}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .piles{grid-row:2}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .you-side .piles{grid-row:4}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .phasehud{grid-row:3}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .kos.opp,body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .kos.you{grid-row:3}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .turnbar{grid-row:3}
/* each Lens becomes a pill: the opponent's in the top strip, yours on the line above End Turn */
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .lenschip{flex-direction:row!important;align-items:center;text-align:left;width:auto!important;max-width:100%!important;min-height:0;height:40px;padding:3px 26px 3px 6px;gap:6px;align-self:center;justify-self:stretch}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .lenschip .lc-port{width:28px;height:28px;flex:0 0 28px}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .lenschip .lc-thesis{white-space:nowrap}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .lenschip.empty{min-height:0;height:36px;justify-content:center;padding:3px 6px}
/* the cover's Lens labels sit on the table, not a page: dark plate, light text */
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .lenschip.empty{background:#3a332a;border:2px dashed #6a5d4a}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .lenschip.empty .lc-none{color:#cfc3a8}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .lenschip{grid-column:3;grid-row:1;width:100px!important;max-width:100px!important;margin:0 0 0 4px!important;align-self:center;justify-self:start;padding-right:6px}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .lenschip .lc-thesis,body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .lenschip .lc-toggle{display:none}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .lenschip .lc-nm,body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .lenschip .lc-none{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:9.5px}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .you-side .lenschip{grid-column:3/6;grid-row:5}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .you-side .side-meta{grid-column:2;grid-row:5;align-self:center}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .actions{grid-column:2/6;grid-row:6;justify-content:flex-end;align-self:center}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .hand-wrap{grid-column:1/7;grid-row:7}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .hand .hc{margin-left:calc(min(0px, (420px - var(--n,1) * var(--card-w)) / max(1, var(--n,1) - 1)))!important}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .hand .hc:first-child{margin-left:0!important}

/* ---------- L: open sideways, 890x626. Left page = battlefield, spine on the hinge, right page = your desk ---------- */
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .abc-stage{width:890px;height:626px;grid-template-columns:10px 118px 146px 140px 17px 28px 14px 403px 14px;grid-template-rows:52px 98px 170px 36px 170px 98px 2px}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .board::before{grid-column:2/5;grid-row:2/4}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .board::after{grid-column:2/5;grid-row:5/7}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .opp-side .side-meta{grid-column:2/4;grid-row:1}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .bench{grid-column:2/4}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .piles{grid-column:4}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .kos.opp,body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .kos.you,body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .turnbar{grid-column:2/5}
/* the phase tracker runs down the spine, over the hinge (read-only: nothing to tap there) */
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .phasehud{grid-column:6;grid-row:1/8;flex-direction:column;justify-content:center;align-items:center;gap:10px;padding:0!important;
  border-top:0;border-bottom:0;border-left:2px solid #E3A92B;border-right:2px solid #E3A92B;box-shadow:inset 6px 0 10px -6px #000,inset -6px 0 10px -6px #000}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .phasehud .ph{writing-mode:vertical-rl;padding:8px 2px!important}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .phasehud .ph-arrow{transform:rotate(90deg)}
/* your desk */
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .tb-btns{grid-column:8;grid-row:1;margin-right:58px}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .logtoggle{grid-column:8;grid-row:1}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .abc-inspect,body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .abc-inspect:has(.ai-dossier),body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .abc-inspect:has(.ai-lens){display:flex!important;position:relative!important;left:auto;right:auto;top:auto;bottom:auto;
  grid-column:8!important;grid-row:2/5!important;align-self:stretch;margin:6px 0 0;padding:8px;background:rgba(29,25,21,.6);border:2px solid #4a4136;border-radius:12px;box-shadow:none;
  pointer-events:auto;overflow:auto;z-index:3}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .abc-inspect .hc{width:180px!important}
/* touch screen: nothing hovers; say how to fill the desk */
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .abc-inspect .ai-empty{font-size:0!important}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .abc-inspect .ai-empty::after{content:"Tap \24D8 on a character, or a Lens, to read it here. Tap a hand card to open it on this page.";font-size:12px;letter-spacing:1px}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .you-side .side-meta{grid-column:8;grid-row:5;align-self:start;justify-self:start;margin-top:10px!important}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .actions{grid-column:8;grid-row:5;align-self:start;justify-self:end;margin-top:4px!important}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .hand-wrap{grid-column:8;grid-row:5/8;align-self:end}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .hand .hc{margin-left:calc(min(0px, (380px - var(--n,1) * var(--card-w)) / max(1, var(--n,1) - 1)))!important}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .hand .hc:first-child{margin-left:0!important}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .feed{left:auto!important;right:14px!important;width:400px!important}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .log{right:14px!important;width:400px!important}
/* a card opened from the hand reads on the right page, leaving the battlefield in view */
body.abc-duo-l[data-screen="play"] .modal-bg:has(>.hand-view){left:50%!important;right:0!important;width:auto!important;padding-left:16px}

/* ---------- P: open upright, 626x890. Opponent above the hinge, you below it ---------- */
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .abc-stage{width:626px;height:890px;grid-template-columns:12px 124px 156px 150px 172px 12px;grid-template-rows:52px 116px 261px 32px 196px 56px 177px}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .board::before{grid-column:2/6;grid-row:2/4}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .board::after{grid-column:2/6;grid-row:5}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .side-meta{grid-column:2/4;grid-row:1}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .tb-btns{grid-column:4/6;grid-row:1;margin-right:58px}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .logtoggle{grid-column:5;grid-row:1}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .bench{grid-column:2/6;grid-row:2;justify-content:center;padding-left:0}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .bench-mini{width:66px!important;height:96px!important}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .lenschip{grid-column:2;grid-row:3}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .char{grid-column:3;grid-row:3}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .piles{grid-column:5;grid-row:3;justify-self:center;margin:0!important}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .phasehud,body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .turnbar{grid-column:2/6;grid-row:4}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .kos.opp,body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .kos.you{grid-row:4}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .lenschip{grid-column:2;grid-row:5;align-self:start;margin-top:12px!important}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .piles{grid-column:2;grid-row:5;align-self:end!important;justify-self:center;margin:0 0 12px!important}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .char{grid-column:3;grid-row:5}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .bench{grid-column:5;grid-row:5;display:grid!important;grid-template-columns:repeat(2,64px);justify-content:center;align-content:center;gap:6px!important;padding-left:0}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .bench-mini{width:64px!important;height:88px!important}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .side-meta{grid-column:2;grid-row:6;align-self:center}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .actions{grid-column:3/6;grid-row:6;align-self:center}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .hand-wrap{grid-column:1/7;grid-row:7}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .hand .hc{margin-left:calc(min(0px, (560px - var(--n,1) * var(--card-w)) / max(1, var(--n,1) - 1)))!important}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .hand .hc:first-child{margin-left:0!important}
'''

SRC=os.path.join('src','game.src.html'); MARK='/* fix_duo_layout */'
def apply(s, TAG):
    if MARK in s: sys.exit(f'{TAG} Already applied -- nothing to do.')
    for need,who in [('function abcArenaFit(','fix_board_layout_v1.py'),('function abcPhoneOn(','fix_board_layout_v4.py'),('function abcLayoutSync(','fix_board_layout_v1.py')]:
        if need not in s: sys.exit(f'{TAG} ERROR: run {who} first. Nothing written.')
    for l,a in [('end of <head> styles',"</style>\n</head>"),('JS insertion point',"function menuScreen(){\n")]:
        if s.count(a)!=1: sys.exit(f'{TAG} ERROR: anchor "{l}" found {s.count(a)} times (expected 1). Nothing written.')
    s=s.replace("</style>\n</head>",CSS+"</style>\n</head>",1)
    s=s.replace("function menuScreen(){\n",JS+"\nfunction menuScreen(){\n",1)
    for need in [MARK,'function abcDuoPosture(','abc-duo-l[data-screen="play"]']:
        if need not in s: sys.exit(f'{TAG} ERROR: post-check failed ({need}). Nothing written.')
    return s

TAG='[fix_duo_layout]'
if not os.path.exists(SRC): sys.exit(f'{TAG} ERROR: run from the repo root (src/game.src.html not found).')
s=apply(open(SRC,encoding='utf-8').read(),TAG)
bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
open(SRC,'w',encoding='utf-8').write(s)
print(f'{TAG} Applied.  Backup:',bak); print(f'{TAG} Next: python3 build.py')
