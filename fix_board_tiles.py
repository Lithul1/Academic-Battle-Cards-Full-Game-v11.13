#!/usr/bin/env python3
"""fix_board_tiles.py -- one patch: achievements with the one-screen Shop, and the new board tiles.

Run from the repo root:   python3 fix_board_tiles.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak_tiles file this writes.
Needs fix_ultra_booster.py first. Works before or after fix_quickstart.py.
If fix_achievements.py is already in, only the board tiles are added.

ACHIEVEMENTS AND SHOP
  * 12 achievements at a time, 24 in all. Steps pay 15 IP, 40 IP and 1 Wax Seal. A finished one is replaced.
  * The Shop fits one screen. Challenges has four tabs. "Refill low hands to 4" is a switch in Custom Play.
BOARD TILES
  * Every character on the board, Active and Backstage, uses the same tile: name, Act or 1E corner, art,
    a health bar in blocks of 10 HP, then Attack, HP and Block. Boss puppets keep their own card.
  * Evolved characters keep their own name on the tile. Long names have a short form.
  * On phones the deck and discard sit beside the Active.
  * No pictures are added and no existing line is edited.
"""
import os, sys, re, shutil, datetime
A_JS=r'''/* fix_achievements */ /* ---- achievements, a Shop that fits one screen, a shorter Challenges page, and the low-hand switch ----
   AC_LIST is the whole list: four groups of three places. Each place holds a queue, and a finished achievement makes room for the next one.
   To add one, put a line at the end of a queue: [id, name, icon, [three goals], text, counter]. A counter is a name AC adds to in play, or a function.
   Saved in META.lib.ach (c: counters, s: lists, d: steps claimed), so Transcript Codes carry it. Everything counts from the first match on,
   even for achievements that have not come up yet. Same matches as Challenges: Quickplay, Scrimmage and PreCon Arena on standard rules. */
const AC_PAY=[15,40,1];   /* Intellect Points, Intellect Points, Wax Seal */
const acP=function(n,a,b){ return n>1?b.replace('#',n.toLocaleString('en-US')):a; };
const AC_LIST=[
 ['Reading',[
  [['honor','Honor Student','brain',[50,250,1000],function(n){ return acP(n,'','Answer # questions correctly'); },'ans'],
   ['wordsmith','Wordsmith','quill',[25,75,150],function(n){ return acP(n,'','Answer # expansion vocab cards correctly'); },'voc']],
  [['memory','Photographic Memory','flame',[5,10,20],function(n){ return acP(n,'','Answer # in a row correctly'); },'run'],
   ['straight','Straight A\u2019s','honorroll',[1,5,15],function(n){ return acP(n,'Win a match with every answer right (at least 3)','Win # matches with every answer right (at least 3)'); },'perf']],
  [['critic','Critical Thinker','look',[1,10,30],function(n){ return acP(n,'Fulfill a Lens thesis','Fulfill # Lens theses'); },'the'],
   ['second','Second Opinion','compass',[3,6,10],function(n){ return acP(n,'','Fulfill theses with # different Lenses'); },function(a){ return a.s.lens.length; }]] ]],
 ['Battles',[
  [['page','Page Turner','dagger',[25,100,300],function(n){ return acP(n,'','Knock out # characters'); },'ko'],
   ['redpen','Red Pen','redpen',[25,100,250],function(n){ return acP(n,'','Give enemies # bad statuses'); },'sta']],
  [['final','Final Draft','bolt',[1,5,15],function(n){ return acP(n,'Knock out a character from full HP in one turn','Knock out # characters from full HP in one turn'); },'full'],
   ['short','Short Story','clock',[1,5,15],function(n){ return acP(n,'Win a match in 8 turns or fewer','Win # matches in 8 turns or fewer'); },'fast']],
  [['spotless','Spotless Record','shield',[1,5,15],function(n){ return acP(n,'Win a match without losing a character','Win # matches without losing a character'); },'clean'],
   ['comeback','Comeback Story','swap',[1,5,15],function(n){ return acP(n,'Win a match after losing 2 characters','Win # matches after losing 2 characters'); },'back']] ]],
 ['Cards',[
  [['versed','Well Versed','books',[3,6,10],function(n){ return acP(n,'','Win with # different decks outside Scrimmage'); },function(){ return abcEp().decks.length; }],
   ['rare','Rare Book Room','case',[3,8,15],function(n){ return acP(n,'','Win with # different First Editions or Ultras on your team'); },function(a){ return a.s.fe.length; }]],
  [['arc','Character Arc','masks',[1,5,15],function(n){ return acP(n,'Evolve a character to Act III','Evolve characters to Act III # times'); },'arc'],
   ['place','Save My Place','mark',[50,150,400],function(n){ return acP(n,'','Play # Bookmarks'); },'bm']],
  [['catalog','Card Catalog','cards',[25,50,75],function(n){ return 'Find '+n+'% of the cards in Bronze, Silver and Gold packs'; },function(){ return acLibrary(); }],
   ['cover','Cover Art','spark',[15,50,120],function(n){ return acP(n,'','Find # alternate looks'); },function(){ const s=abcLib().sty; return Object.keys(s).reduce(function(n,k){ return n+((s[k]&&s[k].own)||[]).length; },0); }]] ]],
 ['Scrimmage',[
  [['logoff','Logged Off','boss',[1,4,7],function(n){ return acP(n,'Beat an Algorithm Boss','Beat # different Algorithm Bosses'); },function(){ return UL_BOSS.filter(function(b){ return (META.bossKilled||[]).indexOf(b)>=0; }).length; }],
   ['field','Field Notes','scrim',[10,40,100],function(n){ return acP(n,'','Win # Scrimmage battles'); },'field']],
  [['commence','Commencement','trophy',[1,2,3],function(n){ return ['Finish a run','Finish an Honors I run','Finish an Honors III run'][n-1]; },function(){ const h=META.honorsCleared||0; return h>=3?3:h>=1?2:((META.stats||{}).wins||0)>0||META.overlordKilled?1:0; }],
   ['grad','Graduate School','honorary',[1,3,5],function(n){ return 'Reach semester '+n+' of the Doctoral Program'; },function(){ return (META.stats||{}).doctoralBest||0; }]],
  [['restored','Restored Edition','corrupted',[1,3,6],function(n){ return acP(n,'Beat a Corrupted Adaptation. This also breaks the Ultra chain','Beat # Corrupted Adaptations'); },'cor'],
   ['defense','Thesis Committee','elite',[3,10,25],function(n){ return acP(n,'','Win # Thesis Defenses'); },'elite']] ]] ];
const AC_ALL=[]; AC_LIST.forEach(function(g,i){ g[1].forEach(function(q,j){ q.forEach(function(a){ AC_ALL.push({id:a[0],nm:a[1],ic:a[2],n:a[3],tx:a[4],by:a[5],g:i,p:j}); }); }); });
const acBy=function(id){ return AC_ALL.find(function(a){ return a.id===id; }); };
const AC={ open:false, grp:0, tab:0, bay:0, hold:null, neu:null, m:null, lost:0, lib:[0,0], words:null };
function acS(){ const l=abcLib(); let s=l.ach; if(!s||typeof s!=='object'||Array.isArray(s)) s=l.ach={}; ['c','s','d'].forEach(function(k){ if(!s[k]||typeof s[k]!=='object'||Array.isArray(s[k])) s[k]={}; }); ['lens','fe'].forEach(function(k){ if(!Array.isArray(s.s[k])) s.s[k]=[]; });
  /* an Ultra chain that is already off means one Corrupted Adaptation has been beaten */
  if(!s.v){ s.v=1; if(ulS().on) s.c.cor=Math.max(1,s.c.cor||0); } return s; }
/* how much of the standard packs is owned, in percent. Looked up at most every few seconds */
function acLibrary(){ if(Date.now()-AC.lib[0]<4000) return AC.lib[1]; let g=0, t=0; try{ abcEpReal(function(){ collInit(); jbBooks().forEach(function(s){ const p=setProgress(s.id); g+=p.got; t+=p.total; }); }); }catch(e){} AC.lib=[Date.now(),t?Math.floor(g/t*100):0]; return AC.lib[1]; }
const acVal=function(a){ const s=acS(); return typeof a.by==='function'?a.by(s)||0:s.c[a.by]||0; };
const acGot=function(a){ return Math.max(0,Math.min(3,acS().d[a.id]|0)); };
const acCan=function(a){ const k=acGot(a); return k<3&&acVal(a)>=a.n[k]; };
/* the achievement showing in a place: the first unfinished one, or the last of the queue */
function acNow(g,p){ const q=AC_ALL.filter(function(a){ return a.g===g&&a.p===p; }); if(AC.hold&&AC.hold.g===g&&AC.hold.p===p) return AC.hold; return q.find(function(a){ return acGot(a)<3; })||q[q.length-1]; }
const acShown=function(){ const o=[]; AC_LIST.forEach(function(g,i){ g[1].forEach(function(q,j){ o.push(acNow(i,j)); }); }); return o; };
function acReady(g){ try{ return acShown().filter(function(a){ return (g==null||a.g===g)&&acCan(a); }).length; }catch(e){ return 0; } }
const acDone=function(){ return AC_ALL.filter(function(a){ return acGot(a)>2; }); };
const acDot=function(n){ return n?'<span class="ac-n">'+n+'</span>':''; };
function acRow(a){ const k=acGot(a), all=k>2, i=Math.min(k,2), v=Math.min(acVal(a),a.n[i]), can=acCan(a);
  return '<div class="ac-a">'+inkIcon(a.ic)+'<div class="ac-x"><b>'+a.nm+(AC.neu===a.id?' <em>New</em>':'')+'</b><small>'+(all?'Finished':a.tx(a.n[i])+' <i>('+v.toLocaleString('en-US')+' of '+a.n[i].toLocaleString('en-US')+')</i>')+'</small><span class="ac-b"><i style="transform:scaleX('+(all?1:v/a.n[i]).toFixed(3)+')"></i></span></div><div class="ac-s">'
    +[0,1,2].map(function(s){ const d=s<k, c=s===k&&can, lab=s===2?'1 Wax Seal':AC_PAY[s]+' Intellect Points', f=s===2?UL_SEAL:'<i>'+(d?'\u2713':'+'+AC_PAY[s])+'</i>', hit=AC.hit===a.id+s?' hit':'';
      return c?'<button type="button" class="ac-m c" data-ac="claim:'+a.id+'" aria-label="Claim '+lab+' for '+a.nm+'">'+f+'</button>':'<span class="ac-m '+(d?'d':'t')+hit+'" role="img" aria-label="Step '+(s+1)+', '+lab+(d?', claimed':'')+'">'+f+'</span>'; }).join('')+'</div></div>'; }
function acBoard(){ const n=acReady(), dn=acDone().length;
  return '<div class="ac-bd"><p class="ac-ld">Each one has three steps. The third pays a Wax Seal, and a new achievement takes its place. '+(n?'<b>'+n+' ready to claim.</b>':'')+'</p>'
    +'<div class="ac-gt" role="tablist" aria-label="Kind">'+AC_LIST.map(function(g,i){ return '<button type="button" role="tab" aria-selected="'+(i===AC.grp)+'" data-ac="grp:'+i+'">'+g[0]+acDot(acReady(i))+'</button>'; }).join('')+'</div>'
    +'<div class="ac-gs">'+AC_LIST.map(function(g,i){ return '<section class="ac-g'+(i===AC.grp?' on':'')+'"><h3>'+g[0]+'</h3>'+g[1].map(function(q,j){ return acRow(acNow(i,j)); }).join('')+'</section>'; }).join('')+'</div>'
    +'<p class="ac-ft">'+dn+' of '+AC_ALL.length+' finished. Counts in Quickplay, Scrimmage and PreCon Arena.</p></div>'; }
/* the board is drawn in two places: a window over the Shop, and a tab in Challenges */
function acPaint(){ const w=document.getElementById('acWin'); if(!AC.open){ if(w) w.remove(); } else { let e=w; if(!e){ e=document.createElement('div'); e.id='acWin'; e.innerHTML='<div role="dialog" aria-modal="true" aria-label="Achievements" tabindex="-1"></div>'; document.body.appendChild(e); }
    const d=e.firstChild, y=d.scrollTop; d.innerHTML='<div class="ac-hd"><h2>Achievements</h2><span class="cur-chip">'+inkIcon('brain')+' <b>'+(META.ip||0)+'</b></span><span class="cur-chip ul-c">'+UL_SEAL+' <b>'+ulS().seals+'</b></span><button type="button" class="jb-b" data-ac="shut">Close</button></div>'+acBoard(); d.scrollTop=y; if(!w) d.focus({preventScroll:true}); }
  const t=document.querySelector('.ac-pane[data-p="2"]'); if(t) t.innerHTML=acBoard(); }
/* the numbers around the board, without drawing the page again */
function acCounts(){ document.querySelectorAll('.shop-head .cur-chip b').forEach(function(b){ const c=b.parentNode; if(c.classList.contains('ul-c')) b.textContent=ulS().seals; else if(!c.classList.contains('jb-chip')&&/Intellect/.test(c.textContent)) b.textContent=(META.ip||0).toLocaleString(); });
  document.querySelectorAll('.chs-pill.ip').forEach(function(p){ p.innerHTML=inkIcon('brain')+' '+(META.ip||0)+' IP'; });
  document.querySelectorAll('.ac-chip,[data-ac="tab:2"]').forEach(function(b){ const o=b.querySelector('.ac-n'), n=acReady(); if(o) o.remove(); b.insertAdjacentHTML('beforeend',acDot(n)); });
  const r=document.querySelector('.jb .ul-r'); if(r){ const t=document.createElement('div'); t.innerHTML=ulRow(); const a=r.querySelector('.ul-t'), b=t.querySelector('.ul-t'); if(a&&b) a.replaceWith(b); } }
function acClaim(id){ const a=acBy(id); if(!a||acNow(a.g,a.p)!==a||!acCan(a)) return; const s=acS(), k=acGot(a); s.d[id]=k+1; AC.neu=null; AC.hit=id+k;
  if(k<2) META.ip=(META.ip||0)+AC_PAY[k]; else { ulS().seals+=AC_PAY[2]; AC.hold=a; } metaSave(); try{ SFX.card('card_place',0.7); }catch(e){}
  acPaint(); acCounts(); AC.hit=null; const f=function(){ const b=document.querySelector('.ac-bd .ac-m.c')||document.querySelector('#acWin [data-ac="shut"]'); if(b) b.focus({preventScroll:true}); }; f();
  if(k===2) setTimeout(function(){ if(AC.hold!==a) return; AC.hold=null; const n=acNow(a.g,a.p); AC.neu=n!==a?n.id:null; acPaint(); acCounts(); },1300); }

/* ---------- counting ---------- */
function acWord(q){ if(!AC.words){ AC.words={}; const E=window.EXPANSIONS||{}; Object.keys(E).forEach(function(k){ ((E[k].battle||{}).abcs||[]).forEach(function(a){ AC.words[a.q]=1; }); }); } return !!AC.words[q]; }
function acMatch(){ if(AC.m!==S){ AC.m=S; AC.lost=0; } }
function acSay(b){ const a=b[0]; setTimeout(function(){ ptBanner('Achievement: '+a.nm,(b.length>1?'And '+(b.length-1)+' more. ':'')+'Claim it in the Shop or in Challenges.'); },document.getElementById('abcChBanner')?2900:200); }
/* run fn, then say so if it finished a step */
function acTry(fn){ const L=acShown(), was=L.map(acCan); fn(acS().c,acS().s); const now=L.filter(function(a,i){ return !was[i]&&acCan(a); }); if(now.length){ metaSave(); acSay(now); } }
function acEv(e){ acMatch(); const up=function(k){ return function(c){ c[k]=(c[k]||0)+1; }; };
  if(e.t==='answer'){ if(!e.ok) return; const q=S.pending&&S.pending.card&&S.pending.card.q, run=CHT.ansStreak||0; acTry(function(c){ c.ans=(c.ans||0)+1; c.run=Math.max(c.run||0,run); if(q&&acWord(q)) c.voc=(c.voc||0)+1; }); }
  else if(e.t==='ko') acTry(function(c){ c.ko=(c.ko||0)+1; if(e.full) c.full=(c.full||0)+1; });
  else if(e.t==='thesis'){ const n=S.you.crit&&S.you.crit.name; acTry(function(c,s){ c.the=(c.the||0)+1; if(n&&s.lens.indexOf(n)<0) s.lens.push(n); }); }
  else if(e.t==='status') acTry(up('sta')); else if(e.t==='bookmark') acTry(up('bm')); else if(e.t==='evolve'){ if(e.act>=3) acTry(up('arc')); }
  else if(e.t==='win'){ const M=CHT.match, nd=S.scrim&&S.scrim.node, add=function(c,k,on){ if(on) c[k]=(c[k]||0)+1; };
    acTry(function(c,s){ add(c,'perf',M.answers>=3&&!M.wrong); add(c,'fast',(CHT.turnNo||0)<=8); add(c,'clean',!AC.lost); add(c,'back',AC.lost>=2); add(c,'field',!!nd); add(c,'elite',nd&&nd.type==='elite'); add(c,'cor',nd&&nd.corrupted);
      S.you.team.forEach(function(t){ if(t&&t.fe&&t.id&&s.fe.indexOf(t.id)<0) s.fe.push(t.id); }); }); } }

/* ---------- the Challenges page: the same rows, a tab at a time ---------- */
function acTabs(){ const st=abcChState(), n=function(L){ return L.filter(function(c){ return c.done&&!c.claimed; }).length; }, d=n(st.daily), w=n(st.weekly)+((!st.bonusClaimed&&st.weekly.every(function(c){ return c.claimed; }))?1:0), p=abcEpList().length;
  return '<div class="ac-tabs" role="tablist" aria-label="Challenges">'+[['<span class="nw">Today</span><span class="wd">Challenges</span>','<span class="nw">'+acDot(d)+'</span><span class="wd">'+acDot(d+w)+'</span>'],['This week',acDot(w)],['Achievements',acDot(acReady())],['Packs',acDot(p)]].map(function(t,i){ return '<button type="button" role="tab" data-ac="tab:'+i+'" aria-selected="'+(i===AC.tab)+'">'+t[0]+t[1]+'</button>'; }).join('')+'</div>'; }
function acPage(h){ const a=h.indexOf('<div class="chs-sec">'), b=h.lastIndexOf('<div class="sub-actions">'), t=h.indexOf('<div class="chs-p"'); if(a<0||b<0||t<0) return h;
  const st=abcChState(), sec=function(k){ const i=h.indexOf('<div class="chs-sec">',k), j=h.indexOf('</div>',i); return i<0?'':h.slice(i,j+6); }, s1=sec(a), s2=sec(a+10), i=h.indexOf('<div class="chs-bonus">'), j=h.indexOf('</div>',i), n=abcEpList().length;
  const pane=function(k,x){ return '<div class="ac-pane" role="tabpanel" data-p="'+k+'">'+x+'</div>'; };
  return h.slice(0,t)+'<div class="chs-p ac-ch" data-t="'+AC.tab+'">'+h.slice(h.indexOf('>',t)+1,a)+acTabs()+'<div class="ac-panes">'
    +pane(0,s1+st.daily.map(function(c,k){ return abcChCard(c,k,true,st); }).join('')+'<p class="ac-ft">Counts in Quickplay, Scrimmage and PreCon Arena. A card counts once it resolves, so a wrong answer doesn\u2019t.</p>')
    +pane(1,s2+st.weekly.map(function(c,k){ return abcChCard(c,k,false,st); }).join('')+h.slice(i,j+6))+pane(2,acBoard())
    +pane(3,'<div class="ac-op"><b>'+(n?n+(n===1?' pack':' packs')+' to open':'No packs waiting')+'</b>'+(n?'<button type="button" class="bigbtn" data-ac="packs">Open packs</button>':'')+'</div>'+inkText(abcEpGuide(st)))+'</div></div>'+h.slice(b); }

document.addEventListener('click',function(e){ if(!e.target||!e.target.closest) return; if(e.target.id==='acWin'){ AC.open=false; acPaint(); return; } const b=e.target.closest('[data-ac]'); if(!b) return; e.preventDefault(); e.stopPropagation(); const a=b.dataset.ac.split(':'), n=+a[1];
  if(a[0]==='open'){ if(jbOver()||JB.then) return; const f=[0,1,2,3].find(function(g){ return acReady(g); }); AC.grp=f==null?AC.grp:f; AC.neu=null; AC.open=true; acPaint(); }
  else if(a[0]==='shut'){ AC.open=false; AC.hold=null; acPaint(); const c=document.querySelector('.ac-chip'); if(c) c.focus({preventScroll:true}); }
  else if(a[0]==='grp'){ AC.grp=n; acPaint(); const q=document.querySelector('#acWin [data-ac="grp:'+n+'"],.ac-ch [data-ac="grp:'+n+'"]'); if(q) q.focus({preventScroll:true}); }
  else if(a[0]==='claim') acClaim(a[1]);
  else if(a[0]==='tab'){ AC.tab=n; AC.neu=null; const c=document.querySelector('.ac-ch'); if(c){ c.dataset.t=n; c.querySelectorAll('.ac-tabs button').forEach(function(x,i){ x.setAttribute('aria-selected',i===n); }); if(n===2){ const f=[0,1,2,3].find(function(g){ return acReady(g); }); if(f!=null) AC.grp=f; acPaint(); } } }
  else if(a[0]==='bay'){ acBay(n); }
  else if(a[0]==='packs'){ JB.win=true; jbWin(); } },true);
document.addEventListener('keydown',function(e){ if(!AC.open) return; if(e.key==='Escape'){ AC.open=false; acPaint(); const c=document.querySelector('.ac-chip'); if(c) c.focus({preventScroll:true}); return; }
  if(e.key==='Tab'){ const F=[].filter.call(document.querySelectorAll('#acWin button'),function(x){ return x.offsetParent; }), at=F.indexOf(document.activeElement); if(!F.length) return; if(e.shiftKey&&at<=0){ e.preventDefault(); F[F.length-1].focus(); } else if(!e.shiftKey&&at===F.length-1){ e.preventDefault(); F[0].focus(); } } });
document.addEventListener('change',function(e){ if(e.target&&e.target.dataset&&e.target.dataset.acrefill!=null) (S&&APP.screen==='play'?S.settings:APP.settings).handMin=e.target.checked?DEFAULTS.handMin:1; });

/* ---------- the Shop: three bays under the counter ---------- */
function acBay(n){ AC.bay=n; const f=document.querySelector('.jb-f'); if(!f) return; f.dataset.bay=n; f.querySelectorAll('.ac-sw button').forEach(function(x,i){ x.setAttribute('aria-selected',i===n); }); }
{ const ev=abcChEv, ko=abcChKO, page=chScreen, claim=abcChClaimable, shop=scrimVShop, strip=scrimCurrencyStrip, row=ulRow, list=jbList, rows=settingsRows, draw=render, scrim=handleScrim;
  abcChEv=function(side,e){ const r=ev.apply(this,arguments); try{ if(e&&abcChOk(side)) acEv(e); }catch(x){ console.warn('Achievements:',x); } return r; };
  abcChKO=function(side,a){ try{ if(a&&side==='you'&&abcChOk('you')){ acMatch(); AC.lost++; } }catch(x){} return ko.apply(this,arguments); };
  abcChClaimable=function(){ return claim.apply(this,arguments)+acReady(); };
  chScreen=function(){ const h=page.apply(this,arguments); try{ return acPage(h); }catch(x){ console.warn('Challenges:',x); return h; } };
  /* why the pack is chained, in words */
  ulRow=function(){ const s=ulS(); return row.apply(this,arguments).replace(/<small>[^<]*Wax Seals?<\/small>/,function(m){ return s.on?m:'<small>'+ulSeals(s.seals)+' saved. Beat a Corrupted Adaptation to break the chain.</small>'; }); };
  scrimVShop=function(){ const k=JB.sel; if(k) AC.bay=k==='ultra'?0:k.indexOf('o_')===0?2:PT_X[k]?1:AC.bay;
    return shop.apply(this,arguments).replace('<div class="jb-f">','<div class="jb-f" data-bay="'+AC.bay+'"><div class="ac-sw" role="tablist" aria-label="Shelf">'+['Ultra','Expansions','Orders'].map(function(t,i){ return '<button type="button" role="tab" aria-selected="'+(i===AC.bay)+'" data-ac="bay:'+i+'">'+t+'</button>'; }).join('')+'</div>').replace(/<p class="jb-n">[\s\S]*?<\/p>/,'')
      .replace('<span class="cur-strip">','<span class="cur-strip"><button type="button" class="cur-chip ac-chip" data-ac="open">'+inkIcon('medal')+'Achievements'+acDot(acReady())+'</button>'); };
  /* the note that used to sit under the stall */
  jbList=function(){ return list.apply(this,arguments).replace('</h2>','</h2><p class="ac-nt">Every 20th pack has a 50% chance of a bonus 100 IP. Packs never give you a card you already have, except extra Bookmark copies.</p>'); };
  settingsRows=function(s){ return rows.apply(this,arguments).replace(/<label class="set-row"><span>Min hand on draw[\s\S]*?<\/label>/,'<label class="set-row"><span>Refill low hands to '+DEFAULTS.handMin+'</span><input type="checkbox" data-acrefill="1" '+(s.handMin>1?'checked':'')+'></label>'); };
  render=function(){ const r=draw.apply(this,arguments); if(AC.open&&!(APP.screen==='scrim'&&document.querySelector('.jb'))){ AC.open=false; AC.hold=null; acPaint(); } return r; };
}
if(typeof window!=='undefined'&&window.ABC_CH) window.ABC_CH.ev=abcChEv;
if(typeof window!=='undefined') window.ABC_AC={ AC:AC, all:AC_ALL, s:acS, val:function(id){ return acVal(acBy(id)); }, now:acShown, ready:acReady, claim:acClaim, ev:acEv, board:acBoard };'''
A_CSS=r'''/* fix_achievements */
/* the Shop is as wide as the height allows, so the whole stall is on screen */
body[data-screen="scrim"] .scrim-wrap:has(.jb){padding:6px 12px 0;min-height:0}.scrim-wrap:has(.jb) .scrim-folder{margin-top:30px}.scrim-wrap:has(.jb) .vbody{padding:10px 16px 14px}
.scrim-wrap:has(.jb) .shop-head{margin:0 0 6px;display:flex;align-items:center;gap:8px}.shop-head>ik-t{margin-right:auto}.scrim-wrap:has(.jb) .shop-head .cur-strip{margin:0;display:flex;flex-wrap:nowrap;gap:9px;align-items:center}
.jb{--acw:min(100%,(100dvh - 446px)*2.208);width:max(var(--acw),min(100%,620px));margin:0 auto;overflow:hidden}
.jb .jb-f{position:relative;margin:0;border:0;padding:9px 11px 11px;display:grid;grid-template-columns:minmax(220px,1.15fr) minmax(190px,1fr) auto;gap:12px;align-items:stretch;justify-content:stretch}.jb .jb-f>.jb-r{display:flex;flex-direction:column;min-width:0;width:auto}.jb .jb-f>.jb-r>div{flex:1;align-items:center;justify-content:center;border-bottom-width:8px}
body[data-screen="scrim"] .jb .jb-f h3{margin-bottom:5px}.jb .jb-f .ul-r{flex:none}.jb .jb-f .ul-r>div{justify-content:flex-start;gap:14px;padding:7px 8px 6px 15px}.jb .jb-f .ul-i{width:76px}.jb .ul-t{gap:5px}.jb .ul-t b{font-size:20px;line-height:1.1}.jb .ul-t small{font-size:15.5px;line-height:1.22}.jb .ul-d{gap:5px}.jb .ul-d :is(svg,i){width:29px;height:29px}
.jb .jb-f .jb-r:not(.ul-r):not(.jb-o) .jb-i{width:31%;max-width:74px}.jb .jb-o>div{display:grid;grid-template-columns:repeat(4,44px);gap:3px;padding:5px;align-content:center}.jb .jb-k{width:44px;height:44px;margin:0}
.jb .jb-s{position:static;padding:6px 14px 7px}.jb .jb-tk{position:absolute;z-index:6;left:9px;right:9px;bottom:8px;margin:0;border-width:3px;box-shadow:0 0 0 4px #1d130c66;max-height:calc(100% - 18px);overflow:auto}
.ac-sw{display:none}.ac-chip{position:relative;cursor:pointer;background:#e3b04b!important;border-image:none!important;border:2px solid #1d130c!important;border-radius:4px 7px 5px 8px!important;min-height:40px;padding:2px 12px!important;color:#241608}.ac-chip:hover{background:#efc263!important}.ac-chip:focus-visible,[data-ac]:focus-visible{outline:3px solid #a3202c;outline-offset:2px}
.ac-n{display:inline-grid;place-items:center;min-width:22px;height:22px;margin-left:6px;padding:0 5px;border-radius:11px;background:#a3202c;color:#fff;border:2px solid #1d130c;font:700 13.5px/1 Spectral,Georgia,serif;box-sizing:border-box;vertical-align:middle}.ac-chip .ac-n{position:absolute;right:-8px;top:-9px;margin:0}
.ac-nt{margin:2px 0 8px!important;font-size:16px!important;line-height:1.35;color:#5a4630!important}
/* the board */
#acWin{position:fixed;inset:0;z-index:9000;background:#120b07cc;display:grid;place-items:center;padding:10px;box-sizing:border-box}#acWin>div{box-sizing:border-box;width:min(980px,100%);max-height:100%;overflow:auto;background:#f1e4c3;color:#2b1d12;border:4px solid #1d130c;border-radius:6px 10px 7px 9px;padding:13px 18px 14px;outline:0;font-family:'IM Fell English',Georgia,serif}
.ac-hd{display:flex;align-items:center;gap:10px;margin-bottom:3px}.ac-hd h2{margin:0 auto 0 0;font:400 30px/1 'IM Fell English',Georgia,serif;color:#2b1d12}.ac-hd .cur-chip{display:inline-flex;align-items:center;gap:5px;min-height:34px;padding:1px 10px;background:#fbf4df;border:2px solid #1d130c;border-radius:3px 6px 4px 7px;font-size:18px;color:#2b1d12}.ac-hd .cur-chip .ik{width:21px;height:21px;margin:0}.ac-hd .cur-chip b{font-weight:400}.ac-hd .jb-b{min-height:44px;padding:4px 16px;background:#8a241c;color:#fdf1d4;border:2px solid #1d130c;border-radius:4px 7px 5px 8px;font:400 18px/1 'IM Fell English',Georgia,serif;cursor:pointer}
.ac-bd{text-align:left;color:#2b1d12;font-family:'IM Fell English',Georgia,serif}.ac-bd *{box-sizing:border-box}.ac-bd .ac-ld{margin:0 0 8px;font:400 17px/1.3 'IM Fell English',Georgia,serif;color:#4d3a26}.ac-ld b{font-weight:400;color:#8a241c}
.ac-gt{display:none}.ac-gs{display:grid;grid-template-columns:1fr 1fr;gap:8px 22px}.ac-g h3{margin:0;padding:0 0 2px;font:400 20px/1.2 'IM Fell English',Georgia,serif;letter-spacing:0;text-transform:none;color:#8a241c;border-bottom:2px solid #1d130c}
.ac-a{display:grid;grid-template-columns:34px minmax(0,1fr) auto;gap:0 10px;align-items:center;padding:5px 0;min-height:66px;border-bottom:1.5px solid #1d130c33}.ac-a:last-child{border:0}.ac-a>.ik{width:34px;height:34px;margin:0}.ac-x b{display:block;font:400 18.5px/1.15 'IM Fell English',Georgia,serif;color:#2b1d12}.ac-x em{font:700 13px/1 Spectral,Georgia,serif;color:#fff;background:#1b625e;border-radius:4px;padding:2px 6px;vertical-align:2px}.ac-x small{display:block;font:400 15px/1.23 Spectral,Georgia,serif;color:#4d3a26}.ac-x small i{font-style:normal;white-space:nowrap;color:#7a4a12}
.ac-b{display:block;position:relative;height:8px;margin-top:3px;background:#d9c79c;border:1.5px solid #1d130c;border-radius:5px;overflow:hidden}.ac-b i{position:absolute;inset:0;background:#a8791f;transform-origin:0 0}
.ac-s{display:flex;gap:3px;align-items:center}.ac-m{position:relative;width:40px;height:44px;display:grid;place-items:center;padding:0;border:0;background:none;font:700 13px/1 Spectral,Georgia,serif;color:#4d3a26}.ac-m i{display:grid;place-items:center;width:36px;height:36px;border-radius:50%;border:2px dashed #7a6644;font-style:normal}.ac-m svg{width:38px;height:38px;margin:0}.ac-m.t svg{opacity:.32;filter:grayscale(.7)}.ac-m.d i{border:2px solid #1d130c;background:#d9b56a;color:#2b1d12}
.ac-m.c{cursor:pointer}.ac-m.c i{border:2px solid #1d130c;background:#f7d777;color:#2b1d12}.ac-m.c::after{content:"";position:absolute;inset:0;margin:auto;width:40px;height:40px;border-radius:50%;outline:3px solid #a3202c;animation:acP 1.3s infinite}@keyframes acP{50%{outline-offset:3px;outline-color:#a3202c77}}.ac-m.hit :is(svg,i){animation:acH .38s cubic-bezier(.3,1.5,.5,1)}@keyframes acH{0%{transform:scale(2.4) rotate(-22deg);opacity:0}60%{transform:scale(.9)}}
.ac-bd .ac-ft,.ac-pane .ac-ft{margin:6px 0 0;font:400 15px/1.35 Spectral,Georgia,serif;color:#4d3a26;text-align:left}
/* Challenges */
body .title-screen.sub-screen.chs:has(.ac-ch){padding:40px 34px 20px;margin:0 auto 20px;max-width:1020px}.sub-screen .chs-p.ac-ch{max-width:none;margin:0 0 6px}.ac-ch .chs-top{flex-direction:row!important;justify-content:space-between!important;margin:0 0 6px;flex-wrap:nowrap}.ac-ch .chs-top .sub-h{font-size:34px!important;line-height:1.1;padding:0!important;margin:0!important;background:none!important}.ac-ch .chs-top .sub-h::after,.ac-ch .chs-top .sub-h::before{display:none!important}
.ac-tabs{display:flex;gap:6px;border-bottom:2px solid #1d130c;margin-bottom:9px}.ac-tabs button{min-height:44px;padding:5px 15px;margin:0;font:400 19px/1.05 'IM Fell English',Georgia,serif;color:#2b1d12;background:#fbf4df;border:2px solid #1d130c;border-bottom:0;border-radius:4px 7px 0 0;cursor:pointer}.ac-tabs [aria-selected=true]{background:#8a241c;color:#fdf1d4}
.ac-pane{display:none;min-width:0}.ac-ch[data-t="2"] [data-p="2"],.ac-ch[data-t="3"] [data-p="3"]{display:block}.ac-ch .chs-sec{margin:0 0 4px;font-size:22px;padding-bottom:6px}.ac-ch .chs-bonus{margin-top:2px}.ac-op{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:9px;padding:6px 14px;min-height:60px;background:#e3b04b;border:2px solid #1d130c;border-radius:4px 7px 5px 8px;font-size:20px;color:#241608}.ac-op b{font-weight:400}.ac-op .bigbtn{margin:0!important;min-height:44px!important;font-size:19px!important;padding:2px 16px!important}
@media(min-width:861px){.ac-tabs .nw,.ac-tabs [data-ac="tab:1"]{display:none}.ac-ch:is([data-t="0"],[data-t="1"]) .ac-panes{display:grid;grid-template-columns:1fr 1fr;gap:0 26px}.ac-ch:is([data-t="0"],[data-t="1"]) :is([data-p="0"],[data-p="1"]){display:block}.ac-ch[data-t="1"] [data-ac="tab:0"]{background:#8a241c;color:#fdf1d4}}
@media(max-width:860px){.ac-tabs .wd{display:none}.ac-ch[data-t="0"] [data-p="0"],.ac-ch[data-t="1"] [data-p="1"]{display:block}}
/* short and wide: the bays stand beside the stall */
@media(min-width:1000px) and (max-height:760px){.jb{width:min(100%,(100dvh - 190px)*2.7);display:grid;grid-template-columns:1.62fr 1fr;grid-template-areas:"s f" "y f"}.scrim-wrap:has(.jb) .scrim-folder{width:min(1240px,100%);max-width:none}.jb .jb-t{grid-area:s;align-self:start}.jb .jb-s{grid-area:y}.jb .jb-f{grid-area:f;grid-template-columns:minmax(0,1fr);grid-template-rows:auto auto 1fr;gap:6px;padding:7px 10px;border-left:4px solid #1d130c;background-size:890px auto}body[data-screen="scrim"] .jb .jb-f h3{margin-bottom:2px;font-size:15px}.jb .jb-f .ul-i{width:58px}.jb .ul-d :is(svg,i){width:23px;height:23px}.jb .jb-f .jb-r:not(.ul-r):not(.jb-o) .jb-i{width:50px}.jb .jb-o>div{grid-template-columns:repeat(6,44px);gap:2px;padding:4px}#acWin>div{padding:9px 18px}.ac-a{min-height:56px;padding:2px 0}.ac-gs{gap:4px 22px}}
/* one shelf, three tabs: phones, upright or sideways */
@media(max-width:640px),(max-width:999px) and (max-height:560px){.jb .jb-f{display:block;padding:8px}.ac-sw{display:flex;gap:5px;margin-bottom:7px}.jb .ac-sw button{flex:1;min-height:44px;margin:0;padding:2px 3px;font-size:16px;line-height:1.05;color:#2b1d12;background:#e8cf9b;border:2px solid #1d130c;border-radius:3px 6px 4px 7px;box-shadow:none}.jb .ac-sw [aria-selected=true]{background:#e3b04b;outline:2px solid #f6e6be}.jb .jb-f>.jb-r{display:none}.jb .jb-f[data-bay="0"] .ul-r,.jb .jb-f[data-bay="1"] .jb-r:not(.ul-r):not(.jb-o),.jb .jb-f[data-bay="2"] .jb-o{display:flex}body[data-screen="scrim"] .jb .jb-f>.jb-r>h3{display:none}.jb .jb-f>.jb-r>div{height:172px;flex:none}.jb .jb-f .ul-r>div{padding-left:20px;gap:18px}.jb .jb-f .ul-i{width:84px}.jb .ul-d :is(svg,i){width:32px;height:32px}.jb .jb-f .jb-r:not(.ul-r):not(.jb-o) .jb-i{width:29%;max-width:82px}.jb .jb-o>div{grid-template-columns:repeat(6,44px);gap:7px 5px}}
@media(max-width:640px){.jb{width:auto;margin:0 -8px}body[data-screen="scrim"] .scrim-wrap:has(.jb){padding:46px 6px 6px}.scrim-wrap:has(.jb) .scrim-folder{margin-top:22px}.scrim-wrap:has(.jb) .vbody{padding:8px 14px 12px}.shop-head>ik-t{display:none}.scrim-wrap:has(.jb) .shop-head .cur-strip{width:100%;gap:6px}.shop-head .cur-chip{font-size:0!important;padding:1px 4px!important;min-height:40px;display:inline-flex!important;align-items:center;gap:4px}.shop-head .cur-chip b{font-size:17px}.shop-head .cur-chip .ik,.shop-head .ul-c .ul-se{width:20px;height:20px;margin:0}.shop-head .ac-chip{font-size:16.5px!important;margin-right:auto;padding:1px 9px!important}.jb .jb-tk{left:5px;right:5px;bottom:5px}.jb .jb-s{padding:6px 11px 8px}
#acWin{padding:6px}#acWin>div{padding:10px 11px 11px}.ac-hd{gap:6px}.ac-hd h2{font-size:23px}.ac-hd .cur-chip{padding:1px 7px;font-size:17px}.ac-hd .jb-b{padding:4px 11px}
body .title-screen.sub-screen.chs:has(.ac-ch){padding:40px 15px 26px;margin:6px 6px 74px}.ac-ch .chs-top .sub-h{font-size:27px!important}.sub-screen .ac-ch .chs-meta{gap:5px;font-size:16px;flex-wrap:nowrap}.ac-ch .chs-pill{padding:1px 4px!important;white-space:nowrap}.ac-tabs{gap:3px}.ac-tabs button{flex:1 1 auto;padding:4px 5px;font-size:16.5px}.ac-tabs .ac-n{margin-left:3px;min-width:20px;height:20px;font-size:13px}.ac-ch .chs-t{min-height:58px;padding:5px 4px}.ac-ch .chs-c b{font-size:20px}}
@media(max-width:760px),(max-width:999px) and (max-height:560px){.ac-ld{font-size:16px!important}.ac-gt{display:flex;gap:4px;margin:0 0 6px}.ac-gt button{flex:1;min-height:44px;margin:0;padding:2px;font:400 16px/1.05 'IM Fell English',Georgia,serif;color:#2b1d12;background:#fbf4df;border:2px solid #1d130c;border-radius:3px 6px 4px 7px;position:relative;cursor:pointer}.ac-gt [aria-selected=true]{background:#8a241c;color:#fdf1d4}.ac-gt .ac-n{position:absolute;right:-3px;top:-10px;margin:0}.ac-gs{display:block}.ac-g{display:none}.ac-g.on{display:block}.ac-g h3{display:none}}
@media(max-width:640px){.ac-a{grid-template-columns:36px minmax(0,1fr);gap:4px 11px;padding:9px 0}.ac-a>.ik{width:36px;height:36px}.ac-s{grid-column:2;gap:10px}.ac-x b{font-size:20px}.ac-x small{font-size:16px}}
@media(max-width:640px) and (max-height:720px){.jb .jb-f>.jb-r>div{height:146px}.jb .jb-f .ul-i{width:70px}.ac-a{padding:6px 0}}
/* a phone on its side */
@media(min-width:641px) and (max-width:999px) and (max-height:560px){.jb{width:100%;display:grid;grid-template-columns:1.35fr 1fr;grid-template-areas:"s f" "y f"}.scrim-wrap:has(.jb) .scrim-folder{max-width:none;width:100%}.jb .jb-t{grid-area:s;align-self:start}.jb .jb-s{grid-area:y;padding:3px 10px}.jb .jb-s>b{display:none}body[data-screen="scrim"] .jb .jb-say{font-size:16px}.jb .jb-f{grid-area:f;border-left:4px solid #1d130c;background-size:890px auto}.jb .jb-o>div{grid-template-columns:repeat(5,44px);gap:3px}}
@media(prefers-reduced-motion:reduce){.ac-m::after,.ac-m :is(svg,i){animation:none!important}}
@media(max-width:640px){.ac-ch .chs-top .sub-h{font-size:24px!important}.sub-screen .ac-ch .chs-meta{font-size:15px}.ac-ch .chs-pill .ik{width:17px;height:17px;margin:0 2px 0 0}.ac-tabs button{position:relative}.ac-tabs .ac-n{position:absolute;right:-3px;top:-11px;margin:0}.ac-tabs{margin-top:12px}}
@media(max-height:760px){body .title-screen.sub-screen.chs:has(.ac-ch){padding-top:36px;padding-bottom:12px;margin-bottom:8px}.ac-ch .chs-c{padding-top:0;padding-bottom:0;border-width:8px}.ac-ch .chs-t{min-height:54px;padding:4px}.ac-ch .chs-c p{margin-bottom:3px}.ac-ch .chs-bar{height:15px}.ac-ch .chs-top{margin-bottom:3px}.ac-tabs{margin-bottom:5px}.ac-tabs button{min-height:40px}.ac-ch .ac-a{min-height:52px;padding:2px 0}.ac-ch .ac-gs{gap:3px 22px}.ac-ch .chs-sec{margin-bottom:1px}}
@media(max-width:640px) and (max-height:760px){.ac-ch .ac-a{padding:4px 0}.ac-ch .chs-c{gap:9px}.ac-pane[data-p="0"] .ac-ft{display:none}}
@media(min-width:641px) and (max-width:999px) and (max-height:560px){body .title-screen.sub-screen.chs:has(.ac-ch){padding:38px 20px 4px;margin:0 6px 2px;max-width:none}.ac-ch[data-t="0"] [data-p="0"],.ac-ch[data-t="1"] [data-p="1"]{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 7px}.ac-ch[data-t="0"] [data-p="1"],.ac-ch[data-t="1"] [data-p="0"]{display:none!important}.ac-ch :is([data-p="0"],[data-p="1"])>:not(.chs-c){grid-column:1/-1}.ac-ch .chs-c{grid-template-columns:auto minmax(0,1fr);gap:2px 8px;margin:0}.ac-ch .chs-s{grid-column:2;flex-direction:row;align-items:center;flex-wrap:wrap;gap:4px 8px;font-size:16px}.ac-ch .chs-t{grid-row:1/3}.ac-ch .chs-c b{font-size:18px}.ac-ch .chs-c p{font-size:15px}.ac-pane[data-p="0"] .ac-ft{display:none}.ac-ch .chs-top .sub-h{font-size:24px!important}.ac-tabs .ac-n{margin-left:4px}.ac-op{min-height:46px;margin-bottom:4px}.ac-ch .ep-guide{display:grid;grid-template-columns:repeat(3,1fr);gap:4px 12px}.ac-ch .ep-guide>b{grid-column:1/-1}.ac-ld{display:none}#acWin>div{padding:7px 14px}.ac-hd .jb-b{min-height:40px}}
body[data-screen="scrim"]:has(.jb) #game,body:has(.ac-ch) #game{padding-bottom:4px}
@media(max-width:640px){.ac-ch .ac-ld{display:none}body[data-screen="scrim"] .scrim-wrap:has(.jb){padding-top:36px}.scrim-wrap:has(.jb) .scrim-folder{margin-top:20px}}
@media(max-width:640px) and (max-height:720px){.scrim-wrap:has(.jb) .scrim-folder{margin-top:14px}.scrim-wrap:has(.jb) .vbody{padding-bottom:6px}.ac-ch .ac-ft{display:none}}
@media(min-width:861px) and (max-height:720px){.ac-ch .ac-gt{display:flex;gap:6px;margin:0 0 6px}.ac-ch .ac-gt button{flex:1;position:relative;min-height:40px;margin:0;font:400 18px/1 'IM Fell English',Georgia,serif;color:#2b1d12;background:#fbf4df;border:2px solid #1d130c;border-radius:3px 6px 4px 7px;cursor:pointer}.ac-ch .ac-gt [aria-selected=true]{background:#8a241c;color:#fdf1d4}.ac-ch .ac-gs{display:block}.ac-ch .ac-g{display:none}.ac-ch .ac-g.on{display:block}.ac-ch .ac-g h3{display:none}}
@media(min-width:641px) and (max-width:999px) and (max-height:560px){.ac-ch .chs-top,.ac-ch .ac-ft{display:none}.jb{width:min(100%,(100dvh - 146px)*3.1)}}
body .title-screen.sub-screen.chs:has(.ac-ch)::before{display:none}
@media(min-width:641px) and (max-width:999px) and (max-height:560px){body[data-screen="scrim"] .scrim-wrap:has(.jb){padding-top:0}.scrim-wrap:has(.jb) .scrim-folder{margin-top:20px}.scrim-wrap:has(.jb) .vbody{padding:7px 14px 6px}.ac-op{min-height:44px}}
.ac-bd .ac-ft{margin-top:3px}
@media(max-width:374px){.shop-head .ac-chip{font-size:15px!important;padding:1px 6px!important}.shop-head .ac-chip .ik{display:none!important}.scrim-wrap:has(.jb) .shop-head .cur-strip{gap:4px}.shop-head .cur-chip b{font-size:16px}.ac-ch .chs-pill .ik{display:none!important}.ac-ch .chs-top .sub-h{font-size:21px!important}.sub-screen .ac-ch .chs-meta{font-size:14px;gap:2px}.ac-tabs button{font-size:15px;padding:4px 3px}.jb .jb-o>div{grid-template-columns:repeat(5,44px)}}
.ac-bd .ac-ld{margin-bottom:6px}
.scrim-wrap:has(.jb) .shop-head :is(.ac-chip,.jb-chip){min-height:44px!important;min-width:44px;margin-block:-3px!important}'''
T_JS=r'''/* fix_board_tiles */ /* ---- one tile for every character on the board ----
   Name and corner (Act or 1E), art, a health bar in blocks of 10 HP, then Attack, HP and Block.
   Backstage and Active use the same tile. Boss puppets keep their own card. */
const BT={ evo:null, sw:'<svg class="tl-i" viewBox="0 0 12 12" aria-hidden="true"><path d="M12 0L11.5 3 5.7 8.8 7 10 6 11 4.2 9.3 1.8 11.7.3 10.2 2.7 7.8 1 6 2 5l1.2 1.3L9 .5z"/></svg>',
  sh:'<svg class="tl-i" viewBox="0 0 12 12" aria-hidden="true"><path d="M6 0l5 1.6V6c0 3-2.200 5-5 6-2.800-1-5-3-5-6V1.6z"/></svg>',
  short:{"UNIT-0 \u201cThe Awakened\u201d": "Unit-0", "Thomas & Ann Putnam": "The Putnams", "Rosencrantz & Guildenstern": "Ros. & Guil.", "Voltemand & Cornelius": "Volt. & Cornelius", "Captain Robert Walton": "Capt. Walton", "Victor Frankenstein": "V. Frankenstein", "William Frankenstein": "W. Frankenstein", "The Hound of the Baskervilles": "The Hound", "Professor James Moriarty": "Prof. Moriarty", "Colonel Sebastian Moran": "Col. Moran", "Inspector Lestrade": "Insp. Lestrade", "Dr. Grimesby Roylott": "Dr. Roylott", "Charles Augustus Milverton": "C. A. Milverton", "King Duncan (Sleeping)": "Sleeping Duncan", "The Wicked Witch of the West": "Wicked Witch", "Glinda the Good Witch": "Glinda", "The Great and Powerful Oz": "Powerful Oz", "A Flying Monkey Soldier": "Flying Monkey", "A Munchkin Land Citizen": "Munchkin", "An Emerald City Guard": "Emerald Guard", "Lake Okeechobee Hurricane": "The Hurricane", "Town of Eatonville": "Eatonville", "Lord and Lady Capulet": "The Capulets", "Lord and Lady Montague": "The Montagues", "Charybdis and Scylla": "Charybdis & Scylla", "The Wonderful Wizard of Oz": "Wizard of Oz", "Professor Moriarty": "Prof. Moriarty", "Dorothy And Toto": "Dorothy & Toto", "Captain Jane, Pirate Queen": "Captain Jane", "Jason Gadsbury / J. Jameson Gattington": "Gadsbury"} };
function btEsc(t){ return String(t==null?'':t).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
/* an evolved character keeps its own name; the Act shows in the corner */
function btName(c){ let n=String((c._actBase&&c._actBase.name)||c.name||'').replace(/\s*\((1E|Ultra)\)\s*$/i,'').trim();
  if(BT.short[n]) return BT.short[n];
  n=n.replace(/^(The|An?)\s+/,''); if(n.length<=17) return n;
  const cut=n.split(/,|\s+[\u2014\u201c]|\s+(?:of|the|and|&|\/)\s+/i)[0].trim(), w=n.split(/\s+/), f=w[0][0]+'. '+w[w.length-1];
  if(cut!==n&&cut.length>3&&cut.length<=17) return cut; return f.length<=17?f:abcShortName(n); }
/* the Act number shows only on a character that has an Act II card */
function btEvolves(c){ if(!BT.evo){ BT.evo={}; (DATA.acts||[]).forEach(function(a){ if(a.act===2) BT.evo[a.from]=1; }); } return actBaseOk(c)&&!!BT.evo[actStageId(c)]; }
function btCorner(c){ const a=c.act||1; if(a>1) return ['a'+a,'<small>ACT</small>'+roman(a),'Act '+roman(a)]; if(c.fe) return /\(Ultra\)/i.test(c.name)||ucIs(c)?['ul','UL','Ultra']:['e1','1E','First Edition']; return btEvolves(c)?['a1','<small>ACT</small>I','Act I']:['no','','']; }
function btStat(k,m,have,cost){ const l=(m&&m.label)||'\u2013'; let d=''; cost=Math.max(0,cost||0); for(let i=0;i<Math.min(6,Math.max(cost,have));i++) d+='<u'+(i<have?' class="on"':'')+'></u>';
  return '<span class="tl-s '+k+(l.length>5?' xl':l.length>4?' lg':'')+(m&&have>=cost?' rdy':'')+'" title="'+btEsc((k==='atk'?'Attack: ':'Block: ')+((m&&m.n)||'')+' '+l+', '+have+' of '+cost+' charged')+'"><b>'+(k==='atk'?BT.sw:BT.sh)+btEsc(l)+'</b><i>'+d+'</i></span>'; }
function btTile(c,side,act){ const dead=c.hp<=0, pct=Math.max(0,Math.min(100,c.hp/c.maxHp*100)), nm=btName(c), k=btCorner(c), st=statusKeys(c), H=window.STATUS_HELP, was=c._btPrev==null?pct:c._btPrev; c._btPrev=pct;
  const fs=Math.min(13,(k[1]?73:92)/(.485*Math.max(nm.length,1))), seg=c.maxHp<=200?10:c.maxHp<=400?20:50, ac=(c.atkCharge||[]).length, bc=(c.blkCharge||[]).length;
  let ic=st.slice(0,st.length>3?2:3).map(function(x){ return '<em class="'+(H[x].tone||'neg')+'" data-statushelp="'+x+'" title="'+H[x].n+'">'+H[x].ic+'</em>'; }).join(''); if(st.length>3) ic+='<em class="more" title="'+btEsc(st.slice(2).map(function(x){ return H[x].n; }).join(', '))+'">+'+(st.length-2)+'</em>';
  const live=c.act>1&&c.passive&&c.passive.lowHpAtkAdd&&!dead&&c.hp<c.maxHp/2;
  return '<div class="tl-h '+k[0]+(c.fe?' fe':'')+'"><span class="tl-n" style="font-size:'+fs.toFixed(2)+'cqw">'+btEsc(nm)+'</span><span class="tl-t" title="'+k[2]+'">'+k[1]+'</span></div>'
   +'<div class="tl-a" style="background-color:'+c.accent+'">'+(c.img?'<img class="bm-img" src="'+c.img+'" alt="" style="object-position:'+(c.imgpos||'50% 20%')+'">':'<span class="tl-mono">'+initials(c.name)+'</span>')
   +(ic||live?'<span class="tl-st">'+ic+(live?'<em class="live" title="'+btEsc(c.passive.name)+' is active">\u2726</em>':'')+'</span>':'')+(dead?'<span class="tl-ko">KO</span>':'')
   +(act?'<button class="pc-flip" data-benchinfo="'+side+':'+c.uid+'" title="Ability details" aria-label="Open '+btEsc(c.name)+'">i</button>':(side==='you'&&!dead?'<button class="bm-swap" data-do="swap:'+c.uid+'" title="Bring to Active (one swap per turn)">\u21c4</button>':''))+'</div>'
   +'<div class="tl-b '+(pct>=80?'g':pct>=50?'y':'r')+'" style="--n:'+(c.maxHp/seg)+'"><u style="width:'+was+'%" data-w="'+pct+'"></u><i style="width:'+pct+'%"></i></div>'
   +'<div class="tl-f">'+btStat('atk',c.atk,ac,c.atk&&attackCostFor(side,c.atk))+'<span class="tl-hp'+(c.hp>999?' lg':'')+'"><b>'+Math.max(0,c.hp)+'</b><small>HP</small></span>'+btStat('blk',c.blk,bc,c.blk&&blockCostFor(c,c.blk))+'</div>'; }
{ const bench=benchTiles, tile=charTile, trails=fxHpTrails;
  benchTiles=function(p,mine){ try{ const side=mine?'you':'opp'; return p.team.map(function(c,i){ if(i===p.activeIdx) return ''; const dead=c.hp<=0; if(dead&&S&&S.drawn&&p._drawn) return ''; const drop=mine&&!dead;
      return '<div class="bench-mini tl'+(dead?' dead':'')+(c.fe?' fe':'')+(drop?' drop-zone':'')+'" title="'+btEsc(c.name)+'" data-benchinfo="'+side+':'+c.uid+'"'+(drop?' data-drop="1" data-charuid="'+c.uid+'"':'')+'>'+btTile(c,side)+'</div>'; }).join(''); }
    catch(e){ console.warn('Board tiles:',e); return bench.apply(this,arguments); } };
  charTile=function(p,side){ const h=tile.apply(this,arguments), c=active(p); if(!h||!c||c._boss) return h;
    try{ const i=h.indexOf('<div class="pc-moves">'), j=h.indexOf('>'); if(i<0) return h;
      const open=h.slice(0,j+1).replace(/class="([^"]*)"/,function(m,k){ return 'class="'+k.split(/\s+/).filter(function(x){ return /^(char|you|opp|dead|fe|act\d|evo-in|drop-zone)$/.test(x); }).join(' ')+' tla"'; });
      return open+'<span class="pc-name" hidden>'+btEsc(c.name)+'</span><div class="tl tl-act'+(c.fe?' fe':'')+(c.hp<=0?' dead':'')+'">'+btTile(c,side,true)+'</div>'+h.slice(i); }
    catch(e){ console.warn('Board tiles:',e); return h; } };
  fxHpTrails=function(){ trails.apply(this,arguments); try{ document.querySelectorAll('.tl-b>u').forEach(function(u){ if(u.style.width!==u.dataset.w+'%') requestAnimationFrame(function(){ u.style.width=u.dataset.w+'%'; }); }); }catch(e){} }; }
window.ABC_BT={ name:btName, tile:btTile, evolves:btEvolves, corner:btCorner };'''
T_CSS=r'''/* fix_board_tiles */
.tl{container-type:inline-size;--k:#1d1712;--pp:#f6ecd4;display:grid!important;grid-template-rows:auto minmax(0,1fr) auto auto;overflow:visible!important;background:var(--pp)!important;border:2px solid var(--k)!important;border-radius:6px!important;padding:0!important;color:var(--k);text-align:left;box-sizing:border-box}
.tl *{box-sizing:border-box}.tl.fe{border-color:#c9971f!important}
.tl-h{display:flex;align-items:stretch;height:17.5cqw;min-height:15px;background:var(--pp);border-bottom:1.5px solid var(--k);font-family:Anton,var(--cond);line-height:1}
.tl-n{flex:1;min-width:0;display:flex;align-items:center;padding-left:3cqw;white-space:nowrap;overflow:hidden;text-transform:uppercase;letter-spacing:.01em}
.tl-t{flex:none;width:19cqw;display:flex;flex-direction:column;align-items:center;justify-content:center;border-left:1.5px solid var(--k);font-size:9.5cqw;background:#e2d3ac}.tl-t small{font-size:5cqw;letter-spacing:.06em;line-height:1.1}
.tl-h.e1 .tl-t{background:#1d1712;color:#f5d273;font-size:12cqw}.tl-h.ul .tl-t{background:linear-gradient(135deg,#5b2a9c,#a8307c);color:#fff;font-size:12cqw}.tl-h.a2 .tl-t{background:#2a6f8f;color:#fff}.tl-h.a3 .tl-t{background:#9c2a22;color:#fff}.tl-h.fe{background:linear-gradient(100deg,#e2b33c,#f8e29a 45%,#d9a32b)}
.tl-a{position:relative;min-height:0;overflow:hidden;background:#2b2620;display:grid;place-items:center;color:#fff}.tl .bm-img{position:absolute;inset:0;width:100%!important;height:100%!important;object-fit:cover}
.tl-b{position:relative;height:9cqw;min-height:7px;background:#4a3a30;border-top:1.5px solid var(--k);border-bottom:1.5px solid var(--k)}.tl-b :is(i,u){position:absolute;left:0;top:0;bottom:0;background:#3fa35a}.tl-b u{background:#fff3d6;transition:width .6s ease-out .15s}.tl-b.y i{background:#e0a92b}.tl-b.r i{background:#cf3d2c}
.tl-b::after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,transparent 0 calc(100%/var(--n) - 1px),#1d1712 calc(100%/var(--n) - 1px) calc(100%/var(--n)))}
.tl-f{display:grid;grid-template-columns:1fr .92fr 1fr;height:22cqw;min-height:19px;font-family:Anton,var(--cond);line-height:1}
.tl-f>span{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1.6cqw;min-width:0;white-space:nowrap;font-style:normal}
.tl-f b{font-weight:400;font-size:11.6cqw;display:flex;align-items:center;gap:1.2cqw}.tl-i{width:7.6cqw;height:7.6cqw;fill:currentColor;flex:none}
.tl-s i{display:flex;gap:1.3cqw}.tl-s u{width:5cqw;height:3cqw;border-radius:1cqw;background:#0000;border:1px solid currentColor;opacity:.75}.tl-s u.on{background:#ffe08a;border-color:#ffe08a;opacity:1}
.tl-s.atk{background:#a8321f;color:#fff}.tl-s.blk{background:#22548f;color:#fff}.tl-s.rdy{box-shadow:inset 0 0 0 1.500px #ffe08a}
.tl-hp{border-left:1.5px solid var(--k);border-right:1.5px solid var(--k);flex-direction:row!important;gap:1.2cqw!important;align-items:baseline!important;align-content:center;padding-top:5.4cqw}.tl-hp b{font-size:12.5cqw}.tl-hp small{font-size:7.2cqw}
.tl-st{position:absolute;left:2.5cqw;bottom:2.5cqw;display:flex;gap:1.5cqw;z-index:3}.tl-st em{font:400 8.5cqw/1 Anton,var(--cond);min-width:15cqw;height:14cqw;display:grid;place-items:center;border-radius:3px;background:#d9641c;color:#fff;border:1.5px solid var(--k)}.tl-st em.pos{background:#2f8a54}.tl-st em.key{background:#7a4bb0}.tl-st .more{background:var(--k)}
.tl .bm-swap{position:absolute!important;top:auto!important;left:auto!important;right:2.5cqw!important;bottom:2.500cqw!important;transform:none!important;width:24px!important;height:22px!important;line-height:18px!important;font-size:14px;border-radius:4px;z-index:4}
.tl.dead{filter:grayscale(1);opacity:.62}.tl-ko{position:absolute;font:400 26cqw/1 Anton,var(--cond);color:#fff;text-shadow:0 2px 0 #000;transform:rotate(-8deg)}

.tl .pc-flip{position:absolute!important;right:2.5cqw!important;bottom:2.5cqw!important;top:auto!important;left:auto!important;z-index:4}
.tl-s.lg b{font-size:10cqw;gap:.6cqw}.tl-s.lg .tl-i{width:6.4cqw;height:6.4cqw}
.tl-h{border-radius:4px 4px 0 0;overflow:hidden}.tl-f{border-radius:0 0 4px 4px;overflow:hidden}.tl-mono{font:400 30cqw/1 Anton,var(--cond);color:#fff}.tl-st .live{background:#e3b04b;color:#1d1712}.tl-hp.lg b{font-size:10cqw}
@container (max-width:100px){.tl-t small{display:none}.tl-h .tl-t{font-size:12cqw}}
body.abc-arena[data-screen="play"] .bench-mini.tl{width:108px!important;height:95px!important;flex:none}body.abc-arena[data-screen="play"] .bench-mini.tl::before,.char.tla::before{display:none!important}
.char.tla>.pc-name{display:none!important}.char.tla>.tl-act{position:absolute;inset:0;z-index:2;border:0!important}body.abc-arena[data-screen="play"] .side .char.tla{height:146px!important;min-height:146px!important;padding:0!important;background:#1d1712!important}
body.abc-arena.abc-phone[data-screen="play"] .side .char.tla{height:150px!important;min-height:150px!important}
/* phone: four tiles take the whole row, and the piles move beside the Active */
body.abc-arena.abc-phone[data-screen="play"] .bench-mini.tl{width:88px!important;height:96px!important}body.abc-arena.abc-phone[data-screen="play"] .bench:has(.tl){gap:6px!important;justify-content:center!important;padding:0!important}
body.abc-arena.abc-phone[data-screen="play"] .piles .deckstack .edge:nth-child(-n+4){display:none}
body.abc-arena.abc-phone[data-screen="play"] .opp-side .piles{grid-row:3;grid-column:2;justify-self:start;align-self:end!important;margin:0 0 6px 10px!important;gap:10px!important}
body.abc-arena.abc-phone[data-screen="play"] .you-side .piles{grid-row:5;grid-column:2;justify-self:start;align-self:start!important;margin:18px 0 0 10px!important;gap:10px!important}
body.abc-arena.abc-phone[data-screen="play"] .opp-side .lenschip{align-self:start!important}body.abc-arena.abc-phone[data-screen="play"] .you-side .lenschip{align-self:end!important}
.tl-h.no .tl-t{display:none}
body.abc-arena.abc-phone[data-screen="play"] .you-side .piles{margin-top:6px!important}body.abc-arena.abc-phone[data-screen="play"]:not(.abc-duo-c):not(.abc-duo-p) .you-side .lenschip:not(.empty){padding:7px 5px 5px!important;min-height:0!important;margin-bottom:0!important;gap:3px}body.abc-arena.abc-phone[data-screen="play"]:not(.abc-duo-c):not(.abc-duo-p) .you-side .lenschip .lc-port{display:none}body.abc-arena.abc-phone[data-screen="play"]:not(.abc-duo-c):not(.abc-duo-p) .you-side .lenschip .lc-toggle{top:-10px;right:-4px}
/* folding phones */
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .abc-stage{grid-template-columns:8px 180px 144px 122px 4px 8px}body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .bench:has(.tl){grid-template-columns:repeat(2,86px)!important;gap:4px!important}body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .bench-mini.tl{width:86px!important;height:84px!important}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .piles{grid-column:4!important;flex-direction:row!important;justify-self:center;align-self:end!important;margin:0 0 5px!important}body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .piles{grid-row:2!important}body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .you-side .piles{grid-row:4!important}
body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .bench:has(.tl){grid-column:2/5;gap:6px!important}body.abc-arena.abc-phone.abc-duo-l[data-screen="play"] .bench-mini.tl{width:96px!important;height:94px!important}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .bench-mini.tl{width:112px!important;height:108px!important}body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .bench-mini.tl{width:82px!important;height:92px!important}body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .bench:has(.tl){grid-template-columns:repeat(2,82px)!important;gap:5px!important}
body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .piles{grid-column:5!important;grid-row:3!important;justify-self:center;align-self:center!important;margin:0!important}body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .piles{grid-column:2!important;grid-row:5!important;align-self:end!important;justify-self:center;margin:0 0 12px!important}body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .opp-side .lenschip{align-self:center!important}body.abc-arena.abc-phone.abc-duo-p[data-screen="play"] .you-side .lenschip{align-self:start!important}
body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .lenschip{grid-column:2!important;justify-self:end!important;align-self:center!important;width:92px!important;max-width:92px!important;margin:0!important}body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .opp-side .side-meta{max-width:84px;font-size:10px!important}body.abc-arena.abc-phone.abc-duo-c[data-screen="play"] .piles .deckstack .edge{display:none}
/* classic board, and phones held sideways */
body[data-screen="play"]:not(.abc-arena) .bench-mini.tl{width:108px!important;height:100px!important}body[data-screen="play"]:not(.abc-arena) .char.tla{position:relative;padding:0!important;height:190px!important;min-height:190px!important}
body[data-screen="play"]:not(.abc-arena) .char.tla>.pc-moves{position:absolute;left:calc(100% + 6px);top:0;width:132px;padding:4px;z-index:3}body[data-screen="play"]:not(.abc-arena) .char.tla .pc-mc{display:none!important}body[data-screen="play"]:not(.abc-arena) .char.tla .pc-mn{font-size:10.5px!important;white-space:normal!important;overflow:visible!important;text-overflow:clip!important;-webkit-line-clamp:none!important;max-height:none!important}body[data-screen="play"]:not(.abc-arena) .row:has(.tl) .piles{margin-left:144px!important}
body[data-screen="play"]:not(.abc-arena) .bench:has(.tl){display:grid!important;grid-template-columns:108px 108px!important;gap:7px!important;width:224px!important;align-content:center;flex:none!important}
@media(max-height:520px){body[data-screen="play"]:not(.abc-arena) .bench:has(.tl){grid-template-columns:92px 92px!important;gap:6px!important;width:190px!important}body[data-screen="play"]:not(.abc-arena) .bench-mini.tl{width:92px!important;height:86px!important}body[data-screen="play"]:not(.abc-arena) .char.tla{height:178px!important;min-height:178px!important}}
@media(prefers-reduced-motion:reduce){.tl-b u{transition:none}}
.tl-s.xl b{font-size:8.6cqw;gap:.4cqw}.tl-s.xl .tl-i{width:5cqw;height:5cqw}'''

