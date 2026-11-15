#!/usr/bin/env python3
"""
fix_court_gallows.py (v2) — The Court Gallows, a Legendary Crucible Saga Bookmark (precon-only).

  Chapter I   Sacrifice a Backstage character or a character in your hand (never a
              commander). A Backstage sacrifice counts as a knockout for your opponent
              (that can end the game); a sacrifice from your hand is only a fallen ally.
              If no one can be sacrificed, the Gallows close and the Saga ends.
  Chapter II  Search your deck for a Bookmark or an Act card; shuffle.
  Chapter III Fully charge the attack and block of your Active and one Backstage
              character (bonus charges, used up when spent).
  Chapters run at the start of your next three turns, like every Saga. It can't be
  opened without someone to sacrifice. AI: always prefers a sacrifice from hand; opens
  it with only Backstage choices when the opponent is two or more knockouts from
  winning. Arena games CSV: gallows_chapters_a / _b.

  Already ran the first version? Run this one too: it detects v1 and upgrades it.

USAGE (repo root, after fix_crucible_buffs.py):
  python3 fix_court_gallows.py
  (Bookmarks row + Precons swap from catalog_edits_court_gallows.tsv, export)
  python3 tools/sync_catalog.py --catalog catalog.xlsx --decks crucible,macbeth --apply
  python3 build.py
Writes src/game.src.html.bak.  Refuses to run twice.
"""
import os, shutil, sys
SRC = os.path.join('src', 'game.src.html')
FRESH = [
 [
  "Bookmark data: The Court Gallows",
  "\n  ],\n  // -------- 1ST EDITION (Commander) CARDS --------",
  "\n    { id:\"courtgallows\", name:\"The Court Gallows\", kind:\"UTILITY\", rarity:\"L\", saga:true, pool:false, stages:[\"gallows1\",\"gallows2\",\"gallows3\"], text:\"Saga. Chapter I: sacrifice a Backstage character or a character in your hand (not a commander); a Backstage sacrifice counts as a knockout for your opponent, one from your hand is only a fallen ally. If you can't, the Gallows close. Chapter II: search your deck for a Bookmark or an Act card. Chapter III: fully charge the attack and block of your Active and one Backstage character.\", effect:\"saga\" },\n  ],\n  // -------- 1ST EDITION (Commander) CARDS --------",
  1
 ],
 [
  "Saga chapters",
  "    default: break;\n  }\n}\nfunction adaptInherit(",
  "    case 'gallows1': case 'gallows2': case 'gallows3': gallowsChapter(p,card,key); break;   /* fix_court_gallows */\n    default: break;\n  }\n}\nfunction adaptInherit(",
  1
 ],
 [
  "AI/playable gate",
  "    case 'saga':        return !(p.activeBm||[]).some(x=>x._tag==='saga') && !!(c.stages&&c.stages.length);",
  "    case 'saga':        return !(p.activeBm||[]).some(x=>x._tag==='saga') && !!(c.stages&&c.stages.length) && (c.id!=='courtgallows' || gallowsCands(p).length>0);",
  1
 ],
 [
  "refuse with no one to sacrifice",
  "      if(!card.stages||!card.stages.length){ if(isYou) toast('This Saga has no acts.'); return; }",
  "      if(!card.stages||!card.stages.length){ if(isYou) toast('This Saga has no acts.'); return; }\n      if(card.id==='courtgallows' && !gallowsCands(P).length){ if(isYou) toast('The Court Gallows need someone to condemn \\u2014 a Backstage character or a character in your hand (not a commander).'); return; }",
  1
 ],
 [
  "Arena CSV: gallows chapters",
  "offstage_a:(T.offstage||{}).A||0, offstage_b:(T.offstage||{}).B||0,",
  "offstage_a:(T.offstage||{}).A||0, offstage_b:(T.offstage||{}).B||0, gallows_chapters_a:(T.gallows||{}).A||0, gallows_chapters_b:(T.gallows||{}).B||0,",
  1
 ],
 [
  "Gallows module",
  "window.ABC_DEBUG = {",
  "/* ---- The Court Gallows (fix_court_gallows): a Crucible Saga ----\n   Chapter I   Sacrifice a Backstage character or a character in your hand (never a\n               commander). A Backstage sacrifice counts as a knockout for your opponent;\n               a sacrifice from your hand is only a fallen ally (gallows_v2). If there is\n               no one to sacrifice, the Gallows close and the Saga ends.\n   Chapter II  Search your deck for a Bookmark or an Act card; shuffle.\n   Chapter III Fully charge the attack and block of your Active and one Backstage\n               character (bonus charges, spent like Mise en Scene's).\n   The AI opens it whenever it has a character in hand to sacrifice, or a Backstage one\n   when the opponent is two or more knockouts from winning; it always prefers the hand. */\nconst GALLOWS_ID='courtgallows';\nfunction gallowsHuman(side){ return side==='you' && !(S&&S._sim); }\nfunction gallowsCands(p){ const out=[];\n  p.team.forEach(function(c,i){ if(c.hp>0 && i!==p.activeIdx && !c.fe && !c._pmCmd) out.push({kind:'bench',c:c}); });\n  p.hand.forEach(function(c){ if(c.cat==='char' && !c.fe && !c._pmCmd) out.push({kind:'hand',c:c}); });\n  return out; }\nfunction gallowsAiPick(p,cands){\n  const unfield=cands.filter(function(o){ return o.kind==='hand' && (typeof arenaCanField!=='function' || !arenaCanField(p,o.c) || (p._hasActive && drawnBench(p)>=DRAWN_BENCH_MAX)); });\n  const pool=unfield.length?unfield:(cands.some(function(o){ return o.kind==='hand'; })?cands.filter(function(o){ return o.kind==='hand'; }):cands);\n  return pool.slice().sort(function(a,b){ return (a.c.hp||0)-(b.c.hp||0); })[0]; }\nfunction gallowsAiWants(p){ const foe=(p===S.you)?S.opp:S.you, c=gallowsCands(p);\n  return c.some(function(o){ return o.kind==='hand'; }) || (c.length>0 && foe.kos < S.settings.koTarget-1); }\nfunction gallowsTel(p){ if(S&&S._tel&&p._arenaSide){ S._tel.gallows=S._tel.gallows||{A:0,B:0}; S._tel.gallows[p._arenaSide]=(S._tel.gallows[p._arenaSide]||0)+1; } }\nfunction gallowsHang(p,side,card,o){\n  const foe=foeOf(side), c=o.c;\n  if(o.kind==='bench'){ if(c._actBase){ try{ actOnKO(p,c); }catch(e){} }\n    const i=p.team.indexOf(c); p.team.splice(i,1); if(i<p.activeIdx) p.activeIdx--; c.hp=0; if(!p.grave.includes(c)) p.grave.push(c); }\n  else { const i=p.hand.indexOf(c); p.hand.splice(i,1); const ch=makeChar(c._cdef,p._hpScale||1.0); ch.hp=0; p.grave.push(ch); }\n  const ko=(o.kind==='bench'); if(ko) foe.kos++; gallowsTel(p);\n  pushLog(ko?`⚖ ${card.name} — ${c.name} is condemned from the Backstage and hanged. It counts as a knockout for ${who(foe)} (${foe.kos}/${S.settings.koTarget}).`\n            :`⚖ ${card.name} — ${c.name} is condemned from the hand and hanged — a fallen ally, no knockout for ${who(foe)}.`);\n  try{ fxKO(side,c.name); }catch(e){}\n  if(ko && foe.kos>=S.settings.koTarget){ S.over=true; S.winner=(foe===S.you)?'you':'opp'; pushLog(`${who(foe)} reached ${S.settings.koTarget} knockouts — match over!`); }\n  render&&render(); }\nfunction gallowsCharge(side,c,isActive){\n  if(!c||c.hp<=0) return 0; c.atkCharge=c.atkCharge||[]; c.blkCharge=c.blkCharge||[];\n  let na=0, n=0;\n  if(c.atk&&c.atk.cost!=null) na=isActive?attackCostFor(side,c.atk):Math.max(1,escCost(c,c.atk,'Atk')+(((c.fe||c.act>1)&&c.passive&&c.passive.costMod)||0));\n  const nb=(c.blk&&c.blk.cost!=null)?blockCostFor(c,c.blk):0;\n  while(c.atkCharge.length<na){ c.atkCharge.push({cat:'abc',type:'ATTACK',power:0,_wild:true,_gallows:true}); n++; }\n  while(c.blkCharge.length<nb){ c.blkCharge.push({cat:'abc',type:'BLOCK',power:0,_wild:true,_gallows:true}); n++; }\n  return n; }\nfunction gallowsChapter(p,card,key){\n  const side=(p===S.you)?'you':'opp', human=gallowsHuman(side);\n  if(key==='gallows1'){ const cands=gallowsCands(p);\n    if(!cands.length){ card._stage=card.stages.length; pushLog(`⚖ ${card.name} — there is no one to hang. The Gallows close.`); return; }\n    if(human && cands.length>1) askPick(`${card.name} — Chapter I: who is condemned?`,\n      cands.map(function(o,i){ return {label:`${o.c.name} — ${o.kind==='hand'?'from your hand (fallen ally only)':'on your Backstage, '+o.c.hp+'/'+o.c.maxHp+' HP (counts as a knockout for your opponent)'}`, val:i}; }),\n      function(i){ const o=cands[+i]; if(o) gallowsHang(p,side,card,o); });\n    else gallowsHang(p,side,card,human?cands[0]:gallowsAiPick(p,cands));\n    return; }\n  if(key==='gallows2'){ gallowsTel(p);\n    const hits=p.deck.map(function(c,i){ return {c:c,i:i}; }).filter(function(o){ return o.c.cat==='bookmark'||o.c.cat==='act'; });\n    const take=function(i){ const c=(i!=null&&i>=0)?p.deck.splice(i,1)[0]:null;\n      if(c){ c._new=true; p.hand.push(c); pushLog(`⚖ ${card.name} — Chapter II: ${who(p)} searches the deck${human?' — '+c.name:''} to hand.`); }\n      else pushLog(`⚖ ${card.name} — Chapter II: no Bookmark or Act card left in the deck.`);\n      p.deck=shuffle(p.deck); render&&render(); };\n    if(!hits.length){ take(-1); return; }\n    if(human && hits.length>1){ askPick(`${card.name} — Chapter II: take a Bookmark or an Act card`,\n      hits.map(function(o){ return {label:o.c.cat==='act'?`${o.c.name} (Act ${roman(o.c.act)})`:`${o.c.name} (Bookmark)`, val:o.i}; }), function(i){ take(+i); }); return; }\n    if(human){ take(hits[0].i); return; }\n    const host=hits.find(function(o){ if(o.c.cat!=='act') return false; const a=actById(o.c.actId); return a && (p.team.some(function(t){ return t.hp>0&&actStageId(t)===a.from; }) || p.hand.some(function(h){ return h.cat==='char'&&h.charId===a.from; })); });\n    const bm=hits.find(function(o){ return o.c.cat==='bookmark' && o.c.id!==GALLOWS_ID; });\n    take((host||bm||hits[0]).i); return; }\n  if(key==='gallows3'){ gallowsTel(p); const a=active(p);\n    const bench=p.team.filter(function(c,i){ return c.hp>0 && i!==p.activeIdx; });\n    const finish=function(b){ const n=gallowsCharge(side,a,true)+(b?gallowsCharge(side,b,false):0);\n      pushLog(`⚖ ${card.name} — Chapter III: ${a?a.name:'no Active'}${b?' and '+b.name:''} are fully charged (${n} bonus charge${n===1?'':'s'}).`); render&&render(); };\n    if(human && bench.length>1){ askPick(`${card.name} — Chapter III: fully charge which Backstage character?`,\n      bench.map(function(c){ return {label:`${c.name} (${c.atk?c.atk.label:''} / ${c.blk?c.blk.label:''})`, val:c.uid}; }),\n      function(uid){ finish(bench.find(function(c){ return c.uid===uid; })); }); return; }\n    finish(human?bench[0]:bench.slice().sort(function(x,y){ return ((y.atk&&y.atk.dmg)||0)-((x.atk&&x.atk.dmg)||0); })[0]); return; }\n}\n(function(){ if(typeof arenaAiField!=='function') return; const _af=arenaAiField; arenaAiField=function(p){\n  /* AI plays the middle-ground rule well: while it holds The Court Gallows, or Chapter I is still to come,\n     it keeps its lowest-HP non-commander character in hand so the sacrifice costs no knockout. */\n  const want=p.hand.some(function(c){ return c.cat==='bookmark'&&c.id===GALLOWS_ID; }) ||\n    (p.activeBm||[]).some(function(c){ return c.id===GALLOWS_ID && (c._stage||0)===0; });\n  const pool=want?p.hand.filter(function(c){ return c.cat==='char'&&!c.fe&&!c._pmCmd; }):[];\n  if(!pool.length || (!drawnHasActive(p) && pool.length===p.hand.filter(function(c){ return c.cat==='char'; }).length)) return _af.apply(this,arguments);\n  const keep=pool.slice().sort(function(a,b){ return (a.hp||0)-(b.hp||0); })[0], i=p.hand.indexOf(keep);\n  p.hand.splice(i,1); try{ return _af.apply(this,arguments); } finally { p.hand.push(keep); } }; })();\n(function(){ const _ap=aiPickBookmark; aiPickBookmark=function(p,prof){\n  const gi=p.hand.findIndex(function(c){ return c.cat==='bookmark' && c.id===GALLOWS_ID; });\n  if(gi>=0 && bmPlayable(p,p.hand[gi]) && gallowsAiWants(p)) return gi;\n  return _ap.apply(this,arguments); }; })();\n\nwindow.ABC_DEBUG = {",
  1
 ]
]
UPGRADE = [
 [
  "v1->v2 module 0",
  "   Chapter I   Sacrifice a Backstage character or a character in your hand (never a\n               commander). It counts as a knockout for your opponent. If there is no\n               one to sacrifice, the Gallows close and the Saga ends.",
  "   Chapter I   Sacrifice a Backstage character or a character in your hand (never a\n               commander). A Backstage sacrifice counts as a knockout for your opponent;\n               a sacrifice from your hand is only a fallen ally (gallows_v2). If there is\n               no one to sacrifice, the Gallows close and the Saga ends.",
  1
 ],
 [
  "v1->v2 module 1",
  "   The AI opens it whenever it can, unless the sacrifice could hand the opponent the\n   game; it sacrifices a character it can't field first, then its weakest Backstage. */",
  "   The AI opens it whenever it has a character in hand to sacrifice, or a Backstage one\n   when the opponent is two or more knockouts from winning; it always prefers the hand. */",
  1
 ],
 [
  "v1->v2 module 2",
  "function gallowsAiWants(p){ const foe=(p===S.you)?S.opp:S.you;\n  return foe.kos < S.settings.koTarget-1 && gallowsCands(p).length>0; }",
  "function gallowsAiWants(p){ const foe=(p===S.you)?S.opp:S.you, c=gallowsCands(p);\n  return c.some(function(o){ return o.kind==='hand'; }) || (c.length>0 && foe.kos < S.settings.koTarget-1); }",
  1
 ],
 [
  "v1->v2 module 3",
  "  foe.kos++; gallowsTel(p);\n  pushLog(`⚖ ${card.name} — ${c.name} is condemned and hanged. It counts as a knockout for ${who(foe)} (${foe.kos}/${S.settings.koTarget}).`);",
  "  const ko=(o.kind==='bench'); if(ko) foe.kos++; gallowsTel(p);\n  pushLog(ko?`⚖ ${card.name} — ${c.name} is condemned from the Backstage and hanged. It counts as a knockout for ${who(foe)} (${foe.kos}/${S.settings.koTarget}).`\n            :`⚖ ${card.name} — ${c.name} is condemned from the hand and hanged — a fallen ally, no knockout for ${who(foe)}.`);",
  1
 ],
 [
  "v1->v2 module 4",
  "  if(foe.kos>=S.settings.koTarget){",
  "  if(ko && foe.kos>=S.settings.koTarget){",
  1
 ],
 [
  "v1->v2 module 5",
  "    if(human && cands.length>1) askPick(`${card.name} — Chapter I: who is condemned? (counts as a knockout for your opponent)`,\n      cands.map(function(o,i){ return {label:`${o.c.name} — ${o.kind==='hand'?'from your hand':'on your Backstage ('+o.c.hp+'/'+o.c.maxHp+' HP)'}`, val:i}; }),",
  "    if(human && cands.length>1) askPick(`${card.name} — Chapter I: who is condemned?`,\n      cands.map(function(o,i){ return {label:`${o.c.name} — ${o.kind==='hand'?'from your hand (fallen ally only)':'on your Backstage, '+o.c.hp+'/'+o.c.maxHp+' HP (counts as a knockout for your opponent)'}`, val:i}; }),",
  1
 ],
 [
  "v1->v2 card text",
  "it counts as a knockout for your opponent. If you can't, the Gallows close.",
  "a Backstage sacrifice counts as a knockout for your opponent, one from your hand is only a fallen ally. If you can't, the Gallows close.",
  1
 ],
 [
  "v1->v2 AI hold-back",
  "(function(){ const _ap=aiPickBookmark; aiPickBookmark=function(p,prof){",
  "(function(){ if(typeof arenaAiField!=='function') return; const _af=arenaAiField; arenaAiField=function(p){\n  /* AI plays the middle-ground rule well: while it holds The Court Gallows, or Chapter I is still to come,\n     it keeps its lowest-HP non-commander character in hand so the sacrifice costs no knockout. */\n  const want=p.hand.some(function(c){ return c.cat==='bookmark'&&c.id===GALLOWS_ID; }) ||\n    (p.activeBm||[]).some(function(c){ return c.id===GALLOWS_ID && (c._stage||0)===0; });\n  const pool=want?p.hand.filter(function(c){ return c.cat==='char'&&!c.fe&&!c._pmCmd; }):[];\n  if(!pool.length || (!drawnHasActive(p) && pool.length===p.hand.filter(function(c){ return c.cat==='char'; }).length)) return _af.apply(this,arguments);\n  const keep=pool.slice().sort(function(a,b){ return (a.hp||0)-(b.hp||0); })[0], i=p.hand.indexOf(keep);\n  p.hand.splice(i,1); try{ return _af.apply(this,arguments); } finally { p.hand.push(keep); } }; })();\n(function(){ const _ap=aiPickBookmark; aiPickBookmark=function(p,prof){",
  1
 ]
]
def main():
    if not os.path.exists(SRC): sys.exit('Run from the repo root: %s not found.' % SRC)
    s = open(SRC, encoding='utf-8').read()
    if 'romeojuliet' not in s: sys.exit('This is not the live src/game.src.html.')
    if 'gallows_v2' in s: sys.exit('Already applied (v2). Nothing changed.')
    if 'fix_court_gallows' in s: edits, what = UPGRADE, 'upgraded from v1 to v2'
    else:
        if 'fix_crucible_buffs' not in s: sys.exit('Run fix_crucible_buffs.py first. Nothing changed.')
        edits, what = FRESH, 'installed (v2)'
    for label, a, _, n in edits:
        if s.count(a) != n: sys.exit('Anchor "%s" found %d times (need %d). Nothing changed.' % (label, s.count(a), n))
    for _, a, b, _ in edits: s = s.replace(a, b)
    shutil.copy2(SRC, SRC + '.bak')
    open(SRC, 'w', encoding='utf-8').write(s)
    print('fix_court_gallows: The Court Gallows %s. Backup: %s.bak' % (what, SRC))
if __name__ == '__main__': main()
