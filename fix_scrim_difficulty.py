#!/usr/bin/env python3
"""fix_scrim_difficulty.py -- Lit Scrim: enemies that play to win.

Run from the repo root:   python3 fix_scrim_difficulty.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak file this writes.
Needs:                    nothing else. Order with the other patches does not matter.

WHAT IT DOES
  * The AI's skill level finally follows the difficulty you pick, and in Lit Scrim it rises with the act.
  * Enemies in Lit Scrim draw more cards, so they attack more often.
  * Typecast: from Act II, your Active takes extra damage from its fourth turn in a row until you switch.
  * After a loss that does not end the run, the team regroups at 70% health instead of 40%.

TO TUNE
  Every number is in SD, at the top of the JS block. SD.on=false turns all of it off.
"""
import os, sys, re, shutil, datetime
JS=r'''/* fix_scrim_difficulty */ /* ---- enemies that play to win ----
   1. The AI's skill level was never passed on, so every enemy in every mode thought like Honor Roll. It now follows the difficulty you pick,
      and in Lit Scrim it rises with the act (SD.level). The levels themselves (AI_PROFILES) are unchanged.
   2. In Lit Scrim, enemies attach two cards a turn but drew only one, so they ran dry. They draw more (SD.draw, a half means every other turn), up to SD.hand cards.
   3. Typecast: from Act II (SD.typeAct), a character of yours who starts a fourth turn in a row as the Active takes +SD.type from every hit
      until you switch. Not when nobody else is standing.
   4. After a loss that does not end the run, your team regroups at SD.regroup of its health (it was 40%), so a retry is a real chance.
   Enemy health and printed damage are not touched. Doctoral semesters count as Act VII. */
const SD={ on:true, menus:true, level:['honorroll','deanslist','deanslist','deanslist','valedictorian','valedictorian','valedictorian'], draw:[1,0,.5,.5,.5,1,1], drawBig:[0,0,0,0,.5,.5,.5], drawElite:[0,0,0,0,0,0,0], hand:9, typeAct:2, typeTurns:4, type:10, regroup:.7 };
function sdAct(){ return SCRIM.doctoral?7:Math.max(1,Math.min(7,SCRIM.act||1)); }
function sdLevel(){ if(!SD.on) return null; if(S&&S.scrim){ const e=(S.scrim.node||{}).type==='elite'; return SD.level[Math.min(sdAct(),e?4:7)-1]; } if(!SD.menus||!S||S.arena||!APP||APP.mode==='arena') return null; return DIFFICULTY[APP.difficulty]?APP.difficulty:null; }
{ const was=aiProfile; aiProfile=function(){ const k=sdLevel(); return (k&&window.AI_PROFILES[k])||was.apply(this,arguments); }; }
function sdDraw(p){ if(!SD.on||!S.scrim||S.turn!=='opp') return 0; const n=S.scrim.node||{}, a=(n.type==='elite'?SD.drawElite:n.boss||n.superboss||n.corrupted?SD.drawBig:SD.draw)[sdAct()-1], t=S._sdT=(S._sdT||0)+1, k=Math.floor(a*t+1e-6)-Math.floor(a*(t-1)+1e-6); return Math.max(0,Math.min(k,SD.hand-p.hand.length-1)); }
function sdRegroup(m){ return Math.max(1,Math.round(m*(SD.on?SD.regroup:.4))); }
/* elites already bring three characters at 1.35 health, so they stop at Dean's List and draw no extra */
/* how many of your turns in a row the same character has opened as the Active */
function sdTypecast(c){ const L=S&&S._lead; return !!(SD.on&&c&&L&&L.uid===c.uid&&L.n>=SD.typeTurns&&S.scrim&&(SCRIM.doctoral||(SCRIM.act||1)>=SD.typeAct)&&c.hp>0&&S.you.team.some(function(t){ return t!==c&&t.hp>0; })); }
function sdHit(side,def){ if(side!=='opp'||!sdTypecast(def)) return 0; pushLog('Typecast: '+def.name+' has held the lead too long \u2014 +'+SD.type+' damage.'); return SD.type; }
function sdTurn(){ if(!S||S.over||!S.scrim||S.turn!=='you') return; const a=active(S.you); if(!a) return; const L=S._lead; S._lead=L&&L.uid===a.uid?{uid:a.uid,n:L.n+1}:{uid:a.uid,n:1};
  if(sdTypecast(a)&&S._lead.n===SD.typeTurns){ pushLog(a.name+' is Typecast: +'+SD.type+' from every hit until someone else takes the lead.'); if(!S._typeTold){ S._typeTold=1; toast(a.name+' is Typecast. Switch, or take +'+SD.type+' from every hit.'); } } }
{ const start=startTurn, sw=doSwitch, keys=statusKeys, help=statusHelpModal;
  startTurn=function(){ try{ sdTurn(); }catch(e){} return start.apply(this,arguments); };
  /* a switch on your own turn counts as that turn; one forced on the enemy's turn starts fresh */
  doSwitch=function(p){ const b=p&&p.activeIdx, r=sw.apply(this,arguments); if(S&&S.scrim&&p===S.you&&p.activeIdx!==b){ const a=active(p); S._lead={uid:a.uid,n:S.turn==='you'?1:0}; } return r; };
  const word=function(){ if(!window.STATUS_HELP.typecast) window.STATUS_HELP.typecast={ n:'Typecast', ic:'TC', tone:'neg', t:'Typecast \u2014 too long in the lead. Enemies know the part by heart: <b>+'+SD.type+' damage</b> from every hit.', fix:'<b>Switch</b> to another character. You can switch once each turn, free, before you attack.' }; };
  statusKeys=function(c){ const o=keys.apply(this,arguments); if(sdTypecast(c)){ word(); o.unshift('typecast'); } return o; };
  statusHelpModal=function(){ word(); return help.apply(this,arguments); }; }
if(typeof window!=='undefined') window.ABC_SD={ cfg:SD, level:function(){ return S?aiProfile().name:''; }, draw:function(){ return sdDraw(S.opp); }, lead:function(){ return S&&S._lead; }, typecast:function(){ return sdTypecast(active(S.you)); } };'''
EDITS=[
 ('enemy draw',"  let drawn=0;\n  while(p.hand.length<target){","  target+=sdDraw(p);   /* fix_scrim_difficulty */\n  let drawn=0;\n  while(p.hand.length<target){"),
 ('attack damage','  // 1E passive & ability damage\n','  dmg+=sdHit(side,def);   /* fix_scrim_difficulty */\n  // 1E passive & ability damage\n'),
 ('regroup',"t.curHp=Math.max(1,Math.round(t.maxHp*0.4)); });","t.curHp=sdRegroup(t.maxHp); });"),
 ('regroup note',"your scholars regroup at 40% HP.'","your scholars regroup at '+Math.round((SD.on?SD.regroup:.4)*100)+'% HP.'"),
]
TAG='[fix_scrim_difficulty]'; MARK='/* fix_scrim_difficulty */ /* ----'; SRC=os.path.join('src','game.src.html'); AT='function menuScreen(){\n'
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if MARK in s: die('Already applied -- nothing to do.')
for l,a in [('JS insertion point',AT)]+[(e[0],e[1]) for e in EDITS]:
    if s.count(a)!=1: die('ERROR: anchor "%s" found %d times (expected 1). Nothing written.'%(l,s.count(a)))
for fn in ('aiProfile','startTurn','doSwitch','statusKeys','statusHelpModal','doDraw','sideOfChar'):
    if len(re.findall(r'(?<![\w.])function %s\('%fn,s))!=1: die('ERROR: %s() not found exactly once. Nothing written.'%fn)
new=s
for l,a,b in EDITS: new=new.replace(a,b,1)
new=new.replace(AT,JS+'\n'+AT,1)
if new.count(MARK)!=1: die('ERROR: post-check failed. Nothing written.')
bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print(TAG+' Applied.'); print(TAG+' Backup: '+bak); print(TAG+' Next: python3 build.py')
