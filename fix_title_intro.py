#!/usr/bin/env python3
"""fix_title_intro.py -- the title screen: a book opens, flips through the game's art to the title page, and turns
onto the menu.

Run from the repo root:   python3 fix_title_intro.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak this writes.
Needs:                    fix_menu_book.py (the book menu it hands over to).

WHAT IT DOES
  * On the first menu of a session, a closed red-leather book with the crest on its cover sits on the table.
    Tap: the cover swings open and the pages flip through plates of the game's own art -- character portraits
    from every deck, the Critical Lenses, the Bestiary bosses, the expansion boxes and booster packs, and the card
    back as frontispiece -- to the title page. Tap to begin: the title page turns and the real menu is already
    underneath, at the book's exact size and place.
  * Skip any time (Skip button, Esc); a tap while pages are flipping jumps to the title page. Page-flip sounds.
  * Once per session. Off with Reduce motion / Calm effects, or localStorage abc_intro = 'off'.
    ?intro=1 forces it (automated test browsers skip it unless forced).
"""
import os, sys, shutil, datetime
JS=r'''/* fix_title_intro */
/* fix_title_intro: the title screen. A closed book with the crest on its cover; tap, it opens and flips through
   plates of the game's own art (characters, Lenses, the Bestiary, the editions, the card back) to the title page;
   tap again and the last page turns onto the real menu, which is already in place underneath.
   Once per session. Skip any time (button, Esc, or the skip link). Off with Reduce motion / Calm effects, or with
   localStorage abc_intro = 'off'. ?intro=1 forces it (automated browsers skip it unless forced). */
const ABC_TI={ el:null, stage:0, timers:[], z:0 };
function abcTiWanted(){
  try{ if(typeof abcMbCalm==='function' && abcMbCalm()) return false; }catch(e){}
  try{ if(/[?&]intro=1\b/.test(location.search)) return true; }catch(e){}
  try{ if(localStorage.getItem('abc_intro')==='off') return false; }catch(e){}
  try{ if(sessionStorage.getItem('abc_intro_seen')) return false; }catch(e){}
  try{ if(navigator.webdriver) return false; }catch(e){}
  return true;
}
function abcTiEsc(s){ return String(s==null?'':s).replace(/[&<>"']/g,function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function abcTiImg(src,pos,cls){ return src?'<span class="ti-pic'+(cls?' '+cls:'')+'"><img alt="" src="'+src+'" style="object-position:'+(pos||'50% 25%')+'"></span>':'<span class="ti-pic ti-none'+(cls?' '+cls:'')+'"></span>'; }
/* the plates: everything comes from the game's own data and art */
function abcTiPlates(){
  const D=window.DATA||{}, C=D.characters||{}, nm=function(k){ try{ return setName(k); }catch(e){ return k; } };
  const port=function(k){ const c=(C[k]||[]).find(function(x){ return x.img; }); return c?{img:c.img,pos:c.imgpos,cap:(c.name||'').split(' ').slice(0,2).join(' '),sub:nm(k)}:null; };
  const decks=Object.keys(C).map(port).filter(Boolean);
  const grid=function(list,cls){ return '<div class="ti-grid '+(cls||'')+'">'+list.map(function(p){ return '<figure>'+abcTiImg(p.img,p.pos)+'<figcaption><b>'+abcTiEsc(p.cap)+'</b>'+(p.sub?'<i>'+abcTiEsc(p.sub)+'</i>':'')+'</figcaption></figure>'; }).join('')+'</div>'; };
  const head=function(k,t){ return '<div class="ti-head"><small>'+k+'</small><h3>'+t+'</h3><span class="ti-rule"></span></div>'; };
  const foot=function(n){ return '<div class="ti-folio">— '+n+' —</div>'; };
  const lens=(D.crits||[]).filter(function(c){ return c.img; }).slice(0,6).map(function(c){ return {img:c.img,pos:'50% 40%',cap:c.name}; });
  let boss=[]; try{ boss=Object.keys(window.ABC_BOSS_IMG||{}).slice(0,4).map(function(k){ const B=(typeof SCRIM_BOSSES!=='undefined')&&SCRIM_BOSSES[k]; return {img:window.ABC_BOSS_IMG[k],pos:(window.ABC_BOSS_IMGPOS||{})[k]||'50% 30%',cap:B?B.name:k,sub:B?B.sub:''}; }); }catch(e){}
  const E=window.EXPANSIONS||{}, eds=Object.keys(E).filter(function(k){ return E[k].box; }).slice(0,3).map(function(k){ return {img:E[k].box,pos:'50% 50%',cap:E[k].name||k}; });
  const P=window.PACK_ART||{}; if(P.silver) eds.push({img:P.silver,pos:'50% 50%',cap:'Silver booster'}); if(P.gold) eds.push({img:P.gold,pos:'50% 50%',cap:'Gold booster'});
  return [
    head('Plate I','Dramatis Personæ')+grid(decks.slice(0,6))+foot('ii'),
    head('Plate II','Dramatis Personæ, cont.')+grid(decks.slice(6,12))+foot('iii'),
    head('Plate III','The Critical Lenses')+grid(lens,'lens')+foot('iv'),
    head('Plate IV','A Bestiary of Mal-gorithms')+grid(boss,'boss')+foot('v'),
    head('Plate V','New Editions')+grid(eds.slice(0,5),'eds')+foot('vi'),
    (function(){ const F=window.ABC_SOL_FACES||{}, bk=Object.keys(window.ABC_BOSS_IMG||{});
      if(F.idle) return '<div class="ti-front">'+abcTiImg(F.idle,'50% 40%','card sol')+'<p>Frontispiece. <i>The Sensory Over-lord, who would rather you scrolled.</i></p></div>';
      if(bk.length) return '<div class="ti-front">'+abcTiImg(window.ABC_BOSS_IMG[bk[0]],'50% 30%','card')+'<p>Frontispiece.</p></div>';
      return '<div class="ti-front">'+abcTiImg(window.CARD_BACK||'','50% 50%','card')+'<p>Frontispiece. <i>The deck, as dealt.</i></p></div>'; })()
  ];
}
function abcTiTitle(){
  const crest=window.ABC_CREST||window.ABC_LOGO||'';
  return '<div class="ti-title">'+(crest?'<img class="ti-crest" alt="Academic Battle Cards" src="'+crest+'">':'<h1>Academic Battle Cards</h1>')
    +'<div class="ti-sub">A Literary Scrimmage</div><div class="ti-orn"><i></i><b></b><i></i></div>'
    +'<div class="ti-acts">In Three Acts &nbsp;·&nbsp; Play &nbsp;·&nbsp; Campaign &nbsp;·&nbsp; Study</div>'
    +'<div class="ti-press">Lakefront U Press</div>'
    +'<button type="button" class="ti-begin" data-ti="begin">Tap to begin <span>›</span></button></div>';
}
function abcTiRect(){
  const vw=window.innerWidth, vh=window.innerHeight, b=document.querySelector('.mb-book'), r=b&&b.getBoundingClientRect();
  if(r && r.width>=700){ return {x:r.left,y:r.top,w:r.width,h:Math.min(r.height,vh-r.top-8),two:true}; }
  const w=Math.min(420,vw-24), h=Math.min(Math.round(w*1.55),vh-90);
  return {x:Math.round((vw-w)/2),y:Math.max(12,Math.round((vh-h)/2)-10),w:w,h:h,two:false};
}
function abcTiFit(){   /* the menu settles its own size a frame or two after it renders: follow it */
  const o=ABC_TI.el; if(!o) return; const R=abcTiRect(), k=o.querySelector('.ti-book'); if(!k) return;
  if(!!R.two!==o.classList.contains('two')) return;
  k.style.left=Math.round(R.x)+'px'; k.style.top=Math.round(R.y)+'px'; k.style.width=Math.round(R.w)+'px'; k.style.height=Math.round(R.h)+'px';
  o.style.setProperty('--ti-s',((R.two?R.w/2:R.w)/487).toFixed(4));
}
function abcTiAt(ms,fn){ ABC_TI.timers.push(setTimeout(fn,ms)); }
function abcTiSnd(k,v){ try{ SFX.card(k,v); }catch(e){} }
function abcTiStart(){
  if(ABC_TI.el || typeof document==='undefined') return false;
  try{ sessionStorage.setItem('abc_intro_seen','1'); }catch(e){}
  const R=abcTiRect(), pw=R.two?R.w/2:R.w, s=pw/487;
  const plates=abcTiPlates();
  const o=document.createElement('div'); o.id='abcIntro'; o.className='ti'+(R.two?' two':' one'); o.setAttribute('role','dialog'); o.setAttribute('aria-label','Academic Battle Cards title');
  o.style.setProperty('--ti-s',s.toFixed(4));
  /* sheets on the right-hand side, top first: cover, three leaves of plates, the title leaf */
  const leaf=function(cls,front,back,z){ return '<div class="ti-leaf '+cls+'" style="z-index:'+z+'"><div class="ti-face f">'+front+'</div><div class="ti-face b">'+back+'</div><i class="ti-shade"></i></div>'; };
  const cover='<div class="ti-cover"><div class="ti-tool"><i class="c1"></i><i class="c2"></i><i class="c3"></i><i class="c4"></i></div>'
    +'<div class="ti-label">'+(window.ABC_CREST||window.ABC_LOGO?'<img alt="Academic Battle Cards" src="'+(window.ABC_CREST||window.ABC_LOGO)+'">':'<b>Academic Battle Cards</b>')+'</div>'
    +'<div class="ti-gilt">A LITERARY SCRIMMAGE</div><div class="ti-vol">VOL. XII</div></div>';
  const endpaper='<div class="ti-endpaper"><div class="ti-exlib"><small>Ex Libris</small><b>Academic Battle Cards</b><i>this book belongs to the reader</i></div></div>';
  o.innerHTML='<div class="ti-book" style="left:'+Math.round(R.x)+'px;top:'+Math.round(R.y)+'px;width:'+Math.round(R.w)+'px;height:'+Math.round(R.h)+'px">'
    +'<div class="ti-under">'+(R.two?'<div class="ti-page l blank"></div>':'')+'<div class="ti-page r blank"></div></div>'
    +leaf('title','<div class="ti-paper">'+abcTiTitle()+'</div>','<div class="ti-paper"></div>',10)
    +leaf('p3','<div class="ti-paper">'+plates[4]+'</div>','<div class="ti-paper">'+plates[5]+'</div>',11)
    +leaf('p2','<div class="ti-paper">'+plates[2]+'</div>','<div class="ti-paper">'+plates[3]+'</div>',12)
    +leaf('p1','<div class="ti-paper">'+plates[0]+'</div>','<div class="ti-paper">'+plates[1]+'</div>',13)
    +leaf('cv',cover,endpaper,14)
    +'<div class="ti-ribbon"></div></div>'
    +'<div class="ti-hint" aria-live="polite">Tap the book to open it</div>'
    +'<button type="button" class="ti-skip" data-ti="skip">Skip ›</button>';
  document.body.appendChild(o); ABC_TI.el=o; ABC_TI.stage=0; ABC_TI.z=0;
  document.body.classList.add('ti-on');
  o.addEventListener('click',abcTiClick);
  document.addEventListener('keydown',abcTiKey);
  requestAnimationFrame(function(){ abcTiFit(); o.classList.add('in'); });
  [120,400,1200,2000].forEach(function(ms){ setTimeout(abcTiFit,ms); });
  window.addEventListener('resize',abcTiFit);
  try{ const mb=document.querySelector('.mb-book'); if(mb && window.ResizeObserver){ ABC_TI.ro=new ResizeObserver(function(){ abcTiFit(); }); ABC_TI.ro.observe(mb); } }catch(e){}
  try{ if(document.fonts && document.fonts.ready) document.fonts.ready.then(function(){ requestAnimationFrame(abcTiFit); }); }catch(e){}
  return true;
}
function abcTiKey(e){ if(!ABC_TI.el) return; if(e.key==='Escape') abcTiEnd(true); else if(e.key==='Enter'||e.key===' '){ e.preventDefault(); abcTiAdvance(); } }
function abcTiClick(e){
  const t=e.target && e.target.closest && e.target.closest('[data-ti]');
  e.stopPropagation(); e.preventDefault();
  if(t && t.dataset.ti==='skip') return abcTiEnd(true);
  abcTiAdvance();
}
function abcTiAdvance(){
  const o=ABC_TI.el; if(!o) return;
  if(ABC_TI.stage===0){ ABC_TI.stage=1; abcTiOpen(); }
  else if(ABC_TI.stage===2){ ABC_TI.stage=3; abcTiTurnAway(); }
  else if(ABC_TI.stage===1){ abcTiTimersClear(); abcTiToTitle(true); }     /* tap while flipping: jump to the title page */
}
function abcTiTimersClear(){ ABC_TI.timers.forEach(clearTimeout); ABC_TI.timers=[]; }
function abcTiFlip(cls,delay){
  abcTiAt(delay,function(){ const L=ABC_TI.el&&ABC_TI.el.querySelector('.ti-leaf.'+cls); if(!L) return; L.style.zIndex=30+(++ABC_TI.z); L.classList.add('turn'); abcTiSnd('book_flip',cls==='cv'?0.5:0.35); });
}
function abcTiOpen(){
  const o=ABC_TI.el; o.classList.add('opening'); const h=o.querySelector('.ti-hint'); if(h) h.textContent='';
  abcTiSnd('card_shuffle',0.25);
  abcTiFlip('cv',120); abcTiFlip('p1',1250); abcTiFlip('p2',1800); abcTiFlip('p3',2350);
  abcTiAt(3150,function(){ abcTiToTitle(false); });
}
function abcTiToTitle(jump){
  const o=ABC_TI.el; if(!o) return;
  if(jump) ['cv','p1','p2','p3'].forEach(function(k){ const L=o.querySelector('.ti-leaf.'+k); if(L && !L.classList.contains('turn')){ L.style.zIndex=30+(++ABC_TI.z); L.classList.add('turn','now'); } });
  ABC_TI.stage=2; o.classList.add('titled');
  const h=o.querySelector('.ti-hint'); if(h) h.textContent='Tap to begin';
}
function abcTiTurnAway(){
  const o=ABC_TI.el; if(!o) return;
  o.classList.add('away');                         /* the table and the right page clear, so the real menu shows through */
  const L=o.querySelector('.ti-leaf.title'); if(L){ L.style.zIndex=30+(++ABC_TI.z); L.classList.add('turn'); } abcTiSnd('book_flip',0.6);
  abcTiAt(760,function(){ abcTiEnd(false); });
}
function abcTiEnd(skipped){
  const o=ABC_TI.el; if(!o) return; abcTiTimersClear();
  document.removeEventListener('keydown',abcTiKey); window.removeEventListener('resize',abcTiFit); try{ if(ABC_TI.ro) ABC_TI.ro.disconnect(); }catch(e){} ABC_TI.ro=null;
  o.classList.add('out'); ABC_TI.el=null; ABC_TI.stage=4;
  setTimeout(function(){ o.remove(); document.body.classList.remove('ti-on'); }, skipped?180:300);
}
const abcTiRenderBase=render;
render=function(){
  const r=abcTiRenderBase.apply(this,arguments);
  try{ if(!ABC_TI.el && ABC_TI.stage===0 && APP.screen==='menu' && document.body.getAttribute('data-menuscreen')==='menu' && abcTiWanted()) abcTiStart(); }catch(e){}
  return r;
};
if(typeof window!=='undefined') window.ABC_TIX={ state:ABC_TI, start:function(){ ABC_TI.stage=0; return abcTiStart(); }, end:abcTiEnd, advance:abcTiAdvance, wanted:abcTiWanted };
'''
CSS=r'''
/* fix_title_intro */
/* ===== title screen: a book opens and flips to the title page, then turns onto the menu ===== */
body.ti-on{overflow:hidden}
.ti{position:fixed;inset:0;z-index:9990;background-color:#2b2620;background-image:radial-gradient(ellipse 60% 55% at 50% 45%,rgba(255,214,150,.10),transparent 70%),radial-gradient(rgba(0,0,0,.22) 1px,transparent 1.4px);
  background-size:auto,6px 6px;transition:background-color .35s,opacity .3s;-webkit-user-select:none;user-select:none;cursor:pointer}
.ti.out{opacity:0;pointer-events:none}
.ti.away{background-color:transparent;background-image:none}
.ti-book{position:absolute;perspective:2400px;opacity:0;transform:translate(0,30px);transition:transform 1s cubic-bezier(.3,.7,.2,1),opacity .6s}
.ti.two .ti-book{transform:translate(-25%,30px)}
.ti.in .ti-book{opacity:1;transform:translate(0,0)}
.ti.two.in:not(.opening) .ti-book{transform:translate(-25%,0)}
.ti-under,.ti-leaf,.ti-face,.ti-paper,.ti-shade{position:absolute}
.ti-under{inset:0}
.ti-page{top:0;bottom:0;background:#f6eedb;position:absolute}
.ti.two .ti-page.l{left:0;width:50%;border-radius:6px 0 0 6px;box-shadow:inset -18px 0 22px -14px rgba(90,60,30,.35),-4px 4px 0 #d8c9a6,-6px 10px 24px rgba(0,0,0,.45);opacity:0;transition:opacity .25s .35s}
.ti.two .ti-page.r{left:50%;width:50%;border-radius:0 6px 6px 0;box-shadow:inset 18px 0 22px -14px rgba(90,60,30,.35),4px 4px 0 #d8c9a6,6px 10px 24px rgba(0,0,0,.45)}
.ti.one .ti-page.r{left:0;width:100%;border-radius:6px}
.ti.opening .ti-page.l{opacity:1}
.ti.away .ti-page.r{opacity:0;transition:opacity .2s}
/* leaves: hinged on the spine, two faces */
.ti-leaf{top:0;height:100%;transform-origin:0 50%;transform-style:preserve-3d;transition:transform 1.05s cubic-bezier(.45,.05,.25,1)}
.ti.two .ti-leaf{left:50%;width:50%}
.ti.one .ti-leaf{left:0;width:100%;transition:transform 1.05s cubic-bezier(.45,.05,.25,1),opacity .35s .6s}
.ti-leaf.turn{transform:rotateY(-180deg)}
.ti.one .ti-leaf.turn{opacity:0}
.ti-leaf.now{transition:none}
.ti-face{inset:0;-webkit-backface-visibility:hidden;backface-visibility:hidden;overflow:hidden}
.ti-face.b{transform:rotateY(180deg)}
.ti-shade{inset:0;pointer-events:none;-webkit-backface-visibility:hidden;backface-visibility:hidden;opacity:0;background:linear-gradient(90deg,rgba(40,25,10,.05),rgba(40,25,10,.45))}
.ti-leaf.turn:not(.now) .ti-shade{animation:tiShade 1.05s both}
@keyframes tiShade{0%{opacity:0}45%{opacity:1}55%,100%{opacity:0}}
.ti-paper{inset:0;background-color:#f6eedb;background-image:linear-gradient(90deg,rgba(120,90,50,.22),transparent 7%),radial-gradient(ellipse at 60% 40%,rgba(255,255,255,.35),transparent 70%);
  padding:calc(var(--ti-s)*30px) calc(var(--ti-s)*34px);box-sizing:border-box;color:#241f1b;font-family:var(--body,'Spectral',Georgia,serif);display:flex;flex-direction:column}
.ti-face.b .ti-paper{background-image:linear-gradient(270deg,rgba(120,90,50,.22),transparent 7%),radial-gradient(ellipse at 40% 40%,rgba(255,255,255,.35),transparent 70%)}
.ti.two .ti-leaf .ti-face.f{border-radius:0 6px 6px 0}.ti.two .ti-leaf .ti-face.b{border-radius:6px 0 0 6px}
/* the cover */
.ti-cover{position:absolute;inset:0;border-radius:3px 10px 10px 3px;
  background-color:#6e2219;background-image:radial-gradient(ellipse at 30% 18%,rgba(255,220,180,.16),transparent 55%),linear-gradient(90deg,rgba(0,0,0,.42),rgba(0,0,0,0) 7%,rgba(255,255,255,.06) 8%,rgba(0,0,0,0) 10%),
    repeating-radial-gradient(circle at 20% 30%,rgba(0,0,0,.05) 0 2px,transparent 2px 5px);
  box-shadow:inset 0 0 0 calc(var(--ti-s)*3px) #4a140e,4px 3px 0 #eadfc4,7px 6px 0 #d8c9a6,9px 9px 0 #4a140e,14px 18px 34px rgba(0,0,0,.55);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:calc(var(--ti-s)*22px);color:#e8c46a}
.ti-tool{position:absolute;inset:calc(var(--ti-s)*24px);border:2px solid #c9a24a;box-shadow:inset 0 0 0 calc(var(--ti-s)*5px) #6e2219,inset 0 0 0 calc(var(--ti-s)*6px + 1px) #c9a24a;pointer-events:none}
.ti-tool i{position:absolute;width:calc(var(--ti-s)*16px);height:calc(var(--ti-s)*16px);background:#c9a24a;transform:rotate(45deg);box-shadow:0 0 0 3px #6e2219,0 0 0 4px #c9a24a}
.ti-tool .c1{left:-9px;top:-9px}.ti-tool .c2{right:-9px;top:-9px}.ti-tool .c3{left:-9px;bottom:-9px}.ti-tool .c4{right:-9px;bottom:-9px}
.ti-label{position:relative;width:64%;background:#f6eedb;padding:calc(var(--ti-s)*10px);border:calc(var(--ti-s)*4px) double #b08a3a;box-shadow:0 3px 0 #3a0f0a,0 0 0 calc(var(--ti-s)*6px) rgba(0,0,0,.12)}
.ti-label img{display:block;width:100%;height:auto}
.ti-gilt{position:relative;font-family:var(--cond,'Anton',sans-serif);letter-spacing:.32em;font-size:calc(var(--ti-s)*15px);text-shadow:0 1px 0 #3a120c,0 -1px 0 rgba(255,240,200,.25)}
.ti-vol{position:relative;font-family:var(--cond,'Anton',sans-serif);letter-spacing:.4em;font-size:calc(var(--ti-s)*11px);opacity:.8}
.ti-endpaper{position:absolute;inset:0;border-radius:6px 0 0 6px;display:flex;align-items:center;justify-content:center;
  background-color:#1d2b4a;background-image:radial-gradient(circle at 20% 30%,rgba(181,64,42,.55) 0 9%,transparent 10%),radial-gradient(circle at 70% 60%,rgba(227,169,43,.45) 0 7%,transparent 8%),
    radial-gradient(circle at 45% 80%,rgba(31,106,106,.6) 0 11%,transparent 12%),radial-gradient(circle at 85% 20%,rgba(246,238,219,.25) 0 6%,transparent 7%),
    repeating-radial-gradient(circle at 50% 50%,rgba(255,255,255,.05) 0 3px,transparent 3px 9px);background-size:120px 120px,150px 150px,170px 170px,90px 90px,auto}
.ti-exlib{background:#f6eedb;border:3px double #b08a3a;padding:calc(var(--ti-s)*16px) calc(var(--ti-s)*24px);text-align:center;display:flex;flex-direction:column;gap:4px;color:#241f1b;box-shadow:0 4px 0 rgba(0,0,0,.35)}
.ti-exlib small{font-family:var(--cond,'Anton',sans-serif);letter-spacing:.3em;font-size:calc(var(--ti-s)*11px);color:#b5402a}
.ti-exlib b{font-size:calc(var(--ti-s)*20px)}.ti-exlib i{font-size:calc(var(--ti-s)*12px);color:#5a4a34}
/* plates */
.ti-head{text-align:center;margin-bottom:calc(var(--ti-s)*14px)}
.ti-head small{display:block;font-family:var(--cond,'Anton',sans-serif);letter-spacing:.3em;font-size:calc(var(--ti-s)*11px);color:#b5402a}
.ti-head h3{margin:calc(var(--ti-s)*4px) 0;font-weight:400;font-style:italic;font-size:calc(var(--ti-s)*26px);line-height:1.1}
.ti-rule{display:block;height:2px;width:40%;margin:0 auto;background:linear-gradient(90deg,transparent,#b08a3a,transparent)}
.ti-grid{flex:1;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:calc(var(--ti-s)*12px) calc(var(--ti-s)*12px);align-content:center}
.ti-grid.boss{grid-template-columns:repeat(2,minmax(0,1fr))}
.ti-grid figure{margin:0;display:flex;flex-direction:column;align-items:center;gap:calc(var(--ti-s)*5px);min-width:0}
.ti-pic{display:block;width:100%;aspect-ratio:4/5;border:2px solid #241f1b;border-radius:3px;overflow:hidden;background:#241f1b;box-shadow:3px 3px 0 rgba(36,31,27,.35)}
.ti-pic img{width:100%;height:100%;object-fit:cover;display:block}
.ti-grid.lens .ti-pic{aspect-ratio:1}.ti-grid.boss .ti-pic{aspect-ratio:1}.ti-grid.eds .ti-pic{aspect-ratio:1;background:#efe4c8}.ti-grid.eds .ti-pic img{object-fit:contain}
.ti-grid figcaption{text-align:center;line-height:1.15;min-width:0;max-width:100%}
.ti-grid figcaption b{display:block;font-size:calc(var(--ti-s)*12.5px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ti-grid figcaption i{display:block;font-size:calc(var(--ti-s)*10.5px);color:#6a5a44;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ti-folio{text-align:center;font-style:italic;color:#b5402a;font-size:calc(var(--ti-s)*12px);margin-top:calc(var(--ti-s)*10px)}
.ti-front{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:calc(var(--ti-s)*14px)}
.ti-front .ti-pic.card{width:62%;aspect-ratio:5/7;background:#fff;border:calc(var(--ti-s)*6px) solid #241f1b;box-shadow:0 0 0 calc(var(--ti-s)*2px) #b08a3a,8px 8px 0 rgba(36,31,27,.3)}
.ti-front p{margin:0;font-size:calc(var(--ti-s)*14px);text-align:center}
.ti-front .ti-pic.sol{background:#e9e4da}.ti-front .ti-pic.sol img{object-fit:cover;object-position:50% 45%}
/* the title page */
.ti-title{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:calc(var(--ti-s)*12px)}
.ti-crest{width:78%;height:auto}
.ti-title h1{font-size:calc(var(--ti-s)*40px);margin:0}
.ti-sub{font-family:var(--cond,'Anton',sans-serif);letter-spacing:.32em;font-size:calc(var(--ti-s)*16px);color:#4a3a28}
.ti-orn{display:flex;align-items:center;gap:8px;width:60%}.ti-orn i{flex:1;height:2px;background:#8a6a2a}.ti-orn b{width:14px;height:14px;background:#8a6a2a;transform:rotate(45deg)}
.ti-acts{font-style:italic;font-size:calc(var(--ti-s)*14px);color:#5a4a34}
.ti-press{font-family:var(--cond,'Anton',sans-serif);letter-spacing:.24em;font-size:calc(var(--ti-s)*11px);color:#b5402a;margin-top:calc(var(--ti-s)*6px)}
.ti-begin{margin-top:calc(var(--ti-s)*14px);min-height:44px;padding:calc(var(--ti-s)*12px) calc(var(--ti-s)*26px);border:3px solid #241f1b;border-radius:10px;background:#1F6A6A;color:#f6eedb;
  font:400 calc(var(--ti-s)*20px) var(--body,'Spectral',Georgia,serif);box-shadow:4px 4px 0 #241f1b;cursor:pointer;opacity:0;transition:opacity .4s}
.ti-begin span{color:#E3A92B}
.ti.titled .ti-begin{opacity:1;animation:tiPulse 1.6s ease-in-out infinite 0.4s}
@keyframes tiPulse{50%{transform:scale(1.04)}}
.ti-ribbon{position:absolute;right:7%;top:-6px;width:calc(var(--ti-s)*24px);height:calc(100% + 22px);background:#b5402a;box-shadow:inset -3px 0 0 rgba(0,0,0,.18);z-index:1;opacity:0;transition:opacity .3s .9s;
  clip-path:polygon(0 0,100% 0,100% 100%,50% calc(100% - 12px),0 100%)}
.ti.two.opening .ti-ribbon{opacity:1}
.ti.away .ti-ribbon{opacity:0;transition:opacity .15s}
.ti-hint{position:absolute;left:0;right:0;bottom:calc(14px + env(safe-area-inset-bottom,0px));text-align:center;color:#E3A92B;font-family:var(--cond,'Anton',sans-serif);letter-spacing:.24em;font-size:15px;text-transform:uppercase;
  pointer-events:none;animation:tiHint 1.6s ease-in-out infinite}
@keyframes tiHint{50%{opacity:.45}}
.ti-skip{position:absolute;right:calc(12px + env(safe-area-inset-right,0px));top:calc(12px + env(safe-area-inset-top,0px));min-height:44px;padding:8px 16px;border:2px solid #5a4f40;border-radius:8px;background:rgba(36,31,27,.85);color:#f3e8cd;
  font-family:var(--cond,'Anton',sans-serif);letter-spacing:.12em;font-size:13px;cursor:pointer}
.ti.away .ti-skip{opacity:0}
.ti.away .ti-hint,.ti.titled .ti-hint{display:none}
@media (prefers-reduced-motion:reduce){.ti{display:none}}
'''

