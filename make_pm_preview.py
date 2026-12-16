#!/usr/bin/env python3
"""make_pm_preview.py -- PREVIEW ONLY. Builds dist/ABC_pixelfx_preview.html from your src + assets with the pixel
page turns, challenge cues and pixel booster pack applied in memory. src/ and assets/ are not touched.

Run from the repo root:   python3 make_pm_preview.py
Then open dist/ABC_pixelfx_preview.html: turn menu pages, claim challenges, open a pack in The Vault.
"""
import os, sys, re, json
JS=r'''/* fix_pixel_menu_fx */
/* fix_pixel_menu_fx: (1) a light pixel page turn between menu pages, (2) chiptune sounds and pixel cues when a
   challenge is claimed, when the day's dailies are all claimed and when every challenge is claimed, (3) a pixel
   booster-pack opening built from the game's logo. The visuals follow the pixel-effects switch and Reduce motion;
   the sounds follow the sound-effects switch and volume. Cards, rewards and saving are untouched. */

/* ---- tiny chiptune synth, on its own context so it never disturbs the music ---- */
const ABC_CHIP=(function(){
  let ctx=null, out=null; const log=[];
  function ready(){
    try{ if(typeof SFX!=='undefined' && SFX.isSfxOn && !SFX.isSfxOn()) return false; }catch(e){}
    if(!ctx){ const AC=window.AudioContext||window.webkitAudioContext; if(!AC) return false;
      try{ ctx=new AC(); out=ctx.createGain(); out.connect(ctx.destination); }catch(e){ ctx=null; return false; } }
    try{ if(ctx.state==='suspended') ctx.resume(); }catch(e){}
    let v=0.6; try{ v=SFX.getSfxVol(); }catch(e){} out.gain.value=0.55*v; return true;
  }
  function tone(f,t,d,type,pk,to){ const o=ctx.createOscillator(), g=ctx.createGain(); o.type=type||'square'; o.frequency.setValueAtTime(f,t);
    if(to) o.frequency.exponentialRampToValueAtTime(to,t+d);
    g.gain.setValueAtTime(0.0001,t); g.gain.exponentialRampToValueAtTime(pk||0.15,t+0.008); g.gain.exponentialRampToValueAtTime(0.0001,t+d);
    o.connect(g); g.connect(out); o.start(t); o.stop(t+d+0.03); }
  let nb=null;
  function hiss(t,d,pk,hp){ if(!nb){ const n=Math.floor(ctx.sampleRate*0.5); nb=ctx.createBuffer(1,n,ctx.sampleRate); const a=nb.getChannelData(0); for(let i=0;i<n;i++) a[i]=Math.random()*2-1; }
    const s=ctx.createBufferSource(); s.buffer=nb; const f=ctx.createBiquadFilter(); f.type='highpass'; f.frequency.value=hp||2000;
    const g=ctx.createGain(); g.gain.setValueAtTime(pk||0.12,t); g.gain.exponentialRampToValueAtTime(0.0001,t+d);
    s.connect(f); f.connect(g); g.connect(out); s.start(t); s.stop(t+d+0.02); }
  const N=function(n){ return 440*Math.pow(2,(n-69)/12); };
  const SONG={
    claim:function(t){ tone(N(83),t,0.07,'square',0.15); tone(N(88),t+0.07,0.3,'square',0.15); hiss(t+0.07,0.12,0.04,6000); },
    daily:function(t){ [72,76,79,84].forEach(function(n,i){ tone(N(n),t+i*0.08,0.16,'square',0.13); }); tone(N(88),t+0.32,0.45,'triangle',0.2); },
    all:function(t){ [67,67,67].forEach(function(n,i){ tone(N(n),t+i*0.11,0.09,'square',0.14); }); tone(N(72),t+0.33,0.34,'square',0.15);
      [76,79,84].forEach(function(n,i){ tone(N(n),t+0.7+i*0.1,0.14,'square',0.13); }); tone(N(88),t+1.0,0.7,'triangle',0.22);
      [0,0.33,0.7,1.0].forEach(function(d){ hiss(t+d,0.06,0.07,3000); }); },
    ready:function(t){ tone(N(79),t,0.08,'square',0.1); tone(N(86),t+0.08,0.18,'square',0.1); },
    drop:function(t){ tone(170,t,0.2,'triangle',0.3,55); hiss(t,0.05,0.07,700); },
    shake:function(t){ for(let i=0;i<4;i++) hiss(t+i*0.09,0.05,0.09,1500); tone(N(55),t,0.36,'square',0.05,N(62)); },
    burst:function(t){ hiss(t,0.4,0.16,1200); tone(N(60),t,0.34,'square',0.11,N(96)); tone(N(84),t+0.3,0.28,'triangle',0.15); },
    flip:function(t){ tone(N(81),t,0.05,'square',0.09,N(86)); },
    rare:function(t){ [79,83,86,91].forEach(function(n,i){ tone(N(n),t+i*0.06,0.12,'square',0.11); }); tone(N(95),t+0.24,0.45,'triangle',0.15); hiss(t+0.24,0.3,0.04,5000); }
  };
  let sung=0;
  function play(k){ log.push(k); if(log.length>40) log.shift(); try{ if(SONG[k] && ready()){ SONG[k](ctx.currentTime+0.01); sung++; } }catch(e){} }
  return { play:play, log:log, sung:function(){ return sung; } };
})();
function abcPmFxOn(){ try{ return typeof abcPxOn==='function' && abcPxOn(); }catch(e){ return false; } }

/* ---- new pixel sprites: an Intellect coin and a trophy ---- */
PXD.pmcoin={frames:10,fps:14,draw:function(P,f){ const C=PXC, w=[10,8,4,1,4,8,10,10,10,10][f], cy=32-Math.round(Math.min(f,6)*1.5), d=f>=8?(f===9?2:1):0;
  for(let y=-10;y<=10;y++){ const hw=Math.round(Math.sqrt(Math.max(0,100-y*y))*w/10); for(let x=-hw;x<=hw;x++){ const edge=Math.abs(x)===hw||Math.abs(y)===10;
    P.px(32+x,cy+y,edge?C.ink:(x<-hw/3?C.gold2:(x>hw/2?C.gold:C.yellow)),d); } }
  if(w>=8){ P.px(30,cy-3,C.ink,d); for(let y=-3;y<=3;y++){ P.px(30,cy+y,C.ink,d); } P.px(33,cy-3,C.ink,d); P.px(34,cy-3,C.ink,d); P.px(33,cy,C.ink,d); P.px(34,cy,C.ink,d); P.px(35,cy-2,C.ink,d); P.px(35,cy-1,C.ink,d); for(let y=-3;y<=3;y++){ P.px(33,cy+y,C.ink,d); } }
  if(f>=5){ const r=pxRng(7); for(let i=0;i<6;i++){ const a=i*1.05+f*.2, rr=14+(f-5)*3; P.star4(32+Math.cos(a)*rr,cy+Math.sin(a)*rr,f>=8?1:2,C.gold2); } } }};
PXD.pmtrophy={frames:14,fps:12,loops:1,draw:function(P,f){ const C=PXC, rise=Math.min(1,(f+1)/5), top=Math.round(58-40*rise), d=0;
  const cup=function(y0){ for(let y=0;y<14;y++){ const hw=Math.round(11-y*0.45); for(let x=-hw;x<=hw;x++){ const e=Math.abs(x)===hw||y===0; P.px(32+x,y0+y,e?C.ink:(x<-hw/2?C.gold2:(x>hw/2?C.gold:C.yellow)),d); } }
    for(let k=0;k<5;k++){ P.px(19-Math.round(Math.sin(k*.8)*2),y0+2+k,C.ink); P.px(45+Math.round(Math.sin(k*.8)*2),y0+2+k,C.ink); }
    for(let y=14;y<19;y++){ P.px(31,y0+y,C.ink); P.px(32,y0+y,C.gold); P.px(33,y0+y,C.ink); }
    for(let x=-7;x<=7;x++){ P.px(32+x,y0+19,C.ink); P.px(32+x,y0+20,Math.abs(x)===7?C.ink:C.gold); P.px(32+x,y0+21,C.ink); } };
  cup(top);
  if(f>=5){ const s=(f-5)%4; P.line(26+s*3,top+2,24+s*3,top+11,C.white); }
  if(f>=6){ const r=pxRng(31); for(let i=0;i<8;i++){ const a=r()*6.28, rr=20+r()*8; if((i+f)%3) P.star4(32+Math.cos(a)*rr,top+10+Math.sin(a)*rr*.8,(i+f)%2?1:2,C.gold2); } } }};
try{ _pxFx=null; }catch(e){}   /* rebuild the sprite sheets with the two new sprites */

/* ===================== 1. pixel page turn between menu pages ===================== */
function abcPmPageRect(){   /* the page being turned: the contents page of the book, or an inner page */
  const pg=document.querySelector('.mb-page.r')||document.querySelector('.sub-screen')||document.querySelector('.mb-book');
  const r=pg&&pg.getBoundingClientRect(); return (r&&r.width>=40)?{left:r.left,top:r.top,width:r.width,bottom:r.bottom}:null;
}
function abcPmTurn(dir,r){
  if(typeof document==='undefined') return false;
  const prev=document.querySelector('.pm-turn'); if(prev) prev.remove();
  if(abcMbCalm() || !abcPmFxOn()) return false;
  r=r||abcPmPageRect(); if(!r) r={left:window.innerWidth*0.1,top:0,width:window.innerWidth*0.8,bottom:window.innerHeight};
  const top=Math.max(r.top,0), h=Math.max(40,Math.min(r.bottom||window.innerHeight,window.innerHeight)-top);
  const o=document.createElement('div'); o.className='pm-turn'+(dir>0?' fwd':' back');
  o.innerHTML='<i class="pm-shade"></i><i class="pm-sheet"></i>';
  const sh=o.lastChild, sd=o.firstChild;
  [sh,sd].forEach(function(e){ e.style.left=Math.round(r.left)+'px'; e.style.top=Math.round(top)+'px'; e.style.width=Math.round(r.width)+'px'; e.style.height=Math.round(h)+'px'; });
  document.body.appendChild(o);
  const k=dir>0?[1,0.62,0.24,-0.12,-0.34,-0.5]:[1,0.62,0.24,-0.12,-0.34,-0.5];
  if(sh.animate){
    sh.animate(k.map(function(s,i){ return {transform:'scaleX('+s+')', opacity:i>=4?0.6-(i-4)*0.3:1}; }).concat([{transform:'scaleX(-0.5)',opacity:0}]),{duration:390,easing:'steps(7,end)',fill:'forwards'});
    sd.animate([{opacity:0.9},{opacity:0.55},{opacity:0.25},{opacity:0}],{duration:390,easing:'steps(4,end)',fill:'forwards'});
  }
  setTimeout(function(){ o.remove(); },430);
  return true;
}
const abcPmRenderBase=render;
render=function(){
  const b=document.body, was=(b && b.getAttribute('data-screen')==='menu')?(b.getAttribute('data-menuscreen')||''):'';
  let pr=null; try{ if(was) pr=abcPmPageRect(); }catch(e){}
  const r=abcPmRenderBase.apply(this,arguments);
  try{ const now=b.getAttribute('data-screen')==='menu'?(b.getAttribute('data-menuscreen')||''):'';
    if(was && now && was!==now){ if(was!=='menu'){ try{ SFX.card('book_flip',0.6); }catch(e){} } abcPmTurn(now==='menu'?-1:1,pr); } }catch(e){}
  return r;
};

/* ===================== 2. challenge cues ===================== */
function abcPmBanner(big,sub,col){
  const old=document.getElementById('pmBanner'); if(old) old.remove();
  const el=document.createElement('div'); el.id='pmBanner';
  const a=abcPxText(big,col||PXC.gold2), b=sub?abcPxText(sub,PXC.cream):null;
  el.innerHTML=(a?'<img alt="'+big+'" src="'+a.url+'" style="width:'+(a.w*3)+'px;height:'+(a.h*3)+'px">':'<b>'+big+'</b>')+(b?'<img alt="'+sub+'" src="'+b.url+'" style="width:'+(b.w*2)+'px;height:'+(b.h*2)+'px">':'');
  document.body.appendChild(el);
  if(el.animate && abcPmFxOn()) el.animate([{transform:'translate(-50%,-150%)'},{transform:'translate(-50%,0)',offset:.12},{transform:'translate(-50%,0)',offset:.86},{transform:'translate(-50%,-150%)'}],{duration:2600,easing:'steps(20)',fill:'forwards'});
  setTimeout(function(){ el.remove(); },2650);
  return el;
}
function abcPmClaimFx(rect,ip){
  if(!abcPmFxOn() || !rect) return false;
  const sc=3, size=PXN*sc, cx=rect.left+rect.width/2, cy=rect.top+rect.height/2;
  const o=abcPxLayer({left:cx-size/2,top:cy-size/2-20,width:size,height:size},70); o.classList.add('pm-claimfx');
  const ms=abcPxSprite(o,'pmcoin',sc,size/2,size/2);
  setTimeout(function(){ if(o.isConnected) abcPxPop(o,'+'+ip+' IP',PXC.gold2,3,30); },Math.round(ms*0.4));
  document.body.appendChild(o); setTimeout(function(){ o.remove(); },Math.max(ms,1050)+300);
  return true;
}
function abcPmAllFx(packReady){
  const o=document.createElement('div'); o.id='pmAll'; o.setAttribute('role','status');
  const big=abcPxText('ALL CHALLENGES COMPLETE!',PXC.gold2), sub=abcPxText(packReady?'YOUR BONUS PACK IS READY':'SEE YOU TOMORROW',PXC.cream);
  const fx=abcPmFxOn(), sc=Math.max(3,Math.min(6,Math.floor(Math.min(window.innerWidth,window.innerHeight)*0.5/PXN)));
  o.innerHTML='<div class="pm-all-in"><div class="pm-trophy" style="width:'+(PXN*sc)+'px;height:'+(PXN*sc)+'px"></div>'
    +(big?'<img alt="All challenges complete!" src="'+big.url+'" style="width:'+(big.w*Math.min(4,sc))+'px;max-width:92vw;height:auto">':'<b>All challenges complete!</b>')
    +(sub?'<img alt="" src="'+sub.url+'" style="width:'+(sub.w*2)+'px;height:auto;max-width:80vw">':'')
    +'<button type="button" class="pm-all-ok">Hooray ›</button></div>';
  document.body.appendChild(o);
  const t=o.querySelector('.pm-trophy');
  if(fx){ const d=abcPxFx()&&abcPxFx().pmtrophy; if(d){ t.style.backgroundImage='url('+d.url+')'; t.style.backgroundSize=(d.frames*PXN*sc)+'px '+(PXN*sc)+'px';
      if(t.animate) t.animate([{backgroundPosition:'0 0'},{backgroundPosition:(-(d.frames-1)*PXN*sc)+'px 0'}],{duration:d.ms,easing:'steps('+(d.frames-1)+')',fill:'forwards'}); }   /* hold the last frame */
    for(let i=0;i<5;i++){ const W=window.innerWidth, H=window.innerHeight, cs=Math.max(2,sc-1), size=PXN*cs, L=abcPxLayer({left:(W-size)*(i/4),top:H*(i%2?0.05:0.22),width:size,height:size},10000);
      L.classList.add('pm-confetti'); abcPxSprite(L,'confetti',cs,size/2,size/2,i*140); document.body.appendChild(L); setTimeout(function(){ L.remove(); },2600+i*140); }
    if(o.animate) o.animate([{opacity:0},{opacity:1}],{duration:240,easing:'steps(4)',fill:'forwards'});
  } else { t.style.display='none'; }
  const close=function(){ if(o.isConnected) o.remove(); };
  o.addEventListener('click',close); setTimeout(close,4200);
  return o;
}
const abcPmChClickBase=abcChClick;
abcChClick=function(d){
  let before=null, rect=null, st=null;
  try{ if(String(d).indexOf('ch-claim:')===0){ st=abcChState(); const k=String(d).slice(9), c=(k[0]==='d'?st.daily:st.weekly)[+k.slice(1)];
      before={c:c, was:c&&c.claimed, ip:META.ip||0, d:st.daily.every(function(x){ return x.claimed; }), all:[].concat(st.daily,st.weekly).every(function(x){ return x.claimed; }), k:k};
      const b=document.querySelector('[data-do="'+d+'"]'); rect=b&&b.getBoundingClientRect(); } }catch(e){ before=null; }
  const r=abcPmChClickBase.apply(this,arguments);
  try{ if(before && before.c && !before.was && before.c.claimed){
      const gain=(META.ip||0)-before.ip;
      ABC_CHIP.play('claim'); abcPmClaimFx(rect,gain);
      /* the claimed card stamps, the IP pill bumps */
      const cards=document.querySelectorAll('.chs .chs-c'), idx=(before.k[0]==='d'?0:st.daily.length)+(+before.k.slice(1)), cel=cards[idx];
      if(cel){ cel.classList.add('pm-stamp'); setTimeout(function(){ cel.classList.remove('pm-stamp'); },900); }
      const pill=document.querySelector('.chs .chs-pill.ip'); if(pill){ pill.classList.add('pm-bump'); setTimeout(function(){ pill.classList.remove('pm-bump'); },700); }
      const dNow=st.daily.every(function(x){ return x.claimed; }), allNow=[].concat(st.daily,st.weekly).every(function(x){ return x.claimed; });
      if(allNow && !before.all){ setTimeout(function(){ ABC_CHIP.play('all'); abcPmAllFx(!st.bonusClaimed); },650); }
      else if(dNow && !before.d){ setTimeout(function(){ ABC_CHIP.play('daily'); abcPmBanner('DAILIES CLEARED!',(st.streak||0)+'-DAY STREAK'); },500); }
      if(!st.bonusClaimed && st.weekly.every(function(x){ return x.claimed; })){ const pb=document.querySelector('.chs [data-do="ch-bonus"]'); if(pb) pb.classList.add('pm-pulse'); }
  } }catch(e){}
  return r;
};
/* a challenge completed mid-match gets a short chime with its banner */
const abcPmChBannerBase=abcChBanner;
abcChBanner=function(){ try{ ABC_CHIP.play('ready'); }catch(e){} return abcPmChBannerBase.apply(this,arguments); };

/* ===================== 3. pixel booster pack ===================== */
const ABC_PMPACK={ cache:{}, logo:null };
function abcPmFoil(type){
  const F={ silver:['#5d6878','#9aa6b6','#d6dde8'], gold:['#8a5a10','#d9a12b','#ffe08a'] };
  if(F[type]) return F[type];
  try{ const src=(window.PACK_ART||{})[type]; if(src && ABC_PMPACK.cache['avg:'+type]) return ABC_PMPACK.cache['avg:'+type]; }catch(e){}
  return ['#3d2a5a','#6a3d8a','#b48ad9'];
}
function abcPmPackDraw(type,cb){
  const key='pack:'+type; if(ABC_PMPACK.cache[key]) return cb(ABC_PMPACK.cache[key]);
  const go=function(logo){
    const W=48, H=64, cv=document.createElement('canvas'); cv.width=W; cv.height=H; const x=cv.getContext('2d'); if(!x) return cb(null);
    const [dk,md,lt]=abcPmFoil(type), INK=PXC.ink;
    const px=function(a,b,c){ x.fillStyle=c; x.fillRect(a,b,1,1); };
    /* foil body with crimped ends */
    for(let y=0;y<H;y++) for(let i=0;i<W;i++){
      const crimpT=y<5 && ((i+ (y%2))%4<2) && y<2, crimpB=y>H-3 && ((i+(y%2))%4<2);
      if(crimpT||crimpB) continue;
      const edge=i===0||i===W-1||y===0||y===H-1;
      px(i,y,edge?INK:(i<4?lt:(i>W-6?dk:((y===5||y===H-6)?dk:md))));
    }
    for(let i=1;i<W-1;i++){ if(i%2===0){ px(i,2,dk); px(i,H-3,dk); } }
    /* label window */
    const LX=6, LY=11, LW=36, LH=38;
    x.fillStyle=INK; x.fillRect(LX-1,LY-1,LW+2,LH+2); x.fillStyle='#f6eedb'; x.fillRect(LX,LY,LW,LH);
    if(logo){ try{ x.imageSmoothingEnabled=true; x.drawImage(logo,LX,LY,LW,LH);
        /* snap the logo to a small palette so it reads as pixel art */
        const pal=[[27,20,16],[246,238,219],[181,64,42],[63,127,214],[227,169,43],[255,212,94],[31,106,106],[110,29,18],[233,220,191],[168,212,255]];
        const im=x.getImageData(LX,LY,LW,LH), a=im.data;
        for(let p=0;p<a.length;p+=4){ let best=0,bd=1e9; for(let q=0;q<pal.length;q++){ const dr=a[p]-pal[q][0], dg=a[p+1]-pal[q][1], db=a[p+2]-pal[q][2], dd=dr*dr*0.3+dg*dg*0.59+db*db*0.11; if(dd<bd){ bd=dd; best=q; } }
          a[p]=pal[best][0]; a[p+1]=pal[best][1]; a[p+2]=pal[best][2]; a[p+3]=255; }
        x.putImageData(im,LX,LY); }catch(e){} }
    /* tier name on the top band, BOOSTER on the bottom band */
    const word=function(s,y,col){ s=String(s).toUpperCase().replace(/[^A-Z0-9 ]/g,'').slice(0,8); const w=s.length*6-1, x0=Math.round((W-w)/2);
      [INK,col].forEach(function(c,pass){ s.split('').forEach(function(ch,i){ const g=PX_FONT[ch]; if(!g) return; g.forEach(function(row,yy){ for(let b=0;b<5;b++) if(row&(16>>b)){
        if(pass) px(x0+i*6+b,y+yy,c); else { px(x0+i*6+b+1,y+yy,c); px(x0+i*6+b,y+yy+1,c); px(x0+i*6+b+1,y+yy+1,c); } } }); }); }); };
    const names={silver:'SILVER',gold:'GOLD'}; let nm=names[type]; if(!nm){ try{ const E=window.EXPANSIONS||{}; for(const k in E){ if(E[k].packKey===type){ nm=String(E[k].name||'').split(/\s+/)[0]; } } }catch(e){} }
    word('BOOSTER',H-14,PXC.cream);
    const out={ url:cv.toDataURL('image/png'), w:W, h:H, name:nm||'' };
    ABC_PMPACK.cache[key]=out; cb(out);
  };
  const L=window.ABC_LOGO||window.ABC_CREST||'';
  if(!L) return go(null);
  if(ABC_PMPACK.logo && ABC_PMPACK.logo.complete) return go(ABC_PMPACK.logo);
  const im=new Image(); im.onload=function(){ ABC_PMPACK.logo=im; go(im); }; im.onerror=function(){ go(null); }; im.src=L;
}
function abcPmAvg(type,done){   /* expansion packs take their foil colour from their own pack art */
  try{ const src=(window.PACK_ART||{})[type]; if(!src || ABC_PMPACK.cache['avg:'+type] || type==='silver' || type==='gold') return done();
    const im=new Image(); im.onload=function(){ try{ const c=document.createElement('canvas'); c.width=c.height=8; const x=c.getContext('2d'); x.drawImage(im,0,0,8,8);
        const a=x.getImageData(0,0,8,8).data; let r=0,g=0,b=0,n=0; for(let p=0;p<a.length;p+=4){ if(a[p+3]<128) continue; r+=a[p]; g+=a[p+1]; b+=a[p+2]; n++; }
        if(n){ r/=n; g/=n; b/=n; const h=function(k){ return '#'+[r*k,g*k,b*k].map(function(v){ return ('0'+Math.max(0,Math.min(255,Math.round(v))).toString(16)).slice(-2); }).join(''); };
          ABC_PMPACK.cache['avg:'+type]=[h(0.55),h(1),h(1.45)]; } }catch(e){} done(); }; im.onerror=done; im.src=src; }catch(e){ done(); }
}
const abcPmPackShowBase=packOverlayShow;
packOverlayShow=function(type,cards){
  const r=abcPmPackShowBase.apply(this,arguments);
  try{ if(!abcPmFxOn()) return r;
    const o=document.getElementById('packOverlay'), pack=o&&o.querySelector('.pkr-pack'); if(!pack) return r;
    o.classList.add('pkx'); pack.classList.remove('pkr-float'); pack.classList.add('pkx-in');
    pack.insertAdjacentHTML('afterbegin','<i class="pkx-rays"></i><i class="pkx-body"></i><i class="pkx-lid"></i><i class="pkx-shine"></i>');
    o.insertAdjacentHTML('beforeend','<i class="pkx-flash"></i>');
    const h=o.querySelector('.pkr-hint'), ht=abcPxText('TAP THE PACK TO OPEN IT',PXC.cream);
    if(h && ht){ h.dataset.pkx='1'; h.innerHTML='<img alt="Tap the pack to open it" src="'+ht.url+'" style="width:'+(ht.w*2)+'px;height:'+(ht.h*2)+'px">'; }
    abcPmAvg(type,function(){ abcPmPackDraw(type,function(art){ if(!art||!pack.isConnected) return;
      pack.querySelector('.pkx-body').style.backgroundImage='url('+art.url+')'; pack.querySelector('.pkx-lid').style.backgroundImage='url('+art.url+')';
      if(art.name){ const t=abcPxText(art.name,PXC.cream); if(t) pack.insertAdjacentHTML('beforeend','<img class="pkx-name" alt="'+art.name+'" src="'+t.url+'" style="width:'+(t.w*2)+'px;height:'+(t.h*2)+'px">'); }
      pack.classList.add('pkx-drawn'); }); });
    setTimeout(function(){ ABC_CHIP.play('drop'); },330);
    setTimeout(function(){ if(pack.isConnected){ pack.classList.remove('pkx-in'); pack.classList.add('pkx-idle'); } },700);
  }catch(e){}
  return r;
};
const abcPmTearBase=packTear;
packTear=function(){
  const o=document.getElementById('packOverlay'), pack=o&&o.querySelector('.pkr-pack');
  if(!o || !o.classList.contains('pkx') || !pack || pack.classList.contains('torn') || pack.classList.contains('pkx-open')) return abcPmTearBase.apply(this,arguments);
  pack.classList.add('pkx-open'); pack.classList.remove('pkx-idle','pkx-in'); ABC_CHIP.play('shake');
  const self=this, args=arguments;
  setTimeout(function(){ if(!pack.isConnected) return; ABC_CHIP.play('burst'); pack.classList.add('pkx-burst');
    const f=o.querySelector('.pkx-flash'); if(f && f.animate) f.animate([{opacity:0},{opacity:0.9},{opacity:0.5},{opacity:0}],{duration:300,easing:'steps(4)',fill:'forwards'});
    try{ const b=pack.getBoundingClientRect(), sc=4, size=PXN*sc, L=abcPxLayer({left:b.left+b.width/2-size/2,top:b.top+b.height*0.3-size/2,width:size,height:size},9995);
      abcPxSprite(L,'lensflare',sc,size/2,size/2); document.body.appendChild(L); setTimeout(function(){ L.remove(); },1100); }catch(e){}
    abcPmTearBase.apply(self,args);
    const h=o.querySelector('.pkr-hint'), ht=abcPxText('TAP EACH CARD - CHASE CARD IS LAST',PXC.cream);
    setTimeout(function(){ if(h && ht && h.isConnected) h.innerHTML='<img alt="Tap each card to flip it. The chase card is last." src="'+ht.url+'" style="width:'+(ht.w*2)+'px;height:'+(ht.h*2)+'px">'; },440);
  },380);
};
function abcPmFlipFx(i){
  const o=document.getElementById('packOverlay'); if(!o||!o.classList.contains('pkx')) return;
  const rc=o.querySelector('.pkr-card[data-scrim="packflip:'+i+'"]'); if(!rc) return;
  ABC_CHIP.play('flip');
  if(rc.classList.contains('feat')){ setTimeout(function(){ if(!rc.isConnected) return; ABC_CHIP.play('rare');
    try{ const b=rc.getBoundingClientRect(), sc=3, size=PXN*sc, L=abcPxLayer({left:b.left+b.width/2-size/2,top:b.top+b.height/2-size/2,width:size,height:size},9996);
      abcPxSprite(L,'crit',sc,size/2,size/2); abcPxPop(L,'CHASE CARD!',PXC.gold2,2,12); document.body.appendChild(L); setTimeout(function(){ L.remove(); },1300); }catch(e){} },420); }
}
const abcPmFlipBase=packFlip;
packFlip=function(i){ const o=document.getElementById('packOverlay'), rc=o&&o.querySelector('.pkr-card[data-scrim="packflip:'+i+'"]'), was=rc&&rc.classList.contains('flipped');
  const r=abcPmFlipBase.apply(this,arguments); if(rc && !was && rc.classList.contains('flipped')) abcPmFlipFx(i); return r; };
const abcPmFlipAllBase=packFlipAll;
packFlipAll=function(){ const o=document.getElementById('packOverlay'); const r=abcPmFlipAllBase.apply(this,arguments);
  if(o && o.classList.contains('pkx')){ const cards=[...o.querySelectorAll('.pkr-card')]; cards.forEach(function(rc,k){ if(rc.classList.contains('flipped')) return;
      setTimeout(function(){ abcPmFlipFx(+String(rc.dataset.scrim).split(':')[1]); },k*170+20); }); }
  return r; };
if(typeof window!=='undefined') window.ABC_PMX={ chip:ABC_CHIP, turn:abcPmTurn, banner:abcPmBanner, all:abcPmAllFx, claimFx:abcPmClaimFx, pack:ABC_PMPACK, draw:abcPmPackDraw };
'''
CSS=r'''
/* fix_pixel_menu_fx */
/* ---- 1. pixel page turn: a paper sheet folds over in 7 hard frames, a dithered shadow fades in 4 ---- */
.mb-turn{display:none!important}
.pm-turn{position:fixed;inset:0;z-index:9001;pointer-events:none}
.pm-turn i{position:absolute;display:block}
.pm-sheet{background-color:#f3e8cd;background-image:repeating-linear-gradient(0deg,transparent 0 20px,rgba(122,46,34,.12) 20px 22px);
  transform-origin:left center;box-shadow:inset -5px 0 0 #d8c79e,inset -8px 0 0 #241f1b,inset 0 4px 0 #fffbe8}
.pm-turn.back .pm-sheet{transform-origin:right center;box-shadow:inset 5px 0 0 #d8c79e,inset 8px 0 0 #241f1b,inset 0 4px 0 #fffbe8}
.pm-shade{background:repeating-conic-gradient(rgba(27,20,16,.5) 0 25%,transparent 0 50%) 0 0/4px 4px;opacity:0}

/* ---- 2. challenge cues ---- */
#pmBanner{position:fixed;left:50%;top:12px;transform:translate(-50%,0);z-index:9500;pointer-events:none;background:#1b1410;border:3px solid #E3A92B;
  box-shadow:0 3px 0 #6e1d12,6px 6px 0 rgba(0,0,0,.4);padding:9px 16px;display:flex;flex-direction:column;align-items:center;gap:6px;max-width:94vw}
#pmBanner img,#pmAll img,.pkx img,.pm-trophy{display:block;image-rendering:crisp-edges;image-rendering:pixelated}
.pm-claimfx{z-index:9400!important}
.chs .chs-c{position:relative}
.chs .chs-c.pm-stamp{animation:pmStamp .8s steps(6) both}
.chs .chs-c.pm-stamp::after{content:"";position:absolute;inset:-4px;border:4px solid #ffd45e;pointer-events:none;animation:pmRing .8s steps(4) both}
@keyframes pmStamp{0%{transform:scale(1.04)}40%{transform:scale(.99)}100%{transform:none}}
@keyframes pmRing{0%{opacity:1}100%{opacity:0}}
.chs .chs-pill.pm-bump{animation:pmBump .6s steps(4)}
@keyframes pmBump{0%{transform:scale(1)}30%{transform:scale(1.22)}100%{transform:scale(1)}}
.chs .pm-pulse{animation:pmPulse 1s steps(2) infinite}
@keyframes pmPulse{50%{transform:scale(1.07)}}
#pmAll{position:fixed;inset:0;z-index:9998;display:flex;align-items:center;justify-content:center;cursor:pointer;
  background:rgba(18,12,7,.82) repeating-conic-gradient(rgba(0,0,0,.25) 0 25%,transparent 0 50%) 0 0/4px 4px}
#pmAll .pm-all-in{display:flex;flex-direction:column;align-items:center;gap:14px;padding:16px}
#pmAll .pm-trophy{background-repeat:no-repeat}
#pmAll .pm-all-ok{margin-top:6px;min-height:44px;padding:8px 22px;background:#E3A92B;color:#1b1410;border:3px solid #1b1410;border-radius:0;box-shadow:4px 4px 0 #000;
  font-family:var(--cond,'Anton',sans-serif);font-size:16px;letter-spacing:1px;cursor:pointer}
.pm-confetti{z-index:9999!important}

/* ---- 3. pixel booster pack ---- */
.pkr-ovl.pkx{background:rgba(18,12,7,.88) repeating-conic-gradient(rgba(0,0,0,.25) 0 25%,transparent 0 50%) 0 0/4px 4px}
.pkx .pkr-pack{width:192px;height:256px;aspect-ratio:auto;animation:none}
.pkx .pkr-pack .pkr-base,.pkx .pkr-pack .pkr-lid,.pkx .pkr-pack .pkr-edge{display:none!important}
.pkx .pkr-pack>i{position:absolute;display:block;pointer-events:none}
.pkx .pkx-body,.pkx .pkx-lid{inset:0;background-size:100% 100%;background-repeat:no-repeat;image-rendering:crisp-edges;image-rendering:pixelated}
.pkx .pkx-body{clip-path:inset(18.75% 0 0 0);z-index:7}
.pkx .pkx-lid{clip-path:inset(0 0 81.25% 0);z-index:9;transition:transform .5s steps(6),opacity .5s steps(3)}
.pkx .pkr-pack:not(.pkx-drawn) .pkx-body,.pkx .pkr-pack:not(.pkx-drawn) .pkx-lid{opacity:0}
.pkx .pkx-shine{inset:18.75% 6px 8px;z-index:8;overflow:hidden}
.pkx .pkx-shine::before{content:"";position:absolute;top:-10%;bottom:-10%;left:0;width:18px;background:rgba(255,251,232,.35);transform:translateX(-40px) skewX(-18deg);animation:pkxShine 2.6s steps(13) infinite}
@keyframes pkxShine{0%{transform:translateX(-40px) skewX(-18deg)}55%,100%{transform:translateX(220px) skewX(-18deg)}}
.pkx .pkx-rays{left:50%;top:22%;width:420px;height:420px;margin:-210px 0 0 -210px;z-index:1;border-radius:50%;opacity:0;transform:scale(.2);
  background:repeating-conic-gradient(rgba(255,239,107,.55) 0 9deg,transparent 9deg 24deg)}
.pkx .pkx-name{position:absolute;left:50%;top:-30px;transform:translateX(-50%);z-index:10}
.pkx .pkr-pack.pkx-in{animation:pkxDrop .7s steps(10) both}
@keyframes pkxDrop{0%{transform:translateY(-110vh)}55%{transform:translateY(0)}66%{transform:translateY(6px) scale(1.08,.9)}82%{transform:translateY(-10px) scale(.97,1.04)}100%{transform:none}}
.pkx .pkr-pack.pkx-idle{animation:pkxBob 1.2s steps(2) infinite}
@keyframes pkxBob{50%{transform:translateY(-5px)}}
.pkx .pkr-pack.pkx-open{animation:pkxShake .38s steps(6) both}
@keyframes pkxShake{0%{transform:none}20%{transform:translate(-5px,0) rotate(-3deg)}40%{transform:translate(5px,-2px) rotate(3deg)}60%{transform:translate(-4px,0) rotate(-2deg)}80%{transform:translate(4px,-1px) rotate(2deg)}100%{transform:scale(1.04)}}
.pkx .pkr-pack.pkx-burst .pkx-lid{transform:translate(40px,-220px) rotate(32deg);opacity:0}
.pkx .pkr-pack.pkx-burst .pkx-rays{animation:pkxRays .9s steps(7) forwards}
@keyframes pkxRays{0%{opacity:0;transform:scale(.2)}25%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(1.5) rotate(40deg)}}
.pkx .pkr-pack.gone{transition:opacity .45s steps(3),transform .45s steps(3)}
.pkx-flash{position:fixed;inset:0;background:#fffbe8;opacity:0;pointer-events:none;z-index:9994;display:block}
.pkx .pkr-card{transition:transform .6s steps(8),opacity .4s steps(3)}
.pkx .pkr-inner{transition:transform .48s steps(6)}
.pkx .pkr-face,.pkx .pkr-back{border-radius:4px}
.pkx .pkr-hint{animation:pkxBlink 1s steps(2) infinite}
.pkx .pkr-hint img{display:inline-block;vertical-align:middle}
@keyframes pkxBlink{50%{opacity:.35}}
.pkx .pkr-done,.pkx .pkr-flipall{border-radius:0;border:3px solid #1b1410;box-shadow:4px 4px 0 #000;min-height:40px}
.pkx .pkr-done{background:#E3A92B}
@media (prefers-reduced-motion:reduce){.pkx .pkx-shine::before,.pkx .pkr-hint,.chs .pm-pulse{animation:none}}
'''

