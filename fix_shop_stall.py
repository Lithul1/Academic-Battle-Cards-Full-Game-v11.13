#!/usr/bin/env python3
"""fix_shop_stall.py -- the Shop becomes Professor J. Scroll's bookstall.

Run from the repo root:   python3 fix_shop_stall.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak file this writes.
Needs:                    fix_book_fair_keeper.py, fix_ink_tome.py and fix_pack_types.py first (and what those need).
                          fix_book_fair_sounds.py is optional: with it, purchases have sound.

WHAT IT DOES
  * The Shop page is the stall. Packs hang on the wall, expansions and Standing Orders are on the front. A tap opens a ticket with an x.
  * Packs can be opened now or saved for later. Saved packs wait with the earned ones, in the save and in Transcript Codes.
  * The Packs number is a button: how many packs are waiting. It opens a list where each can be opened.
  * Two new purchase bits, in turn with the toss: the ink bubble, and Edgar's delivery. A tap skips them.
  * Prices, odds, the 20th-pack bonus and the Book Fair do not change. No new pictures.

HOW IT EDITS
  One JS block and one CSS block are added. Six short pieces of the keeper's drawing code are made adjustable, with the same values as before.
"""
import os, sys, re, shutil, datetime
JS=r'''/* fix_shop_stall */ /* ---- the Shop is Professor J. Scroll's bookstall ----
   Same packs, prices, odds and commands as before; only where they stand is new. Standard and art style packs hang on the wall, expansions and
   Standing Orders are on the front, and a tap opens a ticket under the stall. It uses the Book Fair's pictures, canvas and sounds (BK), one
   stall at a time, and the front is the painting's own planks repeated, so there is no new art.
   Packs can be saved: they wait in META.earned.packs beside the earned ones, with the set they were bought for. Cards are rolled on opening.
   META.packs (all packs ever opened) still counts as before, because the 20th-pack bonus reads it; the number in the Shop is packs waiting.
   Between his bits nothing is drawn, and nothing runs while he is off screen. */
const JB={ on:false, sel:null, talk:false, line:'', win:false, pick:{}, then:null, tm:0, nap:0, turn:0, show:0, seen:true, io:null, fx:null, fxOn:false, pack:null, from:[500,400] };
const JB_VIEW={ wide:[180,150,1210,548], phone:[392,262,772,436] }, JB_REST=14000, JB_SHOW=['bubble','edgar','purchase'], JB_AT={ bubble:2350, edgar:2300, purchase:1700 };
const JB_SAY={
  enter:['Ah, a customer. I was beginning to think literacy had gone extinct.','Welcome back. Mind the packs. They\u2019re shrink-wrapped, not dead.'],
  lecture:['Intellect Points only. I don\u2019t take essays in exchange.','Never judge a pack by its wrapper. I designed the wrapper.','Gold costs more because it is shinier. That is economics.'],
  rummage:['One moment. I filed that under \u201cProbably Not Haunted.\u201d','Where did I put it? Last indexed in the Dark Ages.'],
  purchase:['Excellent choice. Catch!','Ah, commerce. The most ancient dark art.','It\u2019s yours now, along with its unfortunate footnotes.'],
  bubble:['Observe. Packaging that pops.','One pack, lightly inked.'],
  edgar:['Edgar handles deliveries. And tips. He keeps the tips.','Special delivery! Kindly count your fingers.'],
  save:['Behind the counter it goes. Right next to the skull.','I\u2019ll hold it. The storage fee is one compliment.'],
  broke:['Credit? A fascinating work of fiction.','Not enough Intellect. Go win an argument with a book.','Come back when your purse is more academically gifted.'],
  full:['You\u2019ve saved enough to finish that set. Open a few first.'],
  caw:['That\u2019s my accountant. Ignore him.','Silence, Edgar! This is a respectable establishment.'] };
BK_T.bubble=2750; BK_T.edgar=3000;
if(typeof BKS_CUE!=='undefined'){ BKS_CUE.bubble=[[0,'coin'],[1850,'pop',1]]; BKS_CUE.edgar=[[0,'coin'],[150,'caw',1]]; }

/* ---------- what is for sale ---------- */
const JB_LINE={ bronze:'3 common, 2 uncommon', silver:'45% chance of a First Edition', gold:'2 First Editions guaranteed' };
function jbBooks(){ return packSets().filter(function(s){ return !window.PACK_TIERS[s.id]; }); }
function jbBook(){ const L=jbBooks(); return L.find(function(s){ return s.id===APP.shopSet; })||L[0]; }
const jbShut=function(s){ return !!s.deck&&!deckUnlocked(s.id); }, jbStd=function(k){ return PT_STD.indexOf(k)>=0; }, jbStyles=function(){ return Object.keys(ABC_STYLES).filter(function(k){ return window.PACK_TIERS['sty_'+k]; }).map(function(k){ return 'sty_'+k; }); };
const jbSet=function(k){ return jbStd(k)?jbBook().id:k; }, jbCost=function(k){ return window.PACK_TIERS[k].cost; }, jbName=function(k){ const n=window.PACK_TIERS[k].name; return /pack$/i.test(n)?n:n+' pack'; };
/* how many cards a tier can still give from a set, less what the packs already saved for that set will take */
function jbLeft(set,tier){ const p=setPool(set), T=window.PACK_TIERS[tier]; return T.reach.reduce(function(n,r){ return n+(p[r]||[]).reduce(function(m,o){ return m+(o.k==='bm'?Math.max(0,window.BM_MAX_COPIES-bmOwned(o.id)):hasCard(o)?0:1); },0); },0); }
function jbRoom(set,tier){ return jbLeft(set,tier)-abcEpList().filter(function(p){ return p.s===set; }).reduce(function(n,p){ return n+window.PACK_TIERS[p.t].slots.length; },0)>0; }
const jbArt=function(k){ return abcLibPic('pack:'+k,ABC_BP[k].pack); }, jbX=function(cmd){ return '<button type="button" class="jb-x" data-scrim="'+cmd+'" aria-label="Close">\u00d7</button>'; };

/* ---------- the page ---------- */
function jbWare(k){ const lk=PT_X[k]&&!ptOpen(k), done=!lk&&!(jbStd(k)&&jbShut(jbBook()))&&!abcLibLeft(jbSet(k),k), tag=lk?'Locked':done?'Done':jbCost(k); return '<button type="button" class="jb-i'+(lk?' lk':'')+'" data-scrim="jb:sel:'+k+'" data-pt="'+k+'" aria-pressed="'+(JB.sel===k)+'" aria-label="'+jbName(k)+', '+(lk?'locked':done?'complete':tag+' IP')+'">'+jbArt(k)+'<span>'+tag+'</span></button>'; }
function jbRow(L,t){ return '<div class="jb-r">'+(t?'<h3>'+t+'</h3>':'')+'<div>'+L.map(jbWare).join('')+'</div></div>'; }
function jbOrder(id){ const p=SCRIM_PERKS[id], have=(META.perks||[]).indexOf(id)>=0, on=perkOn(id), lk=p.tenured&&!tenuredUnlocked(); return '<button type="button" class="jb-k'+(have&&!lk?'':' no')+(on?' on':'')+'" data-scrim="jb:sel:o_'+id+'" aria-pressed="'+(JB.sel==='o_'+id)+'" aria-label="Standing Order: '+(have?p.name+(on?', equipped':''):'not found yet')+'">'+inkText(p.ic)+'</button>'; }
function jbTicket(){
  const k=JB.sel; if(!k) return ''; const X=jbX('jb:close'), ip=META.ip||0;
  if(k.indexOf('o_')===0){ const id=k.slice(2), p=SCRIM_PERKS[id]; if(!p) return ''; const have=(META.perks||[]).indexOf(id)>=0, on=perkOn(id), lk=p.tenured&&!tenuredUnlocked();
    return '<i class="jb-ic">'+inkText(p.ic)+'</i><div class="jb-tx"><b>'+p.name+(p.tenured?' <em>Honors</em>':'')+'</b><small>'+p.text+(have?lk?' Graduate an Honors I run to equip it.':'':' Not found yet. It turns up in Faculty Lounge packs.')+'</small></div>'+X+(have&&!lk?'<div class="jb-go"><button type="button" class="jb-b'+(on?' alt':'')+'" data-scrim="perk:'+id+'">'+(on?'Unequip':'Equip')+'<small>'+(META.loadout||[]).length+' of '+perkSlots()+' in use</small></button></div>':''); }
  if(!window.PACK_TIERS[k]||!ABC_BP[k]) return '';
  const std=jbStd(k), bk=std&&jbBook(), set=jbSet(k), lk=PT_X[k]&&!ptOpen(k), shut=std&&jbShut(bk); let line, books='', go;
  const two=function(){ if(!abcLibLeft(set,k)) return '<p class="jb-full">Complete. This pack has nothing new for you.</p>'; const c=jbCost(k), dim=ip<c?' dim':''; return '<button type="button" class="jb-b'+dim+'" data-scrim="jb:buy">Open now<small>'+c+' IP</small></button><button type="button" class="jb-b alt'+(dim||(jbRoom(set,k)?'':' dim'))+'" data-scrim="jb:save">Save for later<small>'+c+' IP</small></button>'; };
  if(std){ line=JB_LINE[k]; books='<div class="jb-bk" role="group" aria-label="Which book">'+jbBooks().map(function(s){ const p=setProgress(s.id); return '<button type="button" data-scrim="jb:book:'+s.id+'" data-pt="'+s.id+'" aria-pressed="'+(s.id===bk.id)+'">'+s.name+'<small>'+(jbShut(s)?'Locked':p.got+' of '+p.total)+'</small></button>'; }).join('')+'</div>';
    go=shut?'<button type="button" class="jb-b'+(ip<window.DECK_LICENSE?' dim':'')+'" data-scrim="jb:license">Unlock '+bk.name+'<small>Deck License, '+window.DECK_LICENSE+' IP</small></button>':two(); if(shut) line='A license adds 6 characters, half the trivia and a First Edition.'; }
  else { const p=setProgress(k); if(lk){ line=ptDone(k)+' of 3 steps done. Finish them to unlock its packs.'; go='<button type="button" class="jb-b" data-scrim="lb:open:'+k+'">See the steps</button>'; }
    else { line=(PT_X[k]?'New playable cards. ':'New looks for '+setName(ABC_STYLES[k.slice(4)].book)+'. ')+p.got+' of '+p.total+' found.'; go=two(); } }
  return jbArt(k)+'<div class="jb-tx"><b>'+jbName(k)+'</b><small>'+line+'</small></div>'+X+books+'<div class="jb-go">'+go+'</div>'; }
function jbShop(){ collInit(); try{ if(JB.sel&&!jbTicket()) JB.sel=null; }catch(e){ JB.sel=null; } const t=jbTicket(), n=(META.loadout||[]).length;
  return '<div class="scrim-title sm vault-tabtitle shop-head">\ud83c\udfdb Shop '+scrimCurrencyStrip()+'</div><div class="jb'+(t?' tk':'')+(JB.talk?' talk':'')+'"><div class="jb-t" data-jb-stall><div class="jb-w">'+jbRow(PT_STD)+jbRow(jbStyles())+'</div></div><div class="jb-f">'+jbRow(Object.keys(PT_X),'Expansion packs')
    +'<div class="jb-r jb-o"><h3>Standing Orders <small>'+n+' of '+perkSlots()+'</small></h3><div>'+Object.keys(SCRIM_PERKS).map(jbOrder).join('')+'</div></div></div><div class="jb-s"><div class="jb-tk">'+t+'</div><b>Professor J. Scroll</b><p class="jb-say" aria-live="polite">'+(JB.line||JB_SAY.enter[0])+'</p></div></div><p class="jb-n">Every 20th pack has a 50% chance of a bonus 100 IP. Packs never give you a card you already have, except extra Bookmark copies.</p>'; }
/* a tap on a ware changes only the ticket, so the page is not drawn again */
function jbPaint(){ const r=document.querySelector('.jb'); if(!r) return; const t=r.querySelector('.jb-tk'); t.innerHTML=jbTicket(); r.classList.toggle('tk',!!JB.sel); r.classList.toggle('talk',JB.talk); r.querySelectorAll('.jb-i,.jb-k').forEach(function(b){ b.setAttribute('aria-pressed',b.getAttribute('data-scrim')==='jb:sel:'+JB.sel); }); jbPics(t); }
function jbPics(e){ e.querySelectorAll('img[data-lbi]').forEach(function(m){ const u=LB_SRC[m.getAttribute('data-lbi')]; if(u) abcBlobQueue(u,function(v){ m.src=v; }); }); }

/* ---------- packs waiting to be opened ---------- */
const jbCan=function(){ return jbBooks().filter(function(s){ if(jbShut(s)) return false; const p=setProgress(s.id); return p.got<p.total; }); };
const jbFull=function(s){ const p=setProgress(s); return p.got>=p.total; };
function jbList(){ const G=[], L=abcEpReal(function(){ collInit(); return abcEpList().map(function(p){ return {p:p,free:!p.s||jbFull(p.s)}; }); }), can=abcEpReal(jbCan);
  L.forEach(function(x){ const q=[x.p.t,x.p.s||'',x.p.w].join('|'), g=G.find(function(y){ return y.q===q; }); if(g) g.n++; else G.push({q:q,n:1,p:x.p,free:x.free}); });
  if(!L.length){ const T=function(k){ return window.PACK_TIERS[ABC_EP_TIER[k]].name; }; return '<h2>No packs waiting</h2><p>Save one from the Shop, or earn them free:</p><ul><li><b>'+T('deck')+'</b>Your first win with each deck</li><li><b>'+T('boss')+'</b>The first time you beat each Scrimmage boss</li><li><b>'+T('streak')+'</b>Every '+ABC_EP_DAYS+'-day challenge streak</li></ul>'; }
  return '<h2>Packs to open</h2>'+G.map(function(g){ const p=g.p, own=p.s&&!g.free, bk=own&&jbStd(p.t)&&jbBooks().find(function(s){ return s.id===p.s; }), now=JB.pick[p.id]||(can.find(function(s){ return s.id===APP.shopSet; })||can[0]||{}).id;
    return '<div class="jb-p">'+jbArt(p.t)+'<div><b>'+jbName(p.t)+(g.n>1?' <em>\u00d7'+g.n+'</em>':'')+'</b><small>'+abcPfEsc(String(p.w||'').replace(/ Opens from [^.]*\.$/,''))+(bk?' '+bk.name+'.':'')+(p.s&&g.free?' That set is complete.':'')+'</small>'+(g.free&&can.length?'<label>From <select data-jb-pick="'+p.id+'">'+can.map(function(s){ return '<option value="'+s.id+'"'+(s.id===now?' selected':'')+'>'+s.name+'</option>'; }).join('')+'</select></label>':'')+'</div><button type="button" class="jb-b" data-scrim="jb:open:'+p.id+'" aria-label="Open '+jbName(p.t)+'">Open</button></div>'; }).join(''); }
function jbOver(){ return document.getElementById('abcBooster')||document.getElementById('packOverlay'); }
function jbWin(){ if(!JB.win) return; let w=document.getElementById('jbWin'); const first=!w; if(first){ w=document.createElement('div'); w.id='jbWin'; w.innerHTML='<div role="dialog" aria-modal="true" aria-label="Packs to open" tabindex="-1"></div>'; document.body.appendChild(w); }
  w.hidden=!!jbOver(); const d=w.firstChild, y=d.scrollTop; d.innerHTML=jbX('jb:shut')+jbList(); d.scrollTop=y; jbPics(d); if(!w.hidden) d.focus({preventScroll:true}); }
function jbWinEnd(){ JB.win=false; JB.pick={}; const w=document.getElementById('jbWin'); if(w) w.remove(); const c=document.querySelector('.jb-chip'); if(c) c.focus({preventScroll:true}); }

/* ---------- the stall itself ---------- */
function jbMount(){ const h=document.querySelector('[data-jb-stall]');
  if(!h){ if(JB.on) bkEnd(); return; }
  const v=window.matchMedia('(max-width:640px)').matches?'phone':'wide'; if(BK.el&&(!JB.on||JB.v!==v)) bkEnd();
  if(BK.el){ h.insertBefore(BK.el,h.firstChild); if(BK.act||BK.bub.length) bkGo(); return; }
  const e=document.createElement('div'); e.className='jb-cv'; e.innerHTML='<canvas role="img" aria-label="Professor J. Scroll, an old parchment scroll with a white beard, at his bookstall. Tap him for a remark."></canvas><canvas class="jb-fx" aria-hidden="true"></canvas><p hidden></p>';
  h.insertBefore(e,h.firstChild); JB.on=true; JB.v=v; JB.seen=true; BK.el=e; BK.cv=e.firstChild; JB.fx=e.children[1]; BK.view=JB_VIEW[v]; BK.wide=v==='wide'; BK.dx=88; BK.z=.79; BK.on=true; BK.clock=0; BK.next=1e12; BK.emit=300; BK.act=null;
  const w=BK.cv.clientWidth||300, V=BK.view; BK.cv.width=Math.min(V[2],Math.round(w*Math.min(2,window.devicePixelRatio||1))); BK.cv.height=Math.round(BK.cv.width*V[3]/V[2]); BK.cx=BK.cv.getContext('2d');
  BK.cv.onclick=function(ev){ if(JB.then) return; const q=BK.cv.getBoundingClientRect(); bkPlay((ev.clientX-q.left)/q.width>.76?'caw':['lecture','rummage'][(BK.n.tap=(BK.n.tap||0)+1)%2],{live:true}); };
  if(typeof IntersectionObserver!=='undefined'){ JB.io=new IntersectionObserver(function(x){ JB.seen=x[x.length-1].isIntersecting; if(JB.seen) bkGo(); }); JB.io.observe(e); }
  bkLoad().then(function(){ if(BK.el!==e) return; jbPlanks(); bkDraw(0); if(!BK.act) bkPlay('enter'); }).catch(function(x){ console.warn('Shop stall:',x); BK.load=null; if(BK.el===e) bkEnd(); }); }
/* the painting stops under the counter; its planks are cut out once and repeated down the front */
function jbPlanks(){ if(JB.wood) return; JB.wood=1; try{ const c=document.createElement('canvas'); c.width=890; c.height=44; c.getContext('2d').drawImage(BK.im.bg,130,553,890,44,0,0,890,44); document.documentElement.style.setProperty('--jb-wood','url('+c.toDataURL('image/jpeg',.82)+')'); }catch(e){} }
function jbGag(){ JB.nap=0; if(!JB.on||!BK.on||BK.act||JB.then||!JB.seen||document.hidden||jbOver()||JB.win||bkCalm()){ if(JB.on&&JB.seen) jbNap(); return; } bkPlay(['lecture','rummage','caw'][JB.turn++%3],{idle:true}); }
function jbNap(){ clearTimeout(JB.nap); JB.nap=setTimeout(jbGag,JB_REST); }

/* ---------- two bits made from drawings he already has ---------- */
{ const pose=bkPose; bkPose=function(a,t,k){
    if(a==='bubble'){ const p=pose('',t,k); if(t<900){ p.sy=1+.03*Math.sin(t/900*Math.PI); p.r=.03*Math.sin(t/900*Math.PI); } else if(t>1800) p.k='toss'; return p; }
    if(a==='edgar'){ const p=pose('',t,k); if(t<1000||t>1900) p.k='lecture'; if(t>1900) p.y-=8*Math.sin(bkP(t,1900,2500)*Math.PI); return p; }
    return pose.apply(this,arguments); }; }
const jbMix=function(a,b,u){ return a+(b-a)*u; };
function jbPack(c,x,y,h,r,al){ const i=JB.pack; if(!i||!i.naturalWidth||al<=0) return; const w=h*i.naturalWidth/i.naturalHeight; c.save(); c.globalAlpha=al; c.translate(x,y); c.rotate(r); c.drawImage(i,-w/2,-h/2,w,h); c.restore(); }
/* the pack comes toward you and off the bottom of the stall */
function jbDrop(c,x,y,h,t){ const u=t/620; if(u<0||u>1) return; jbPack(c,x+24*u,y+300*u*u-50*Math.sin(u*Math.PI),h*(1+1.1*u),.25*u,Math.min(1,(1-u)*5)); }
/* he blows an ink bubble, the pack drifts into it, and it pops */
function jbBubble(c,t){ const px=936, py=520, ex=790, ey=425, F=JB.from;
  if(t<1850){ const g=bkS(bkP(t,120,900)), u=bkS(bkP(t,950,1750)), x=jbMix(px+g*34,ex,u), y=jbMix(py-g*52,ey,u)-14*Math.sin(u*9), r=8+g*66, i=bkS(bkP(t,420,950));
    bkBubble(c,{x:x,y:y,r:r,t:900+t,life:1e9,s:1,g:''}); if(t>420) jbPack(c,jbMix(F[0],x,i),jbMix(F[1],y,i)-60*Math.sin(i*Math.PI),jbMix(130,94,i),.12*Math.sin(t/170),1);
    if(i===1){ c.save(); c.strokeStyle='rgba(205,215,255,.9)'; c.lineCap='round'; c.lineWidth=8; c.beginPath(); c.arc(x,y,r*.78,3.5,4.4); c.stroke(); c.fillStyle='rgba(70,78,170,.28)'; c.beginPath(); c.arc(x,y,r-2,0,6.283); c.fill(); c.restore(); } }
  else { if(t<2090) bkBubble(c,{x:ex,y:ey,r:74,t:t-850,life:1000,s:1,g:''}); jbDrop(c,ex,ey,94,t-1850); } }
/* Edgar takes the pack off the wall, drops it to you and goes back to his books */
function jbBird(c,x,y,size,flip,t,k){ y=Math.max(y,BK.view[1]+size*.52); const r=BK_PROP[k||'flap'], z=size/r[3], b=k?1:.93+.13*Math.sin(t/38); c.save(); c.translate(x,y); c.scale(flip?-z:z,z*b); c.drawImage(BK.im.prop,r[0]/2,r[1]/2,r[2]/2,r[3]/2,-r[2]/2,-r[3]/2,r[2],r[3]); c.restore(); return y; }
function jbEdgar(c,t){ const hx=1112, hy=443, fx=JB.from[0], fy=JB.from[1]-92, dx=735, dy=372, S=146; let u;
  if(t<200){ jbBird(c,hx,hy,134,false,t,'caw'); return; }
  if(t<950){ u=bkS(bkP(t,200,950)); jbBird(c,jbMix(hx,fx,u),jbMix(hy,fy,u)-70*Math.sin(u*Math.PI),S,false,t); return; }
  if(t<1750){ u=bkS(bkP(t,1050,1750)); const x=jbMix(fx,dx,u), y=Math.max(jbMix(fy,dy,u)-26*Math.sin(u*Math.PI),BK.view[1]+S*.52); jbPack(c,x+6,y+96,130,.1*Math.sin(t/120),1); jbBird(c,x,y,S,true,t); return; }
  jbDrop(c,dx+6,dy+96,130,t-1750);
  if(t<2650){ u=bkS(bkP(t,1850,2650)); jbBird(c,jbMix(dx,hx,u),jbMix(dy,hy,u)-55*Math.sin(u*Math.PI),S,u<.9,t); } else jbBird(c,hx,hy,BK_PROP.raven[3]*.36,false,t,'raven'); }

/* ---------- hooks ---------- */
{ const say=bkSay, draw=bkDraw, loop=bkLoop, end=bkEnd, fairMount=bkMount, bubbles=bkBubbles, strip=scrimCurrencyStrip, after=scrimAfterRender, close=packClose, scrim=handleScrim;
  /* his own lines here: this shop takes Intellect Points, not Late Fees */
  bkSay=function(k,live){ if(!JB.on) return say.apply(this,arguments); const a=JB_SAY[k]||BK_SAY[k]; if(!a) return; const n='jb_'+k, i=BK.n[n]||0; BK.n[n]=i+1; JB.line=a[i%a.length]; const p=document.querySelector('.jb-say'); if(p){ p.setAttribute('aria-live',live?'polite':'off'); p.textContent=JB.line; } };
  bkBubbles=function(){ if(JB.on){ if(!BK.act) BK.emit=1e9; else if(BK.emit>1e6) BK.emit=200; } return bubbles.apply(this,arguments); };
  /* the two bits are painted on a clear sheet above the packs, only while they play */
  bkDraw=function(){ BK.fly=JB.on&&BK.act==='edgar'&&!bkCalm(); const r=draw.apply(this,arguments); if(!JB.on||!JB.fx||!BK.im) return r; const f=JB.fx, on=!bkCalm()&&(BK.act==='bubble'||BK.act==='edgar'); if(!on&&!JB.fxOn) return r;
    if(f.width!==BK.cv.width||f.height!==BK.cv.height){ f.width=BK.cv.width; f.height=BK.cv.height; } const c=f.getContext('2d'), V=BK.view, k=f.width/V[2]; c.setTransform(1,0,0,1,0,0); c.clearRect(0,0,f.width,f.height); JB.fxOn=on; if(on){ c.setTransform(k,0,0,k,-V[0]*k,-V[1]*k); (BK.act==='bubble'?jbBubble:jbEdgar)(c,BK.t); } return r; };
  bkLoop=function(now){ if(!JB.on) return loop.apply(this,arguments); BK.raf=0; if(!BK.on) return; if(!BK.el.isConnected){ bkEnd(); return; } if(!JB.seen||document.hidden){ BK.last=0; return; }
    const dt=BK.last?Math.min(90,now-BK.last):0; BK.last=now; BK.clock+=dt; BK.t+=dt; if(BK.act&&BK.t>=BK_T[BK.act]) BK.act=null;
    if(bkCalm()){ bkDraw(0); BK.last=0; return; }
    if(!BK.act&&!BK.bub.length){ bkDraw(16); BK.last=0; jbNap(); return; }   /* at rest: nothing more is drawn until the next bit */
    BK.paint+=dt; if(BK.paint>=40){ bkDraw(BK.paint); BK.paint=0; } BK.raf=requestAnimationFrame(bkLoop); };
  bkEnd=function(){ const r=end.apply(this,arguments); if(JB.on){ clearTimeout(JB.nap); clearTimeout(JB.tm); if(JB.io) JB.io.disconnect(); JB.on=false; JB.io=JB.fx=JB.then=JB.pack=null; JB.fxOn=false; JB.line=''; BK.view=null; BK.dx=0; BK.z=0; BK.fly=false; } return r; };
  bkMount=function(){ if(JB.on) bkEnd(); return fairMount.apply(this,arguments); };
  document.addEventListener('visibilitychange',function(){ if(JB.on&&!document.hidden) bkGo(); });
  let rz=0; window.addEventListener('resize',function(){ clearTimeout(rz); rz=setTimeout(function(){ if(JB.on) jbMount(); },200); });

  /* the counter is a button: packs waiting, not packs ever opened */
  scrimCurrencyStrip=function(){ const n=abcEpList().length; return strip.apply(this,arguments).replace(/<span class="cur-chip">\ud83d\udce6[^]*?<\/span>/,'').replace(/<\/span>$/,'<button type="button" class="cur-chip jb-chip'+(n?' has':'')+'" data-scrim="jb:packs" aria-label="'+n+(n===1?' pack':' packs')+' to open">\ud83d\udce6 Packs <b>'+n+'</b></button></span>'); };
  { const rows=abcEpRows; abcEpRows=function(){ return rows.apply(this,arguments).replace('Packs you earned','Packs to open'); }; }   /* Challenges: bought packs wait there too */
  scrimVShop=jbShop;
  scrimAfterRender=function(){ const r=after.apply(this,arguments); try{ jbMount(); if(JB.win) jbWin(); }catch(e){ console.warn('Shop stall:',e); } return r; };
  packClose=function(){ const r=close.apply(this,arguments); if(JB.win) setTimeout(function(){ try{ jbWin(); }catch(e){} },300); return r; };

  const finish=function(){ clearTimeout(JB.tm); const f=JB.then; JB.then=null; if(f) f(); };
  /* any tap while he is performing goes straight to the pack */
  window.addEventListener('click',function(e){ if(!JB.then) return; e.stopPropagation(); e.preventDefault(); finish(); },true);
  const short=function(){ JB.talk=true; jbPaint(); if(BK.on) bkPlay('broke',{live:true}); };
  const perform=function(a,k){ const b=document.querySelector('.jb-i[data-pt="'+k+'"]'), i=b&&b.querySelector('img'); if(b&&BK.cv){ const q=BK.cv.getBoundingClientRect(), r=b.getBoundingClientRect(), V=BK.view; JB.pack=i; JB.from=[V[0]+(r.left+r.width/2-q.left)/q.width*V[2],Math.min(V[1]+V[3]-40,V[1]+(r.top+r.height/2-q.top)/q.height*V[3])]; } bkPlay(a,{live:true}); };
  const may=function(k,set){ if(PT_X[k]&&!ptOpen(k)) return false; if(jbStd(k)&&jbShut(jbBook())) return false; return abcLibLeft(set,k); };
  function act(cmd){ const a=cmd.split(':'), op=a[1], v=a.slice(2).join(':'), k=JB.sel;
    if(op==='packs'){ JB.win=true; jbWin(); return; } if(op==='shut'){ jbWinEnd(); return; }
    if(op==='open'){ if(jbOver()) return; const p=abcEp().packs.find(function(x){ return x.id===+v; }); if(!p) return; const s=document.querySelector('[data-jb-pick="'+p.id+'"]'); if(s) p.s=s.value; abcEpOpen(p.id); jbWin(); return; }
    if(op==='sel'){ JB.sel=k===v?null:v; JB.talk=false; jbPaint(); return; } if(op==='close'){ JB.sel=null; JB.talk=false; jbPaint(); return; }
    if(op==='book'){ if(!jbBooks().some(function(s){ return s.id===v; })) return; APP.shopSet=v; render(); const b=document.querySelector('.jb-bk [data-pt="'+v+'"]'); if(b) b.focus({preventScroll:true}); return; }
    if(op==='license'){ if((META.ip||0)<window.DECK_LICENSE) return short(); licenseDeck(jbBook().id); if(BK.on) bkPlay('purchase',{live:true}); return; }
    if((op!=='buy'&&op!=='save')||!window.PACK_TIERS[k]||jbOver()) return; const set=jbSet(k), cost=jbCost(k); if(!may(k,set)) return; if((META.ip||0)<cost) return short();
    if(op==='save'){ if(!jbRoom(set,k)){ JB.talk=true; jbPaint(); if(BK.on) bkSay('full',true); return; } const e=abcEp(); META.ip-=cost; e.packs.push({id:++e.n,t:k,w:'Bought in the Shop.',s:set}); metaSave(); JB.sel=null; JB.talk=false; render(); const c=document.querySelector('.jb-chip'); if(c) c.classList.add('bump'); if(BK.on) bkPlay('rummage',{say:'save',live:true}); return; }
    const go=function(){ if(JB.on&&APP.screen==='scrim') openTierPack(set,k); }; JB.sel=null; JB.talk=false; jbPaint();
    if(!BK.on||!BK.im||!JB.seen){ go(); return; } const n=JB_SHOW[JB.show++%JB_SHOW.length]; perform(n,k); JB.then=go; JB.tm=setTimeout(finish,bkCalm()?500:JB_AT[n]); }
  handleScrim=function(cmd){ const c=String(cmd); if(c.indexOf('jb:')===0){ act(c); return; }
    if(c.indexOf('lb:shop:')===0){ const id=c.slice(8); JB.talk=false; JB.sel=ABC_BP[id]&&window.PACK_TIERS[id]?id:'bronze'; } const r=scrim.apply(this,arguments); if(!JB.on) jbMount(); return r; };   /* coming from the Book Fair, its own stall is put away last */
  document.addEventListener('change',function(e){ const p=e.target&&e.target.getAttribute&&e.target.getAttribute('data-jb-pick'); if(p) JB.pick[p]=e.target.value; });
  document.addEventListener('click',function(e){ if(e.target&&e.target.id==='jbWin') jbWinEnd(); });
  document.addEventListener('keydown',function(e){ const w=JB.win&&!jbOver()&&document.getElementById('jbWin'); if(e.key==='Escape'){ if(w) jbWinEnd(); else if(JB.on&&JB.sel&&!jbOver()&&!JB.then){ JB.sel=null; JB.talk=false; jbPaint(); } }
    else if(e.key==='Tab'&&w){ const L=[].slice.call(w.querySelectorAll('button,select')), i=L.indexOf(document.activeElement); if(e.shiftKey?i<=0:i===L.length-1){ e.preventDefault(); L[e.shiftKey?L.length-1:0].focus(); } } }); }
if(typeof window!=='undefined') window.ABC_SHOP={ state:function(){ return { on:JB.on, view:JB.v, sel:JB.sel, act:BK.act, raf:!!BK.raf, wait:!!JB.then, win:JB.win, line:JB.line, seen:JB.seen }; }, play:function(k){ bkPlay(k); }, at:function(a,t,k){ if(BK.raf) cancelAnimationFrame(BK.raf); BK.raf=0; JB.pack=document.querySelector('.jb-i[data-pt="'+(k||'silver')+'"] img'); JB.from=[500,360]; BK.act=a; BK.t=t; bkDraw(16); }, left:jbLeft, room:jbRoom };'''
CSS=r'''/* fix_shop_stall */
.jb{--fell:'IM Fell English',Georgia,serif;position:relative;z-index:2;background:#1d2628;border:4px solid #1d130c;border-radius:6px 9px 5px 8px/8px 5px 9px 6px;font-family:var(--fell);text-align:left}.jb *{box-sizing:border-box}
.jb-t{position:relative;aspect-ratio:1210/548;background:#4a2f1c}.jb-cv canvas{display:block;width:100%;aspect-ratio:1210/548;cursor:pointer;touch-action:manipulation}.jb-cv .jb-fx{position:absolute;inset:0;height:100%;pointer-events:none;z-index:3}
.jb button,#jbWin button{font-family:var(--fell);cursor:pointer;letter-spacing:0;text-transform:none;touch-action:manipulation}.jb button:focus-visible{outline:3px solid #fff;outline-offset:2px}
.jb .jb-i{position:relative;padding:0;margin:0;background:none;border:0;box-shadow:none;display:block;min-width:0;transition:transform .15s}.jb-i img{display:block;width:100%;aspect-ratio:.58;object-fit:cover;filter:drop-shadow(2px 3px 0 #1d130c88)}.jb-i.lk img{filter:brightness(.68) saturate(.75)}
.jb-i span{position:absolute;left:50%;bottom:-5px;transform:translateX(-50%) rotate(-2deg);padding:0 6px;font-size:14px;line-height:19px;color:#2b1d12;background:#f6e6be;border:2px solid #1d130c;border-radius:3px 5px 4px 6px;white-space:nowrap}.jb-i.lk span{background:#4a3a2c;color:#f0dcae}
.jb-i[aria-pressed=true]{transform:translateY(-3px) rotate(-1.5deg);z-index:2}:is(.jb-i,.jb-k)[aria-pressed=true]{outline:3px solid #f3c35a!important;outline-offset:2px}.jb-i[aria-pressed=true]{border-radius:4px}@media(hover:hover){.jb-i:hover{transform:translateY(-3px) rotate(-1.5deg);z-index:2}}
.jb-w{position:absolute;left:18.6%;top:26%;width:22.6%;display:grid;gap:13px;z-index:1}.jb-w .jb-r>div{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;padding:0 3px;border-bottom:7px solid #6b4426;box-shadow:0 3px 0 #1d130c}.jb-w .jb-i img{aspect-ratio:.6}
.jb-f{margin:0 5%;padding:14px 16px 18px;background:#5b3440 var(--jb-wood,none) center top/100% auto repeat-y;border:solid #1d130c;border-width:0 4px;display:flex;flex-wrap:wrap;gap:14px 26px;justify-content:center}
body[data-screen="scrim"] .jb-f h3{margin:0 0 7px;width:max-content;padding:1px 11px;font:400 16px/1.35 var(--fell);letter-spacing:0;text-transform:none;color:#2b1d12;background:#e8cf9b;border:2px solid #1d130c;border-radius:3px 6px 4px 7px;transform:rotate(-.6deg)}.jb-f h3 small{font-size:14px;font-style:italic;margin-left:4px;color:#5a4630}
.jb-f .jb-r>div{display:flex;gap:11px;padding:7px 9px 0;background:#2a1712cc;border:3px solid #1d130c;border-bottom:9px solid #8a5a30}.jb-f .jb-i{width:76px}
.jb .jb-o>div{display:grid;grid-template-columns:repeat(3,48px);gap:7px;padding-bottom:7px}.jb .jb-k{position:relative;width:48px;height:48px;min-height:0;padding:7px;margin:0;background:#f3e7c6;border:2px solid #1d130c;border-radius:50%;box-shadow:none;font-size:24px;line-height:1}.jb-k .ik{width:100%;height:100%;margin:0;vertical-align:0}.jb-k.no{background:#cfc2a0}.jb-k.no .ik{opacity:.5}.jb .jb-k.on{background:#e9b94c;box-shadow:0 0 0 3px #f7dc93}
.jb-s{position:sticky;bottom:0;z-index:5;background:#1d2628;border-top:2px solid #b98d45;padding:9px 16px 11px;color:#f8e6c0}.jb-s>b{display:block;font:400 15px/1.3 'IM Fell English SC',var(--fell);color:#d8b066}body[data-screen="scrim"] .jb .jb-say{margin:0;font:italic 400 19px/1.3 var(--fell);color:#f8e6c0!important;min-height:1.3em;text-align:left}
.jb-tk:empty{display:none}.jb-tk{position:relative;display:grid;grid-template-columns:auto minmax(0,1fr);gap:6px 14px;align-items:center;margin-bottom:9px;padding:8px 12px;color:#2b1d12;background:#f3e4bf;border:2px solid #1d130c;border-radius:4px 7px 5px 8px}.jb-tk>img{width:46px;display:block}.jb-ic{font-size:36px;line-height:1}.jb-ic .ik{width:44px;height:44px;margin:0}.jb-tx{padding-right:36px}.jb-tx b{display:block;font-size:20px;font-weight:400;line-height:1.15}.jb-tx em{font-size:15px;color:#8a2520}.jb-tx small{display:block;font-size:16px;line-height:1.25;color:#5a4630}
.jb-bk{grid-column:1/-1;display:grid;grid-template-columns:repeat(4,1fr);gap:6px}.jb .jb-bk button{min-height:44px;margin:0;padding:2px 6px;font-size:16px;line-height:1.1;color:#2b1d12;background:#fbf3dd;border:2px solid #8a744c;border-radius:4px 7px 5px 6px;box-shadow:none}.jb-bk small{display:block;font-size:13.5px;color:#5a4630}.jb .jb-bk [aria-pressed=true]{background:#2b1d12;color:#f6e6be;border-color:#2b1d12}.jb-bk [aria-pressed=true] small{color:#d8b066}
.jb-go{grid-column:1/-1;display:flex;gap:8px;align-items:center}.jb-go .jb-b{flex:1}body[data-screen="scrim"] .jb-full{margin:0;font:italic 400 17px/1.3 var(--fell);color:#5a4630!important}
:is(.jb,#jbWin) .jb-b{min-height:48px;margin:0;padding:4px 14px;font-size:19px;line-height:1.1;color:#fff3d6;background:#8a2520;border:2.5px solid #1d130c;border-radius:4px 8px 5px 7px/7px 5px 8px 4px;box-shadow:none}.jb-b small{display:block;font-size:14px}:is(.jb,#jbWin) .jb-b.alt{background:#e9c46a;color:#2b1d12}:is(.jb,#jbWin) .jb-b.dim{background:#6d5a4a;color:#f0e2c4}
:is(.jb,#jbWin) .jb-x{position:absolute;top:0;right:0;width:46px;height:46px;min-height:0;margin:0;padding:0;border:0;background:none;box-shadow:none;color:#1d130c;font-size:34px;line-height:1;z-index:1}
body[data-screen="scrim"] .jb-n{position:relative;z-index:2;margin:12px 2px 0;font:400 16px/1.35 'IM Fell English',Georgia,serif;color:#5a4630}
/* the counter that opens your packs */
body[data-screen="scrim"] button.jb-chip{position:relative;cursor:pointer;color:#2b1d12;opacity:.65;touch-action:manipulation}.jb-chip::before{content:"";position:absolute;inset:-12px -6px}body[data-screen="scrim"] button.jb-chip.has{opacity:1;background:#e9b94c;border:2.5px solid #1d130c;border-image:none;border-radius:5px 9px 5px 10px/9px 5px 10px 5px;padding:4px 10px;box-shadow:0 0 0 4px #e9b94c77}.jb-chip:focus-visible{outline:3px solid #1d130c;outline-offset:4px}.jb-chip.bump{animation:jbBump .6s ease-out}@keyframes jbBump{30%{transform:scale(1.18) rotate(-3deg)}60%{transform:scale(.97)}}
/* packs waiting */
#jbWin{--fell:'IM Fell English',Georgia,serif;position:fixed;inset:0;z-index:9980;background:#120d0acc;display:grid;place-items:center;padding:14px}#jbWin[hidden]{display:none}#jbWin *{box-sizing:border-box}#jbWin>div{position:relative;width:min(520px,100%);max-height:86vh;overflow:auto;overscroll-behavior:contain;padding:16px 16px 18px;color:#2b1d12;background:#f1e4c3;border:4px solid #1d130c;border-radius:7px 12px 6px 11px/11px 7px 12px 6px;font:400 18px/1.35 var(--fell);text-align:left;outline:0}
#jbWin h2{margin:0 40px 12px 0;font:400 27px/1.1 var(--fell);color:#2b1d12}#jbWin p{margin:0 0 10px}#jbWin ul{margin:0;padding:0;list-style:none}#jbWin li{padding:9px 0;border-top:2px solid #cdb888}#jbWin li b{display:inline-block;min-width:66px;font-weight:400;color:#8a2520}#jbWin button:focus-visible,#jbWin select:focus-visible{outline:3px solid #1d130c;outline-offset:2px}
.jb-p{display:grid;grid-template-columns:44px minmax(0,1fr) auto;gap:12px;align-items:center;padding:10px 0;border-top:2px solid #cdb888}.jb-p img{width:44px;display:block}.jb-p b{display:block;font-weight:400;font-size:20px;line-height:1.15}.jb-p em{font-style:normal;color:#8a2520}.jb-p small{display:block;font-size:16px;color:#5a4630}.jb-p label{display:flex;flex-wrap:wrap;gap:2px 6px;align-items:center;font-size:16px}.jb-p select{font:400 16px/1.2 var(--fell);min-height:44px;max-width:100%;padding:0 6px;color:#2b1d12;background:#fbf3dd;border:2px solid #8a744c;border-radius:4px}
body:has(.jb) #audioCtl{bottom:auto;top:10px;left:auto;right:10px}
@media(max-width:640px){body:has(.jb) #audioCtl{position:absolute;top:calc(6px + env(safe-area-inset-top))}body[data-screen="scrim"] .scrim-wrap:has(.jb){padding-top:46px}.jb{margin:0 -8px}.jb-t,.jb-cv canvas{aspect-ratio:772/436}.jb-w{left:1.4%;top:9%;width:42%;gap:6px}.jb-w .jb-i img{aspect-ratio:.67}.jb-w .jb-r>div{gap:2px;padding:0;border-bottom-width:5px}.jb-w .jb-i span{font-size:13px;line-height:15px;padding:0 3px;bottom:-4px;border-width:1.5px}
.jb-f{margin:0;padding:11px 8px 14px;border:0;gap:12px}.jb-f .jb-r{width:100%}.jb-f .jb-r>div{justify-content:space-around;gap:8px}.jb-f .jb-i{width:66px}.jb .jb-o>div{grid-template-columns:repeat(6,44px);gap:2px;padding:6px 2px}.jb .jb-k{width:44px;height:44px}
.jb-s{padding:7px 11px calc(9px + env(safe-area-inset-bottom))}body[data-screen="scrim"] .jb .jb-say{font-size:17px;min-height:2.6em}.jb-tk{gap:6px 10px;padding:7px 9px}.jb-tk>img{width:36px}.jb-tx b{font-size:18px}.jb-tx small{font-size:15px}.jb-bk{grid-template-columns:1fr 1fr;gap:5px}.jb .jb-bk button{font-size:15px;padding:2px 3px}
.jb.tk .jb-s>b,.jb.tk:not(.talk) .jb-say{display:none}.jb.tk .jb-tk{margin-bottom:0}.jb.tk.talk .jb-tk{margin-bottom:6px}body[data-screen="scrim"] .jb.tk .jb-say{min-height:0}}
@media(prefers-reduced-motion:reduce){.jb .jb-i{transition:none}.jb-chip.bump{animation:none}}body.calm-fx .jb-chip.bump{animation:none}
'''
EDITS=[  # inside the keeper's own functions
 ('bkDraw view','const wide=BK.wide, V=wide?','const wide=BK.wide, V=BK.view||(wide?'),
 ('bkDraw view end','[180,150,1210,600]:[330,250,900,480], k=BK.cv.width/V[2]','[180,150,1210,600]:[330,250,900,480]), k=BK.cv.width/V[2]'),
 ('bkDraw place','bkPose(a,t,BK.clock), m=BK_MAN[p.k];','bkPose(a,t,BK.clock), z=BK.z||.9, m=(p.x+=BK.dx||0,BK_MAN[p.k]);'),
 ('bkDraw size','c.scale(.9*p.f,.9*p.sy)','c.scale(z*p.f,z*p.sy)'),
 ('bkDraw Edgar','const r=BK_PROP[e]; c.drawImage(im.prop','const r=BK_PROP[e]; if(!BK.fly) c.drawImage(im.prop'),
 ('bkBubbles size','const g=++BK.big%6===0, z=.9;','const g=++BK.big%6===0, z=BK.z||.9;'),
]
TAG='[fix_shop_stall]'; MARK='/* fix_shop_stall */'; SRC=os.path.join('src','game.src.html'); HEAD='</style>\n</head>'; AT='function menuScreen(){\n'
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if MARK in s: die('Already applied -- nothing to do.')
for m,w in (('/* fix_book_fair_keeper */','fix_book_fair_keeper.py'),('/* fix_ink_tome */','fix_ink_tome.py'),('function ptShop(){','fix_pack_types.py')):
    if m not in s: die('ERROR: run %s first. Nothing written.'%w)