TAG='[fix_board_tiles]'; MA='/* fix_achievements */ /* ----'; MT='/* fix_board_tiles */ /* ----'; SRC=os.path.join('src','game.src.html'); AT='function menuScreen(){\n'; CAT='</style>\n</head>'
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if MT in s: die('Already applied -- nothing to do.')
if '/* fix_ultra_booster */ /* ----' not in s: die('ERROR: run fix_ultra_booster.py first. Nothing written.')
ach=MA not in s
for l,a in [('JS insertion point',AT),('CSS insertion point',CAT)]+([('Min hand slider','data-set="handMin"')] if ach else []):
    if s.count(a)!=1: die('ERROR: %s found %d times (expected 1). Nothing written.'%(l,s.count(a)))
need=['charTile','benchTiles','fxHpTrails','statusKeys','actBaseOk','actStageId','abcShortName','attackCostFor','blockCostFor','ucIs']
if ach: need+=['abcChEv','abcChKO','chScreen','abcChClaimable','abcChCard','abcEpGuide','scrimVShop','scrimCurrencyStrip','settingsRows','render','handleScrim','ulRow','ulS','jbList','jbWin','jbBooks','inkIcon','inkText','ptBanner','abcEpReal','setProgress']
for fn in need:
    if len(re.findall(r'(?<![\w.])function %s\('%fn,s))!=1: die('ERROR: %s() not found exactly once. Nothing written.'%fn)
for t in ('<div class="pc-moves">','abc-duo-c','window.STATUS_HELP={'):
    if t not in s: die('ERROR: %s not found; an earlier board patch is missing. Nothing written.'%t)
if s.index('/* fix_ultra_booster */ /* ----')>s.index(AT): die('ERROR: unexpected order of patches. Nothing written.')
js=(A_JS+'\n' if ach else '')+T_JS+'\n'; css=(A_CSS+'\n' if ach else '')+T_CSS+'\n'
new=s.replace(AT,js+AT,1).replace(CAT,css+CAT,1)
if new.count(MT)!=1 or new.count(MA)!=1 or len(new)!=len(s)+len(js)+len(css): die('ERROR: post-check failed. Nothing written.')
bak=SRC+'.bak_tiles_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print(TAG+' Applied: '+('achievements, Shop and board tiles.' if ach else 'board tiles (achievements were already in).')+' Backup: '+bak); print(TAG+' Next: python3 build.py')
