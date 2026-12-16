#!/usr/bin/env python3
"""make_inkfx_preview.py -- PREVIEW ONLY. Builds dist/ABC_inkfx_preview.html from your src + assets with the ink
draw / discard / Lens effects applied in memory. src/ and assets/ are not touched.

Run from the repo root:   python3 make_inkfx_preview.py
Then open:                dist/ABC_inkfx_preview.html?inklab=1
The test bar starts a battle, then fires each effect: Draw, Deal 5, Discard, Discard x3, Lens, Opp lens, Thesis, All.
"Style" flips between ink and the old pixel effects. Real draws, discards and Lens plays use the ink effects too.
"""
import os, sys, re, json
JS=r'''/* fix_ink_fx */
/* fix_ink_fx: hand-drawn ("rubber-hose") effects for drawing a card, discarding and activating a Lens, in the
   game's ink-and-cream style. Ink lines boil (redrawn with a new wobble every frame) and everything moves on twos,
   12 frames a second, like an old cartoon. One full-window canvas, drawn only while an effect plays.
   Style switch: localStorage abc_fxstyle = 'ink' (drawn, default in this build) or 'pixel' (the pixel effects).
   Off with Reduce motion / Calm effects. Test bar: add ?inklab=1 to the address. */
const INK={ fx:[], cv:null, ctx:null, raf:0, dpr:1, snap:null, log:[] };
const INKC={ ink:'#241f1b', cream:'#f3e8cd', paper:'#fbf3dd', gold:'#E3A92B', gold2:'#ffd45e', red:'#b5402a', blue:'#2a5a96', sky:'#bfe1ef', teal:'#1F6A6A', brown:'#7a4a22' };
function abcInkStyle(){ try{ const v=localStorage.getItem('abc_fxstyle'); return v==='pixel'?'pixel':'ink'; }catch(e){ return 'ink'; } }
function abcInkOn(){
  if(typeof document==='undefined'||!document.body) return false;
  if(/jsdom/i.test((typeof navigator!=='undefined'&&navigator.userAgent)||'')) return false;
  if(document.body.classList.contains('calm-fx')) return false;
  try{ if(typeof abcSpeed==='function' && abcSpeed()==='instant') return false; }catch(e){}
  try{ if(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return false; }catch(e){}
  return abcInkStyle()==='ink';
}
/* ---- drawing kit: seeded wobble so a line boils frame to frame but holds still within a frame ---- */
function inkRng(seed){ let s=(seed*2654435761)>>>0||1; return function(){ s^=s<<13; s^=s>>>17; s^=s<<5; return ((s>>>0)%10000)/10000; }; }
function inkPath(c,pts,closed,j,r){ c.beginPath(); pts.forEach(function(p,i){ const x=p[0]+(r()-.5)*j, y=p[1]+(r()-.5)*j; if(i) c.lineTo(x,y); else c.moveTo(x,y); }); if(closed) c.closePath(); }
function inkCircle(c,x,y,rad,fill,lw,r,j){ const n=Math.max(10,Math.round(rad/2.2)), pts=[]; for(let i=0;i<n;i++){ const a=i/n*Math.PI*2; const rr=rad*(1+(r()-.5)*0.08); pts.push([x+Math.cos(a)*rr,y+Math.sin(a)*rr]); }
  inkPath(c,pts,true,j==null?1.6:j,r); if(fill){ c.fillStyle=fill; c.fill(); } if(lw){ c.lineWidth=lw; c.strokeStyle=INKC.ink; c.stroke(); } }
function inkStar(c,x,y,s,fill,r,rot){ const pts=[]; for(let i=0;i<8;i++){ const a=(rot||0)+i*Math.PI/4, rr=i%2?s*0.36:s; pts.push([x+Math.cos(a)*rr,y+Math.sin(a)*rr]); }
  inkPath(c,pts,true,1.2,r); c.fillStyle=fill||INKC.gold2; c.fill(); c.lineWidth=2.2; c.strokeStyle=INKC.ink; c.stroke(); }
function inkCard(c,x,y,w,h,rot,sx,sy,r,back){ c.save(); c.translate(x,y); c.rotate(rot||0); c.scale(sx||1,sy||1);
  const pts=[[-w/2+6,-h/2],[w/2-6,-h/2],[w/2,-h/2+6],[w/2,h/2-6],[w/2-6,h/2],[-w/2+6,h/2],[-w/2,h/2-6],[-w/2,-h/2+6]];
  inkPath(c,pts,true,1.8,r); c.fillStyle=back?INKC.red:INKC.paper; c.fill(); c.lineWidth=3; c.strokeStyle=INKC.ink; c.stroke();
  if(back){ inkCircle(c,0,0,Math.min(w,h)*0.22,INKC.gold,2,r,1.2); }
  else { c.lineWidth=2; inkPath(c,[[-w/2+8,-h/2+12],[w/2-8,-h/2+12]],false,1.4,r); c.stroke(); inkPath(c,[[-w/2+10,h/2-14],[w/2-18,h/2-14]],false,1.4,r); c.stroke(); }
  c.restore(); }
function inkSpeed(c,x,y,dx,dy,len,r){ const L=Math.hypot(dx,dy)||1, ux=dx/L, uy=dy/L, nx=-uy, ny=ux; c.lineWidth=2.6; c.strokeStyle=INKC.ink; c.lineCap='round';
  for(let i=-2;i<=2;i++){ if(i===0) continue; const o=i*9, l=len*(0.55+r()*0.45); inkPath(c,[[x+nx*o-ux*12,y+ny*o-uy*12],[x+nx*o-ux*(12+l),y+ny*o-uy*(12+l)]],false,1.5,r); c.stroke(); } }
function inkPuff(c,x,y,k,size,r,col){ /* a cartoon dust cloud: grows, holds, breaks into little balls */
  const n=6, grow=Math.min(1,k*3), fade=k>0.6?(k-0.6)/0.4:0;
  for(let i=0;i<n;i++){ const a=i/n*Math.PI*2+0.3, d=size*(0.35+0.55*grow+fade*0.6), rad=size*(0.32+0.12*Math.sin(i*1.7))*(1-fade*0.75)*Math.max(0.2,grow);
    if(rad>1.5) inkCircle(c,x+Math.cos(a)*d,y+Math.sin(a)*d*0.62,rad,col||INKC.cream,2.4,r,1.6); }
  if(k<0.55) inkCircle(c,x,y,size*0.5*grow,col||INKC.cream,2.4,r,1.6); }
function inkRays(c,x,y,rad,rot,r,colA,colB){ const n=14; for(let i=0;i<n;i++){ const a0=rot+i/n*Math.PI*2, a1=a0+Math.PI/n;
    c.beginPath(); c.moveTo(x,y); c.lineTo(x+Math.cos(a0)*rad,y+Math.sin(a0)*rad); c.lineTo(x+Math.cos(a1)*rad,y+Math.sin(a1)*rad); c.closePath(); c.fillStyle=i%2?colA:colB; c.fill(); }
  inkCircle(c,x,y,rad,null,3,r,2); }
function inkLens(c,x,y,rad,rot,glint,r){ c.save(); c.translate(x,y); c.rotate(rot);
  /* handle */ const hp=[[rad*0.72,rad*0.72],[rad*1.65,rad*1.65],[rad*1.85,rad*1.5],[rad*0.9,rad*0.55]]; inkPath(c,hp,true,1.6,r); c.fillStyle=INKC.brown; c.fill(); c.lineWidth=3; c.strokeStyle=INKC.ink; c.stroke();
  /* rim + glass */ inkCircle(c,0,0,rad*1.14,INKC.gold,3,r,1.6); inkCircle(c,0,0,rad,INKC.sky,3,r,1.4);
  c.save(); c.beginPath(); c.arc(0,0,rad*0.96,0,Math.PI*2); c.clip(); c.globalAlpha=0.85; c.fillStyle='#fffbe8';
  c.beginPath(); c.moveTo(-rad*1.4+glint*rad*2.8,-rad*1.2); c.lineTo(-rad*1.1+glint*rad*2.8,-rad*1.2); c.lineTo(-rad*1.7+glint*rad*2.8,rad*1.2); c.lineTo(-rad*2.0+glint*rad*2.8,rad*1.2); c.closePath(); c.fill(); c.restore();
  c.lineWidth=2.4; c.strokeStyle='#ffffff'; inkPath(c,[[-rad*0.55,-rad*0.2],[-rad*0.35,-rad*0.55],[-rad*0.05,-rad*0.68]],false,1,r); c.stroke();
  c.restore(); }
function inkRibbon(c,x,y,w,text,k,r,col){ const u=Math.min(1,k), hw=w/2*u, h=30;
  if(hw<6) return; const pts=[[x-hw,y-h/2],[x+hw,y-h/2],[x+hw-10,y],[x+hw,y+h/2],[x-hw,y+h/2],[x-hw+10,y]];
  inkPath(c,pts,true,1.6,r); c.fillStyle=col||INKC.red; c.fill(); c.lineWidth=3; c.strokeStyle=INKC.ink; c.stroke();
  if(u>0.85){ c.font="18px Anton, 'Alfa Slab One', Impact, sans-serif"; c.textAlign='center'; c.textBaseline='middle'; c.lineWidth=4; c.strokeStyle=INKC.ink; c.strokeText(text,x,y+1); c.fillStyle=INKC.cream; c.fillText(text,x,y+1); } }
/* ---- the canvas and the clock (12 fps, on twos) ---- */
function inkCanvas(){ if(INK.cv && INK.cv.isConnected) return INK.cv; const cv=document.createElement('canvas'); cv.id='inkFx'; cv.setAttribute('aria-hidden','true'); document.body.appendChild(cv);
  INK.cv=cv; INK.ctx=cv.getContext('2d'); inkResize(); return cv; }
function inkResize(){ if(!INK.cv) return; const d=INK.dpr=Math.min(2,window.devicePixelRatio||1); INK.cv.width=Math.round(innerWidth*d); INK.cv.height=Math.round(innerHeight*d); }
function inkAdd(kind,opts,ms,wait){ if(!abcInkOn()) return false; INK.log.push(kind); if(INK.log.length>60) INK.log.shift();
  inkCanvas(); INK.fx.push(Object.assign({kind:kind,t0:performance.now()+(wait||0),ms:ms,seed:Math.floor(Math.random()*1e6)},opts)); if(!INK.raf) INK.raf=requestAnimationFrame(inkTick); return true; }
function inkTick(now){ INK.raf=0; const c=INK.ctx; if(!c) return; const d=INK.dpr;
  c.setTransform(d,0,0,d,0,0); c.clearRect(0,0,innerWidth,innerHeight);
  INK.fx=INK.fx.filter(function(f){ const el=now-f.t0; if(el<0) return true; if(el>f.ms) return false;
    const fr=Math.floor(el/83.33), k=Math.min(1,(fr*83.33)/f.ms);     /* step time to 12 fps */
    const r=inkRng(f.seed+fr*97); try{ INK_DRAW[f.kind](c,f,k,r,fr); }catch(e){} return true; });
  if(INK.fx.length) INK.raf=requestAnimationFrame(inkTick); else { c.clearRect(0,0,innerWidth,innerHeight); if(INK.cv){ INK.cv.remove(); INK.cv=null; INK.ctx=null; } }
}
const inkE=function(k){ return 1-Math.pow(1-k,3); };
const INK_DRAW={
  /* a card leaves the deck in a puff, flies stretched with speed lines, lands with a pop and stars */
  draw:function(c,f,k){ const a=f.a, b=f.b, m=Math.min(1,k/0.72), e=inkE(m), x=a[0]+(b[0]-a[0])*e, y=a[1]+(b[1]-a[1])*e-Math.sin(e*Math.PI)*f.arc;
    const r=arguments[3];
    if(k<0.4) inkPuff(c,a[0],a[1],k/0.4,f.sz*0.55,r);
    if(m<1){ const st=1+0.35*Math.sin(m*Math.PI); inkSpeed(c,x,y,b[0]-a[0],b[1]-a[1]-Math.cos(e*Math.PI)*f.arc,f.sz*0.9,r);
      inkCard(c,x,y,f.w,f.h,(b[0]>a[0]?1:-1)*0.5*(1-e),st,1/st,r,m<0.45); }
    else { const p=(k-0.72)/0.28; inkCircle(c,b[0],b[1],f.h*0.55+p*f.h*0.35,null,3*(1-p)+0.5,r,2.4);
      for(let i=0;i<4;i++){ const ang=-Math.PI/2+(i-1.5)*0.7, dd=f.h*0.6+p*f.h*0.35; inkStar(c,b[0]+Math.cos(ang)*dd,b[1]+Math.sin(ang)*dd,14*(1-p*0.5),INKC.gold2,r,p); } } },
  /* a card tumbles into the discard pile and lands in a dust cloud */
  discard:function(c,f,k,r){ const b=f.b, a=f.a||[b[0]+60,b[1]-140], m=Math.min(1,k/0.42), e=m*m, x=a[0]+(b[0]-a[0])*e, y=a[1]+(b[1]-a[1])*e;
    if(m<1) inkCard(c,x,y,f.w,f.h,m*4.2,1,1,r,false);
    else { const p=(k-0.42)/0.58; inkPuff(c,b[0],b[1]+f.h*0.1,p,f.sz,r);
      if(p<0.5){ c.lineWidth=3; c.strokeStyle=INKC.ink; for(let i=0;i<5;i++){ const ang=Math.PI+i*Math.PI/4, d0=f.sz*1.1, d1=f.sz*(1.6+p*1.0); inkPath(c,[[b[0]+Math.cos(ang)*d0,b[1]+f.h*0.1+Math.sin(ang)*d0*0.6],[b[0]+Math.cos(ang)*d1,b[1]+f.h*0.1+Math.sin(ang)*d1*0.6]],false,1.4,r); c.stroke(); } }
      if(f.n>1 && p<0.7){ c.font="22px 'Alfa Slab One', Impact, sans-serif"; c.textAlign='center'; c.lineWidth=4; c.strokeStyle=INKC.ink; c.strokeText('×'+f.n,b[0]+f.sz*1.2,b[1]-f.sz*0.6); c.fillStyle=INKC.cream; c.fillText('×'+f.n,b[0]+f.sz*1.2,b[1]-f.sz*0.6); } } },
  /* a Lens: sunburst behind the slot, a magnifier swoops in and glints, stars, the theory's name on a ribbon */
  lens:function(c,f,k,r,fr){ const b=f.b, s=f.sz, burst=Math.min(1,k/0.25)*(k>0.8?Math.max(0,1-(k-0.8)/0.2):1);
    if(burst>0.02){ c.save(); c.globalAlpha=0.95; inkRays(c,b[0],b[1],s*1.6*burst,fr*0.09,r,f.you?INKC.gold2:'#f2a08f',INKC.cream); c.restore(); }
    const m=Math.min(1,k/0.4), e=inkE(m), lx=b[0]-s*2.6*(1-e), ly=b[1]-s*1.9*(1-e)+Math.sin(m*Math.PI)*-s*0.4, rot=-0.9*(1-e)+Math.sin(k*9)*0.04*(k<0.8?1:0);
    if(k<0.92) inkLens(c,lx,ly,s*0.62,rot,Math.max(0,Math.min(1,(k-0.38)/0.3)),r);
    if(k>0.36 && k<0.9){ const p=(k-0.36)/0.54; for(let i=0;i<6;i++){ const ang=i*Math.PI/3+0.4, dd=s*(0.9+p*0.9); inkStar(c,b[0]+Math.cos(ang)*dd,b[1]+Math.sin(ang)*dd,(i%2?13:19)*(1-p*0.45),f.you?INKC.gold2:INKC.cream,r,p*2); } }
    if(k>0.3 && f.name) inkRibbon(c,b[0],b[1]+s*1.45,Math.min(320,Math.max(160,f.name.length*12+60)),f.name.toUpperCase(),(k-0.3)/0.18,r,f.you?INKC.red:INKC.blue);
  }
};
/* ---- where things are on screen ---- */
function inkC(el){ const q=el&&el.getBoundingClientRect?el.getBoundingClientRect():null; return q&&q.width?[q.left+q.width/2,q.top+q.height/2,q.width,q.height]:null; }
function inkSide(side,sel){ return document.querySelector('#game .'+side+'-side '+sel)||document.querySelector('.'+side+'-side '+sel); }
function abcInkDraw(side,idx,wait){ const deck=inkC(inkSide(side,'.deckstack'));
  let to=null; if(side==='you'){ const hs=[...document.querySelectorAll('#game .hand .hc')]; to=inkC(hs[idx==null?hs.length-1:idx]||hs[hs.length-1]); }
  if(!to){ const ss=inkC(document.querySelector('#game .'+side+'-side .side-meta')); to=ss||(deck?[deck[0],deck[1]+(side==='you'?120:-120),60,84]:null); }
  if(!deck||!to) return false;
  const w=Math.max(40,Math.min(90,(deck[2]||60)*0.9)), h=w*1.38;
  return inkAdd('draw',{a:[deck[0],deck[1]],b:[to[0],to[1]],arc:Math.min(140,Math.abs(to[0]-deck[0])*0.25+40),w:w,h:h,sz:w},780,wait||0); }
function abcInkDiscard(side,n,wait){ const p=inkC(inkSide(side,'.discardpile')); if(!p) return false; const w=Math.max(40,Math.min(84,p[2]*0.9)), h=w*1.38;
  const from=inkC(side==='you'?document.querySelector('#game .hand'):inkSide(side,'.char'))||[p[0]-220,p[1]-120];
  const ax=Math.max(40,Math.min(innerWidth-40,from[0]+(p[0]-from[0])*0.45)), ay=Math.max(40,Math.min(p[1]-90,from[1]-60));
  return inkAdd('discard',{b:[p[0],p[1]],a:[ax,ay],w:w,h:h,sz:w*0.75,n:n||1},900,wait||0); }
function abcInkLens(side,name,wait){ const el=inkSide(side,'.lenschip')||document.querySelector('#game .char.'+side); const p=inkC(el); if(!p) return false;
  return inkAdd('lens',{b:[p[0],p[1]],sz:Math.max(46,Math.min(84,Math.max(p[2],p[3])*0.55)),name:name||'',you:side==='you'},1500,wait||0); }
/* ---- real play: lens via the existing hook; draws and discards by watching the board after each update ---- */
const abcInkPxLensBase=abcPxLens;
abcPxLens=function(side,what,nm){
  if(!abcInkOn()||what==='thesis'||!side) return abcInkPxLensBase.apply(this,arguments);   /* the THESIS MET cut-in stays as it is */
  try{ const C=S&&S[side]&&S[side].crit; abcInkLens(side,(C&&C.name)||nm||'',(typeof abcPxFlyWait==='function'?abcPxFlyWait(side):0)+60); }catch(e){}
};
function abcInkSnap(){ if(!S||!S.you||!S.opp) return null; return { S:S, hand:S.you.hand.slice(), oh:S.opp.hand.length, dy:S.you.discard.length, dop:S.opp.discard.length, turn:S.turnNo||S.turn }; }
const abcInkRenderBase=render;
render=function(){
  const r=abcInkRenderBase.apply(this,arguments);
  try{ if(APP.screen==='play' && S && abcInkOn()){
      const was=INK.snap, now=abcInkSnap();
      if(was && was.S===S){
        const fresh=now.hand.filter(function(c){ return was.hand.indexOf(c)<0; });
        if(fresh.length && fresh.length<=7){ const hs=now.hand; fresh.slice(0,5).forEach(function(c,i){ abcInkDraw('you',hs.indexOf(c),i*110); }); }
        if(now.oh>was.oh && now.oh-was.oh<=7){ for(let i=0;i<Math.min(3,now.oh-was.oh);i++) abcInkDraw('opp',null,i*110); }
        const fly=(typeof abcPxFlyWait==='function')?abcPxFlyWait('you'):0;
        if(now.dy>was.dy) abcInkDiscard('you',now.dy-was.dy,fly);
        if(now.dop>was.dop) abcInkDiscard('opp',now.dop-was.dop,0);
      }
      INK.snap=now;
    } else if(APP.screen!=='play'){ INK.snap=null; } }catch(e){}
  return r;
};
window.addEventListener('resize',function(){ inkResize(); });
/* ---- test bar (?inklab=1): fire each effect on the live board ---- */
function abcInkLab(){
  if(document.getElementById('inkLab')) return;
  const b=document.createElement('div'); b.id='inkLab';
  b.innerHTML='<b>Ink FX lab</b><button data-ink="draw">Draw</button><button data-ink="deal">Deal 5</button><button data-ink="discard">Discard</button><button data-ink="discard3">Discard ×3</button>'
    +'<button data-ink="lens">Lens</button><button data-ink="olens">Opp lens</button><button data-ink="thesis">Thesis</button><button data-ink="all">All</button><button data-ink="style">Style: <i></i></button>';
  document.body.appendChild(b);
  const sty=function(){ b.querySelector('i').textContent=abcInkStyle(); }; sty();
  b.addEventListener('click',function(e){ const t=e.target.closest('[data-ink]'); if(!t) return; e.stopPropagation(); const k=t.dataset.ink;
    if(!S||APP.screen!=='play'){ try{ startBattle(); }catch(err){} return; }
    const lensName=(S.you.crit&&S.you.crit.name)||((DATA.crits||[])[0]||{}).name||'Reader-Response';
    if(k==='style'){ try{ localStorage.setItem('abc_fxstyle',abcInkStyle()==='ink'?'pixel':'ink'); }catch(err){} sty(); return; }
    if(k==='draw') abcInkDraw('you',null,0);
    if(k==='deal'){ for(let i=0;i<5;i++) abcInkDraw('you',i,i*110); }
    if(k==='discard') abcInkDiscard('you',1,0);
    if(k==='discard3') abcInkDiscard('you',3,0);
    if(k==='lens') abcInkLens('you',lensName,0);
    if(k==='olens') abcInkLens('opp',((DATA.crits||[])[1]||{}).name||'Marxist Lens',0);
    if(k==='thesis'){ abcPxLens('you','thesis',lensName); return; }
    if(k==='all'){ abcInkDraw('you',null,0); abcInkDiscard('you',1,700); abcInkLens('you',lensName,1500); }
    if(abcInkStyle()==='pixel'){ try{ if(k==='lens'||k==='thesis'||k==='all') abcInkPxLensBase('you',k==='thesis'?'thesis':'deploy',lensName); }catch(err){} }
  },true);
}
try{ if(/[?&]inklab=1\b/.test(location.search)) document.addEventListener('DOMContentLoaded',abcInkLab), setTimeout(abcInkLab,800); }catch(e){}
if(typeof window!=='undefined') window.ABC_INKX={ state:INK, draw:abcInkDraw, discard:abcInkDiscard, lens:abcInkLens, on:abcInkOn, style:abcInkStyle, lab:abcInkLab, tick:inkTick, pxLens:function(){ return abcPxLens.apply(null,arguments); } };
'''
CSS=r'''#inkFx{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:70}
#inkLab{position:fixed;left:50%;top:8px;transform:translateX(-50%);z-index:9999;display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:center;max-width:96vw;padding:8px 10px;background:#f3e8cd;border:3px solid #241f1b;border-radius:12px;box-shadow:0 4px 0 #241f1b;font:13px 'Alfa Slab One',Georgia,serif;color:#241f1b}
#inkLab b{margin-right:4px}
#inkLab button{font:inherit;padding:5px 10px;border:2px solid #241f1b;border-radius:8px;background:#fbf3dd;color:#241f1b;cursor:pointer;box-shadow:0 2px 0 #241f1b}
#inkLab button:active{transform:translateY(2px);box-shadow:none}
#inkLab i{font-style:normal;color:#b5402a}
@media (max-width:600px){#inkLab{gap:4px;padding:5px 6px;font-size:11px;top:4px}#inkLab b{display:none}#inkLab button{padding:3px 6px}}
'''

