#!/usr/bin/env python3
"""fix_1e_passives.py -- eight First Editions get their printed passives, and the boss popup becomes a curse banner.

Run from the repo root:   python3 fix_1e_passives.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak file this writes.
Needs:                    nothing else. It can go in before or after the ink, boss and Shop patches.

WHAT IT DOES
  * Romeo, Juliet, Mercutio, Tybalt, Odysseus, Athena, Polyphemus, Charybdis and Scylla (1E): the passive now happens.
  * Boss fights in Lit Scrim start without the "Algorithm Core" screen. A banner names the curse that was really rolled.
  * The page before a boss shows the health the boss will really have.

OPTION
  FP_ALL, at the top of the JS block. True holds the other "perpetually Smudged" and "never healed" cards to their text as well.
"""
import os, sys, re, shutil, datetime
JS=r'''/* fix_1e_passives */ /* ---- eight First Editions get the rules printed on them; the boss popup becomes a curse banner ----
   Their passives were text only. Each now carries the engine's own flags where one existed (spillLock, noHeal, soloBonus and so on);
   the four new flags (absentAtkAdd, noGrant, bareHighlight, freeAttachSelf) are read by the small functions below.
   FP_ALL: false keeps two loose caveats as they were on every OTHER card that prints them. True holds those cards to their text too:
   a "perpetually Smudged" card stays Smudged after an ABC attaches, and First Aid Kit and the like cannot heal a "never healed" card. */
const FP_ALL=false;
const FP_RULES={
  romeo_1e:     { absentAtkAdd:{id:'juliet',dmg:20}, immuneSelfBuff:true, noHeal:true },
  juliet_1e:    { bareHighlight:true, smudgeLock:true },
  mercutio_1e:  { costMod:-1, spillLock:true },
  tybalt_1e:    { statusDmgBonus:20, immuneSelfBuff:true, noHeal:true },
  odysseus_1e:  { freeAttachSelf:true, bookmarkCapActive:0 },
  athena_1e:    { benchStatusAura:'laminate', costMod:1 },
  polyphemus_1e:{ soloBonus:20, takeAdd:10, noGrant:'highlight' },
  scylla_1e:    { inflictAtkAdd:10, spillLock:true, noHeal:true } };
(DATA.firsteds||[]).forEach(function(f){ if(f&&FP_RULES[f.id]&&f.passive) Object.assign(f.passive,FP_RULES[f.id]); });
const fpMine=function(c){ return !!(c&&c.fe&&c.passive&&FP_RULES[c.id]); };
function fpNoHeal(c){ return !!(c&&c.passive&&c.passive.noHeal&&(FP_ALL||fpMine(c))); }
function fpStaysSmudged(c){ return !!(c&&c.status&&c.status._smudgeLock&&(FP_ALL||fpMine(c))); }
/* a heal that does not go through healChar() */
function fpMend(c,n){ return fpNoHeal(c)?healChar(c,n):(function(){ const b=c.hp; c.hp=Math.max(c.hp,Math.min(c.maxHp,c.hp+n)); return c.hp-b; })(); }
/* start of a side's turn, before Burn and Spill are counted: permanent statuses come back if something lifted them */
function fpTurn(P){
  P.team.forEach(function(c){ if(!fpMine(c)||c.hp<=0) return; const r=c.passive, s=c.status=c.status||{};
    if(r.spillLock){ s.spill=true; s._spillLock=true; } if(r.smudgeLock){ s.smudge=true; s._smudgeLock=true; }
    if(r.noGrant) delete s[r.noGrant];
    if(r.freeAttachSelf){ P.flags.feFree=(P.flags.feFree||0)+1; P.flags.feFreeTo=c.uid; pushLog(r.name+': one ABC may attach to '+c.name+' this turn, free of trivia.'); } }); }
/* after the turn's own timed statuses (Hardcover, Laminate) have run out */
function fpDawn(P){ P.team.forEach(function(c){ if(!fpMine(c)||c.hp<=0||!c.passive.bareHighlight) return; if(['highlight','laminate','hardcover','marginNotes'].some(function(k){ return c.status[k]; })) return; if(grant(c,'highlight')) pushLog(c.passive.name+': '+c.name+' is Highlighted.'); }); }
/* damage these passives add to one attack */
function fpAtk(A,att,ab,def){ let n=0; const r=att&&att.passive;
  if(fpMine(att)){
    if(r.noGrant) delete att.status[r.noGrant];
    if(r.absentAtkAdd&&!A.team.some(function(t){ return t!==att&&t.hp>0&&(t.id===r.absentAtkAdd.id||(t.base&&t.base[1]===r.absentAtkAdd.id)); })){ n+=r.absentAtkAdd.dmg; pushLog(r.name+': +'+r.absentAtkAdd.dmg+' without Juliet.'); }
    if(r.inflictAtkAdd&&(ab.inflict||ab.inflictChoice||ab.siphon||ab.inflictIfHas)){ n+=r.inflictAtkAdd; pushLog(r.name+': +'+r.inflictAtkAdd+' on an attack that afflicts.'); } }
  if(fpMine(def)&&def.passive.takeAdd){ n+=def.passive.takeAdd; pushLog(def.passive.name+': '+def.name+' takes +'+def.passive.takeAdd+'.'); }
  return n; }
{ const g=grant; grant=function(t,k){ if(fpMine(t)&&t.passive.noGrant===k){ pushLog(t.name+' cannot be Highlighted.'); return false; } return g.apply(this,arguments); }; }

/* ---- the curse banner: which of the boss's two curses was rolled ----
   Sits over the middle of the table while the boss breaks out of its card. A tap or a few seconds sends it away; the turn clock waits for it. */
const FPB={ el:null, tm:0, S:null };
function fpCurseOff(){ clearTimeout(FPB.tm); if(FPB.el) FPB.el.remove(); FPB.el=null; if(FPB.S) FPB.S._curseUp=false; FPB.S=null; }
function fpCurse(){ fpCurseOff(); const s=S&&S.scrim, b=s&&s.node&&SCRIM_BOSSES[s.node.boss]; if(!b||!s.shiftName) return;
  const e=document.createElement('button'), quick=(function(){ try{ return abcSpeed()==='instant'; }catch(x){ return false; } })(); e.type='button'; e.id='abcCurse'; e.setAttribute('aria-live','polite');
  e.innerHTML='<span><small></small><b></b><i></i></span>'; e.querySelector('small').textContent=b.name+'\u2019s curse'; e.querySelector('b').textContent=s.shiftName; e.querySelector('i').textContent=s.shiftText||'';
  e.onclick=function(x){ x.stopPropagation(); fpCurseOff(); }; document.body.appendChild(e); FPB.el=e; FPB.S=S; S._curseUp=true;
  FPB.tm=setTimeout(function(){ if(!FPB.el) return; FPB.el.classList.add('go'); FPB.tm=setTimeout(fpCurseOff,quick?0:320); },3200+Math.min(3600,String(s.shiftText||'').length*32)); }
{ const draw=render; render=function(){ const r=draw.apply(this,arguments); if(FPB.el&&(FPB.S!==S||APP.screen!=='play'||S.over)) fpCurseOff(); return r; }; }
/* the health the boss will really have, for the page before the fight */
function fpBossHp(b){ let h=Math.max(10,Math.round(Math.round(b.hp*scrimActMul()*(SCRIM.doctoral?1.2:1.15))/10)*10); if(scrimHas('honorary')) h+=20; if(scrimHas('corneroffice')) h-=Math.round(h*0.25); return h; }
if(typeof window!=='undefined') window.ABC_FP={ rules:FP_RULES, all:FP_ALL, banner:function(){ return FPB.el?FPB.el.textContent:''; }, bossHp:fpBossHp };'''
CSS=r'''/* fix_1e_passives */
#abcCurse{position:fixed;left:50%;top:50%;z-index:58;transform:translate(-50%,-50%);width:min(560px,calc(100vw - 28px));box-sizing:border-box;margin:0;padding:0;background:none;border:0;cursor:pointer;touch-action:manipulation;animation:fpIn .42s cubic-bezier(.2,.9,.3,1.25)}
#abcCurse span{display:block;padding:11px 20px 14px;text-align:center;color:#f4e2c4;background:#2a1510;border:4px solid #1d130c;border-radius:5px 10px 6px 11px/9px 6px 10px 5px;box-shadow:0 0 0 3px #c79a3c,0 12px 26px #0009;font:400 18px/1.32 'IM Fell English',Georgia,serif}
#abcCurse :is(small,b,i){display:block}#abcCurse small{font:400 16px/1.2 'IM Fell English SC','IM Fell English',Georgia,serif;color:#e0b75c}#abcCurse b{font-weight:400;font-size:clamp(25px,6vw,33px);line-height:1.1;color:#ff9d8c;margin:1px 0 4px}#abcCurse i{font-style:normal}
#abcCurse.go{opacity:0;transition:opacity .3s}#abcCurse:focus-visible{outline:3px solid #fff;outline-offset:4px}
@keyframes fpIn{from{opacity:0;transform:translate(-50%,-50%) scale(.86)}}@media(prefers-reduced-motion:reduce){#abcCurse{animation:none}#abcCurse.go{transition:none}}body.calm-fx #abcCurse{animation:none}
'''
EDITS=[
 ('turn start','  // Burn / Spill tick (lose 10 HP, once per round); expire','  fpTurn(p);   /* fix_1e_passives */\n  // Burn / Spill tick (lose 10 HP, once per round); expire'),
 ('turn passives','  cmTurnPassives(p); cmCoinTriggers(p);','  fpDawn(p); cmTurnPassives(p); cmCoinTriggers(p);'),
 ('attack damage','  // 1E passive & ability damage\n','  dmg+=fpAtk(A,att,ab,def);   /* fix_1e_passives */\n  // 1E passive & ability damage\n'),
 ('Smudge','      delete act.status.smudge; delete act.status._smudgeHalf; pushLog(`${act.name} clears the Smudge \u2014 the card attaches.`);','      const _fpS=fpStaysSmudged(act); if(!_fpS) delete act.status.smudge; delete act.status._smudgeHalf; pushLog(_fpS?`${act.name} answers twice \\u2014 the card attaches, but the Smudge stays.`:`${act.name} clears the Smudge \u2014 the card attaches.`);'),
 ('First Aid Kit','const go=t=>{ if(t&&t.fe&&t.passive&&t.passive.immuneSelfBuff){ sideToast(side,`${t.name} cannot be healed.`); pushLog(`${t.name} refuses aid \u2014 Total Isolation.`);','const go=t=>{ if(t&&((t.fe&&t.passive&&t.passive.immuneSelfBuff)||fpNoHeal(t))){ sideToast(side,`${t.name} cannot be healed.`); pushLog(`${t.name} refuses aid \u2014 ${t.passive.name}.`);'),
 ('team heal','const b0=c.hp; c.hp=Math.min(c.maxHp,c.hp+amt); if(c.hp>b0){ fxHeal(sideOfChar(c),c.hp-b0); any=true; }','const b0=c.hp; fpMend(c,amt); if(c.hp>b0){ fxHeal(sideOfChar(c),c.hp-b0); any=true; }'),
 ('Complete Rewrite','const b0=m.hp; m.hp=Math.min(m.maxHp,m.hp+30); fxHeal(','const b0=m.hp; fpMend(m,30); fxHeal('),
 ('Muck Survival','const b0=t.hp; t.hp=Math.min(t.maxHp,t.hp+30); fxHeal(','const b0=t.hp; fpMend(t,30); fxHeal('),
 ('Queer Theory thesis',"case 'queer': if(act){ const b0=act.hp; act.hp=act.maxHp; fxHeal(sideOfChar(act),act.hp-b0); pushLog(`${act.name} fully healed.`);} break;","case 'queer': if(act){ const b0=act.hp; fpMend(act,act.maxHp-act.hp); fxHeal(sideOfChar(act),act.hp-b0); if(act.hp>b0) pushLog(`${act.name} fully healed.`);} break;"),
 ('Grade Curve',"if(heal>0){ att.hp=Math.min(att.maxHp,att.hp+heal); pushLog('Grade Curve","if(heal>0&&fpMend(att,heal)>0){ pushLog('Grade Curve"),
 ('question heal','      act.hp=Math.min(act.maxHp, act.hp+20);\n','      fpMend(act,20);\n'),
 ('Bookmark refusal',"toast('No Bookmarks while she holds the circle.');","toast('No Bookmarks while '+((active(P)||{}).name||'this character')+' is your Active.');"),
 ('free attach note',"pushLog('The Colossal Illusion \\u2014 free attach.');","pushLog(((tgt.passive&&tgt.passive.name)||'First Edition')+' \\u2014 free attach.');"),
 ('boss start','  if(node.boss){ S._bossReveal=node.boss; if((META.bossSeen','  if(node.boss){ S._curseNew=true; if((META.bossSeen'),
 ('battle launch','  render(); dealOpening();\n}\n\n/* ---- battle resolution back into the run ---- */','  render(); if(S._curseNew){ S._curseNew=false; try{ fpCurse(); }catch(e){} } dealOpening();\n}\n\n/* ---- battle resolution back into the run ---- */'),
 ('turn clock','S.viewPile || S._bossReveal)){ paintTimer(); return; }','S.viewPile || S._bossReveal || S._curseUp)){ paintTimer(); return; }'),
 ('boss page health','let hp=B.hp; try{ hp=Math.round(B.hp*scrimActMul()); }catch(e){}','let hp=B.hp; try{ hp=fpBossHp(B); }catch(e){}'),
]
TAG='[fix_1e_passives]'; MARK='/* fix_1e_passives */ /* ----'; SRC=os.path.join('src','game.src.html'); HEAD='</style>\n</head>'; AT='function menuScreen(){\n'
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if MARK in s: die('Already applied -- nothing to do.')
for l,a in [('end of <head> styles',HEAD),('JS insertion point',AT)]+[(e[0],e[1]) for e in EDITS]:
    if s.count(a)!=1: die('ERROR: anchor "%s" found %d times (expected 1). Nothing written.'%(l,s.count(a)))
for i in ('romeo_1e','juliet_1e','mercutio_1e','tybalt_1e','odysseus_1e','athena_1e','polyphemus_1e','scylla_1e'):
    if s.count('{ id:"%s"'%i)!=1: die('ERROR: card %s not found exactly once. Nothing written.'%i)
new=s
for l,a,b in EDITS: new=new.replace(a,b,1)
new=new.replace(HEAD,CSS+HEAD,1).replace(AT,JS+'\n'+AT,1)
if new.count(MARK)!=1: die('ERROR: post-check failed. Nothing written.')
bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print(TAG+' Applied.'); print(TAG+' Backup: '+bak); print(TAG+' Next: python3 build.py')
