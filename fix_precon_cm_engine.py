#!/usr/bin/env python3
"""
fix_precon_cm_engine.py — engine support for the new Crucible and Macbeth Act passives,
the coin-flip evolution trigger, and an animated pixel coin for every coin flip.
  New passive flags: vsStatusAdd, vsCharId(+dmgAdd), allyVsChar, takeAdd, pierceLaminate,
  drainTurn, teamHealTurn, topAttachTurn, koTeamHeal, blockCap, blockDraw, noAttackAfterBlock,
  coinSurvive, noBmWhileActive; koDiscardRandom now takes a number; bonusAttachOnCorrect now
  works on Act cards too.
  Coin flips: abcCoinFlip(label) -> heads/tails, logged, with a spinning pixel coin that settles
  on a crown (heads) or a quill (tails) and pops HEADS!/TAILS!. Seeded sims replay the same flips.
  "coin:tails" / "coin:heads" evolution trigger: at the start of your turn, each host of an Act
  card in your hand flips once; on the named face it may evolve that turn.
USAGE (repo root):  python3 fix_precon_cm_engine.py   then   python3 build.py
Writes src/game.src.html.bak.  Refuses to run twice.
"""
import os, shutil, sys
SRC = os.path.join('src', 'game.src.html')
EDITS = [
 [
  "attack bonus: vsStatusAdd / vsCharId",
  "    if(_P.vsKillerOf && def && (def._killedIds||[]).indexOf(_P.vsKillerOf)>=0){",
  "    if(_P.vsStatusAdd && def && def.status && def.status[_P.vsStatusAdd.status]){ dmg+=(_P.vsStatusAdd.dmg||0); pushLog(`${_P.name}: +${_P.vsStatusAdd.dmg||0} against ${def.name}.`); }\n    if(_P.vsCharId && def && cmIsChar(def,_P.vsCharId)){ dmg+=(_P.dmgAdd||0); pushLog(`${_P.name}: +${_P.dmgAdd||0} against ${def.name}.`); }\n    if(_P.vsKillerOf && def && (def._killedIds||[]).indexOf(_P.vsKillerOf)>=0){",
  1
 ],
 [
  "attack bonus: allyVsChar / takeAdd",
  "  if(att.act>1&&att.passive&&att.passive.lowHpAtkAdd&&att.hp>0&&att.hp<att.maxHp/2){",
  "  { const _A=S[sideOfChar(att)]; ((_A&&_A.team)||[]).forEach(function(t){ const _v=t!==att&&t.hp>0&&t.act>1&&t.passive&&t.passive.allyVsChar; if(_v&&def&&cmIsChar(def,_v.id)){ dmg+=(_v.dmg||0); pushLog(`${t.passive.name}: +${_v.dmg||0} against ${def.name}.`); } }); }   /* fix_precon_cm_engine */\n  if(def&&def.act>1&&def.passive&&def.passive.takeAdd){ dmg+=def.passive.takeAdd; pushLog(`${def.passive.name}: ${def.name} takes +${def.passive.takeAdd}.`); }\n  if(att.act>1&&att.passive&&att.passive.lowHpAtkAdd&&att.hp>0&&att.hp<att.maxHp/2){",
  1
 ],
 [
  "KO: discard N / heal team",
  "  if(!c._offstaging&&c.passive&&c.passive.koDiscardRandom&&p.hand.length){ const _lost=p.hand.splice(rnd(p.hand.length),1)[0]; p.discard.push(_lost); pushLog(`${c.passive.name}: ${who(p)} discards a random card.`); }",
  "  if(!c._offstaging&&c.passive&&c.passive.koDiscardRandom&&p.hand.length){ const _n=(typeof c.passive.koDiscardRandom==='number')?c.passive.koDiscardRandom:1; let _k=0; for(;_k<_n&&p.hand.length;_k++) p.discard.push(p.hand.splice(rnd(p.hand.length),1)[0]); pushLog(`${c.passive.name}: ${who(p)} discards ${_k} random card${_k>1?'s':''}.`); }\n  if(!c._offstaging&&c.passive&&c.passive.koTeamHeal){ let _t=0; p.team.forEach(function(t){ if(t!==c&&t.hp>0) _t+=healChar(t,c.passive.koTeamHeal)||0; }); if(_t) pushLog(`${c.passive.name}: the team heals ${_t} HP.`); }",
  1
 ],
 [
  "turn start: passives + coin triggers",
  "  p.team.forEach(c=>{ if(c.hp>0&&c.act>1&&c.passive&&c.passive.healTurn){",
  "  cmTurnPassives(p); cmCoinTriggers(p);\n  p.team.forEach(c=>{ if(c.hp>0&&c.act>1&&c.passive&&c.passive.healTurn){",
  1
 ],
 [
  "evolve: drainTurn is a locked Spill",
  "  if(c.passive){ if(c.passive.spillLock){ c.status.spill=true; c.status._spillLock=true; }",
  "  if(c.passive){ if(c.passive.spillLock||c.passive.drainTurn){ c.status.spill=true; c.status._spillLock=true; }",
  1
 ],
 [
  "bonus attach also on Act cards",
  "const _gb=p.team.find(c=>c.hp>0&&c.fe&&c.passive&&c.passive.bonusAttachOnCorrect);",
  "const _gb=p.team.find(c=>c.hp>0&&(c.fe||c.act>1)&&c.passive&&c.passive.bonusAttachOnCorrect);",
  1
 ],
 [
  "no Bookmarks while Active (Act cards)",
  "  { const _a=active(P); if(_a&&_a.fe&&_a.passive&&_a.passive.bookmarkCapActive!=null) _bmCap=Math.min(_bmCap,_a.passive.bookmarkCapActive); }",
  "  { const _a=active(P); if(_a&&_a.fe&&_a.passive&&_a.passive.bookmarkCapActive!=null) _bmCap=Math.min(_bmCap,_a.passive.bookmarkCapActive); }\n  { const _a2=active(P); if(_a2&&_a2.act>1&&_a2.passive&&_a2.passive.noBmWhileActive) _bmCap=0; }",
  1
 ],
 [
  "block: draw / no attack next turn",
  "  if(S.arena&&S._tel){ try{ arenaTelAtk(att,def,net,blocked,negated); }catch(e){} }",
  "  if(S.arena&&S._tel){ try{ arenaTelAtk(att,def,net,blocked,negated); }catch(e){} }\n  if((blocked>0||negated)&&def.hp>0&&def.act>1&&def.passive){ const _dk=sideOfChar(def);\n    if(def.passive.blockDraw){ drawN(_dk,def.passive.blockDraw); pushLog(`${def.passive.name}: ${def.name}'s side draws ${def.passive.blockDraw}.`); }\n    if(def.passive.noAttackAfterBlock) def._noAtkTurn=(S._turnNo||0)+1; }",
  1
 ],
 [
  "attack: refused after blocking",
  "  if(S&&S.arena){ const _dp=S[arguments[0]==='you'?'opp':'you'];",
  "  { const _me=S[arguments[0]], _am=_me&&_me.team[_me.activeIdx]; if(_am&&_am._noAtkTurn!=null&&_am._noAtkTurn===(S._turnNo||0)){ sideToast(side,_am.name+' blocked last turn and can\\u2019t attack this turn.'); return false; } }\n  if(S&&S.arena){ const _dp=S[arguments[0]==='you'?'opp':'you'];",
  1
 ],
 [
  "coin-flip evolution trigger",
  "  if(a.plot==='climaxQ' && c._gateSpent===actTurnKey()) return {ok:false,why:'The climax attempt is spent for this turn.'};",
  "  if(a.plot==='climaxQ' && c._gateSpent===actTurnKey()) return {ok:false,why:'The climax attempt is spent for this turn.'};\n  if(String(a.plot||'').indexOf('coin:')===0 && c._coinOk!==actTurnKey()) return {ok:false,why:'Plot Point: the coin hasn\\u2019t landed '+String(a.plot).slice(5)+' for '+c.name+' this turn.'};",
  1
 ],
 [
  "coinSurvive",
  "  c.hp=Math.max(0,c.hp-d);\n  if(d>0) c._tookHit=true;\n  return d;\n}",
  "  c.hp=Math.max(0,c.hp-d);\n  if(c.hp<=0 && c.act>1 && c.passive && c.passive.coinSurvive && !c._coinSaved){ c._coinSaved=true;\n    if(abcCoinFlip(`${c.passive.name} \\u2014 ${c.name} would fall`)){ c.hp=10; d=Math.max(0,d-10); pushLog(`${c.name} survives at 10 HP.`); } }\n  if(d>0) c._tookHit=true;\n  return d;\n}",
  1
 ],
 [
  "Laminate pierce (passive) 1/3",
  "inflict(def,_st,ab.pierceLaminate)",
  "inflict(def,_st,ab.pierceLaminate||cmPierceLam(att))",
  1
 ],
 [
  "Laminate pierce (passive) 2/3",
  "inflict(def,atkCtx.condInflict,ab.pierceLaminate)",
  "inflict(def,atkCtx.condInflict,ab.pierceLaminate||cmPierceLam(att))",
  1
 ],
 [
  "Laminate pierce (passive) 3/3",
  "inflict(def,pick,ab.pierceLaminate)",
  "inflict(def,pick,ab.pierceLaminate||cmPierceLam(att))",
  1
 ],
 [
  "pixel coin sprite",
  "PXD.tno={frames:10,fps:14,",
  "/* pixel coin (fix_precon_cm_engine): spins, settles on heads (crown) or tails (quill) */\nfunction pxCoinDraw(heads){ return function(P,f){ const C=PXC, cx=32, cy=32, spin=f<10;\n  const w=spin?Math.max(1,Math.round(Math.abs(Math.cos(f*0.75))*14)):14, lift=spin?Math.round(Math.sin(f/9*Math.PI)*14):0, y=cy-lift;\n  for(let yy=-14;yy<=14;yy++) for(let xx=-w;xx<=w;xx++) if((xx*xx)/(w*w||1)+(yy*yy)/196<=1){ const edge=(xx*xx)/((w-1.5)*(w-1.5)||1)+(yy*yy)/156>1;\n    P.px(cx+xx,y+yy, edge?C.gold:(spin&&f%2?C.gold2:C.yellow)); }\n  if(!spin){ if(heads){ [[-6,-2],[-6,4],[6,-2],[6,4],[-3,1],[0,-3],[3,1]].forEach(function(o){ P.px(cx+o[0],y+o[1],C.dred); });\n        for(let i=-6;i<=6;i++) P.px(cx+i,y+5,C.dred); for(let i=-6;i<=6;i++) P.px(cx+i,y+6,C.dred); }\n      else { for(let i=0;i<12;i++) P.px(cx-5+i,y+6-i,C.dred); for(let i=0;i<4;i++){ P.px(cx+3+i,y-4+i,C.dred); P.px(cx+5+i,y-6+i,C.dred); } }\n      if(f>=11){ const r=pxRng(9); for(let i=0;i<8;i++){ const a=r()*6.28, d=16+(f-10)*3; P.px(cx+Math.cos(a)*d,y+Math.sin(a)*d,r()<.5?C.white:C.gold2,f>=13?1:0); } } }\n  else { P.px(cx-w+2,y-6,C.white); } }; }\nPXD.coinH={frames:15,fps:14,draw:pxCoinDraw(true)};\nPXD.coinT={frames:15,fps:14,draw:pxCoinDraw(false)};\nfunction abcPxCoin(heads){\n  if(!abcPxOn()) return false;\n  const fx=abcPxFx(); if(!fx||!fx.coinH) return false;\n  const W=window.innerWidth, H=window.innerHeight, sc=Math.max(2,Math.min(4,Math.round(Math.min(W,H)*.3/PXN))), size=PXN*sc;\n  const o=abcPxLayer({left:W/2-size/2,top:H*.42-size/2,width:size,height:size},999); o.classList.add('pxstamp');\n  const ms=abcPxSprite(o,heads?'coinH':'coinT',sc,size/2,size/2);\n  setTimeout(function(){ if(o.isConnected) abcPxPop(o,heads?'HEADS!':'TAILS!',heads?PXC.gold2:PXC.teal2,Math.max(2,sc-1),96); },Math.round(ms*0.66));\n  document.body.appendChild(o); setTimeout(function(){ o.remove(); },Math.max(ms,1100)+400);\n  return true;\n}\nif(typeof window!=='undefined' && window.ABC_PXFX){ window.ABC_PXFX.coin=abcPxCoin; }\nPXD.tno={frames:10,fps:14,",
  1
 ],
 [
  "engine module",
  "window.ABC_DEBUG = {",
  "/* ================= Crucible + Macbeth precon support (fix_precon_cm_engine) =================\n   New Act passives (flags come from the catalog's passive_json):\n     vsStatusAdd{status,dmg}  attacks deal +dmg against a target carrying that status\n     vsCharId + dmgAdd        attacks deal +dmgAdd against that character in any form (base, Act, 1E)\n     allyVsChar{id,dmg}       your OTHER characters deal +dmg against that character in any form\n     takeAdd                  this card takes +N from every attack\n     pierceLaminate           this card's attacks ignore Laminate\n     drainTurn                loses N HP at the start of each of your turns (a locked Spill)\n     teamHealTurn             heals every ally N at the start of each of your turns\n     topAttachTurn            start of turn: reveal your top card; an ABC attaches here free\n     koTeamHeal               when it is knocked out, heal the rest of your team N\n     blockCap                 its blocks never stop more than N\n     blockDraw / noAttackAfterBlock   draw N when it blocks / it can't attack on your next turn\n     coinSurvive              the first time it would be knocked out, flip: heads = it survives at 10 HP\n     bonusAttachOnCorrect     (now also on Act cards) one extra attach to it after a correct answer\n     noBmWhileActive          you can't play Bookmarks while it is your Active\n   Coin flips: abcCoinFlip(label) flips (Math.random, so seeded sims replay), logs the\n   result and plays the pixel coin. Used by the \"coin:heads|tails\" evolution trigger and\n   by coinSurvive; any future coin effect should call it too. */\nfunction cmIsChar(t,id){ return !!t && (t.id===id || (t.fe&&t.base&&t.base[1]===id)); }\nfunction cmPierceLam(att){ return !!(att&&att.act>1&&att.passive&&att.passive.pierceLaminate); }\nfunction abcCoinFlip(label){ const heads=Math.random()<0.5;\n  pushLog(`\\uD83E\\uDE99 ${label} \\u2014 the coin lands ${heads?'HEADS':'TAILS'}.`);\n  try{ if(typeof abcPxCoin==='function') abcPxCoin(heads); }catch(e){}\n  return heads; }\n/* start of a player's turn: coin-flip evolution triggers */\nfunction cmCoinTriggers(p){ if(!p||!p.hand) return; const key=actTurnKey();\n  p.hand.forEach(function(card){ if(card.cat!=='act') return; const a=actById(card.actId); if(!a||String(a.plot||'').indexOf('coin:')!==0) return;\n    const want=String(a.plot).slice(5)==='heads';\n    actTargets(p,a).forEach(function(c){ if(c._coinFlipTurn===key||(c.turnsInPlay||0)<1) return; c._coinFlipTurn=key;\n      const h=abcCoinFlip(`${c.name} \\u2014 Plot Point (${want?'heads':'tails'} to evolve)`);\n      if(h===want){ c._coinOk=key; pushLog(`${c.name} may become ${a.name} this turn.`); } }); }); }\n/* start of a player's turn: passives that tick */\nfunction cmTurnPassives(p){ p.team.forEach(function(c){ if(!(c.hp>0&&c.act>1&&c.passive)) return; const P=c.passive;\n    if(P.teamHealTurn){ let tot=0; p.team.forEach(function(t){ if(t.hp>0) tot+=healChar(t,P.teamHealTurn)||0; }); if(tot) pushLog(`${P.name}: your team heals ${tot} HP.`); }\n    if(P.topAttachTurn && p.deck.length){ const top=p.deck[p.deck.length-1];\n      if(top && top.cat==='abc'){ p.deck.pop(); (top.type==='BLOCK'?c.blkCharge:c.atkCharge).push(top); pushLog(`${P.name}: ${c.name} takes the top card \\u2014 a ${top.type==='BLOCK'?'Block':'Attack'} ABC, attached free.`); }\n      else pushLog(`${P.name}: the top card is not an ABC.`); } }); }\n\n(function(){ const _cmCB=calcBlock; calcBlock=function(ch,ab){ const r=_cmCB.apply(this,arguments);\n  if(r&&ch&&ch.act>1&&ch.passive&&ch.passive.blockCap&&typeof r.amt==='number'&&r.amt>ch.passive.blockCap) r.amt=ch.passive.blockCap; return r; }; })();\nwindow.ABC_DEBUG = {",
  1
 ]
]
def main():
    if not os.path.exists(SRC): sys.exit('Run from the repo root: %s not found.' % SRC)
    s = open(SRC, encoding='utf-8').read()
    if 'romeojuliet' not in s: sys.exit('This is not the live src/game.src.html.')
    if 'fix_precon_cm_engine' in s: sys.exit('Already applied. Nothing changed.')
    if 'id:"thepoppetfound"' not in s: sys.exit('Run fix_precon_cm_data.py first. Nothing changed.')
    for label, a, _, n in EDITS:
        if s.count(a) != n: sys.exit('Anchor "%s" found %d times (need %d). Nothing changed.' % (label, s.count(a), n))
    for _, a, b, _ in EDITS: s = s.replace(a, b)
    shutil.copy2(SRC, SRC + '.bak')
    open(SRC, 'w', encoding='utf-8').write(s)
    print('fix_precon_cm_engine: done. Backup: %s.bak' % SRC)
if __name__ == '__main__': main()