SRC=os.path.join('src','game.src.html'); MARK='/* fix_ink_fx */'
def apply(s, TAG):
    if MARK in s: sys.exit(f'{TAG} Already applied -- nothing to do.')
    for need,who in [('function abcPxLens(','fix_pixel_fx.py'),('function abcPxFlyWait(','fix_pixel_fx.py'),('function render(','the game')]:
        if need not in s: sys.exit(f'{TAG} ERROR: run {who} first. Nothing written.')
    for l,a in [('end of <head> styles',"</style>\n</head>"),('JS insertion point',"function fitBoard(){\n")]:
        if s.count(a)!=1: sys.exit(f'{TAG} ERROR: anchor "{l}" found {s.count(a)} times (expected 1). Nothing written.')
    s=s.replace("</style>\n</head>",CSS+"</style>\n</head>",1)
    s=s.replace("function fitBoard(){\n",JS+"\nfunction fitBoard(){\n",1)
    for need in [MARK,'const INK_DRAW=','#inkFx{','abcPxLens=function(']:
        if need not in s: sys.exit(f'{TAG} ERROR: post-check failed ({need}). Nothing written.')
    return s

TAG='[ink_preview]'
if not os.path.exists(SRC): sys.exit(f'{TAG} ERROR: run from the repo root (src/game.src.html not found).')
s=apply(open(SRC,encoding='utf-8').read(),TAG)
A=json.load(open(os.path.join('assets','assets.json'),encoding='utf-8'))
out=re.sub(r'__ABCASSET_(\d+)__',lambda m:A.get('a'+m.group(1),''),s)
os.makedirs('dist',exist_ok=True); p=os.path.join('dist','ABC_inkfx_preview.html'); open(p,'w',encoding='utf-8').write(out)
print(f'{TAG} wrote {p} ({len(out):,} bytes) -- src/ untouched.')