SRC=os.path.join('src','game.src.html'); MARK='/* fix_title_intro */'
def apply(s, TAG):
    if MARK in s: sys.exit(f'{TAG} Already applied -- nothing to do.')
    for need,who in [('function abcMbMenu(','fix_menu_book.py'),('function abcMbCalm(','fix_menu_book.py'),('class="mb-book','fix_menu_book.py')]:
        if need not in s: sys.exit(f'{TAG} ERROR: run {who} first. Nothing written.')
    for l,a in [('end of <head> styles',"</style>\n</head>"),('JS insertion point',"function menuScreen(){\n")]:
        if s.count(a)!=1: sys.exit(f'{TAG} ERROR: anchor "{l}" found {s.count(a)} times (expected 1). Nothing written.')
    s=s.replace("</style>\n</head>",CSS+"</style>\n</head>",1)
    s=s.replace("function menuScreen(){\n",JS+"\nfunction menuScreen(){\n",1)
    for need in [MARK,'function abcTiStart(','.ti-leaf.turn{']:
        if need not in s: sys.exit(f'{TAG} ERROR: post-check failed ({need}). Nothing written.')
    return s

TAG='[fix_title_intro]'
if not os.path.exists(SRC): sys.exit(f'{TAG} ERROR: run from the repo root (src/game.src.html not found).')
s=apply(open(SRC,encoding='utf-8').read(),TAG)
bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
open(SRC,'w',encoding='utf-8').write(s)
print(f'{TAG} Applied.  Backup:',bak); print(f'{TAG} Next: python3 build.py')