for l,a in [('end of <head> styles',HEAD),('JS insertion point',AT)]+[(e[0],e[1]) for e in EDITS]:
    if s.count(a)!=1: die('ERROR: anchor "%s" found %d times (expected 1). Nothing written.'%(l,s.count(a)))
for a in ('window.ABC_FAIR={','window.ABC_INK={','window.ABC_PT={'):
    if a not in s or s.index(a)>s.index(AT): die('ERROR: %s sits after the insertion point. Nothing written.'%a)
for fn in ('scrimVShop','scrimCurrencyStrip','scrimAfterRender','packClose','openTierPack','licenseDeck','setProgress','packSets','bkPlay','bkLoop','bkMount','abcEpOpen','abcEpList','abcEpReal','abcLibLeft','abcLibPic','abcBlobQueue'):
    if len(re.findall(r'(?<![\w.])function %s\('%fn,s))!=1: die('ERROR: %s() not found exactly once. Nothing written.'%fn)
new=s
for l,a,b in EDITS: new=new.replace(a,b,1)
new=new.replace(HEAD,CSS+HEAD,1).replace(AT,JS+'\n'+AT,1)
if new.count(MARK)!=2: die('ERROR: post-check failed. Nothing written.')
bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print(TAG+' Applied.'); print(TAG+' Backup: '+bak); print(TAG+' Next: python3 build.py')