SRC=os.path.join('src','game.src.html'); MARK='/* fix_pixel_menu_fx */'
def apply(s, TAG):
    if MARK in s: sys.exit(f'{TAG} Already applied -- nothing to do.')
    for need,who in [('function abcPxText(','fix_pixel_fx.py'),('PXD.confetti=','fix_pixel_fx4.py'),('function abcChClick(','fix_challenges.py'),('function abcChBanner(','fix_challenges.py'),('function abcMbCalm(','fix_menu_book.py'),('function packOverlayShow(','the booster-pack overlay')]:
        if need not in s: sys.exit(f'{TAG} ERROR: run {who} first. Nothing written.')
    for l,a in [('end of <head> styles',"</style>\n</head>"),('JS insertion point',"function fitBoard(){\n")]:
        if s.count(a)!=1: sys.exit(f'{TAG} ERROR: anchor "{l}" found {s.count(a)} times (expected 1). Nothing written.')
    s=s.replace("</style>\n</head>",CSS+"</style>\n</head>",1)
    s=s.replace("function fitBoard(){\n",JS+"\nfunction fitBoard(){\n",1)
    for need in [MARK,'const ABC_CHIP=','.pkx .pkr-pack{','function abcPmTurn(']:
        if need not in s: sys.exit(f'{TAG} ERROR: post-check failed ({need}). Nothing written.')
    return s

TAG='[pm_preview]'
if not os.path.exists(SRC): sys.exit(f'{TAG} ERROR: run from the repo root (src/game.src.html not found).')
s=apply(open(SRC,encoding='utf-8').read(),TAG)
A=json.load(open(os.path.join('assets','assets.json'),encoding='utf-8'))
out=re.sub(r'__ABCASSET_(\d+)__',lambda m:A.get('a'+m.group(1),''),s)
os.makedirs('dist',exist_ok=True); p=os.path.join('dist','ABC_pixelfx_preview.html'); open(p,'w',encoding='utf-8').write(out)
print(f'{TAG} wrote {p} ({len(out):,} bytes) -- src/ untouched.')
