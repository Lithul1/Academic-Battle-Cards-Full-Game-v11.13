#!/usr/bin/env python3
"""fix_book_fair_sounds.py -- soft sounds for Professor J. Scroll's Book Fair stall.

Run from the repo root:   python3 fix_book_fair_sounds.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak file this writes.
Needs:                    fix_book_fair_keeper.py first.

WHAT IT DOES
  * A coin clink when you buy something, a caw wherever Edgar says CAW!, and a soft pop for some of the ink bubbles.
  * They follow the game's sound button and effects volume. Nothing plays before your first tap.

WHAT IT TOUCHES
  One JS block and one small edit (the sound engine gets one more entry). No audio files, no other game sound changes.
"""
import os, sys, re, shutil, datetime
JS=r'''/* fix_book_fair_sounds */ /* ---- soft sounds for Professor J. Scroll's stall ----
   Made in code, no audio files. They go through the game's own effects channel (SFX.fair), so the sound button and the
   effects volume rule them, and nothing plays before the first tap. Each voice takes (audio context, output, start time, x). */
const BKS={ hear:null, last:-1e9, i:0, act:null, t:0 };
const BKS_V={
  /* a little "blip" that slides up, lower for a big bubble */
  pop:function(c,o,t,big){ const s=c.createOscillator(), g=c.createGain(), f=(big?300:520)*(.9+Math.random()*.25); s.type='sine'; s.frequency.setValueAtTime(f,t); s.frequency.exponentialRampToValueAtTime(f*2.3,t+.055); g.gain.setValueAtTime(.0001,t); g.gain.exponentialRampToValueAtTime(big?.17:.085,t+.007); g.gain.exponentialRampToValueAtTime(.0001,t+(big?.13:.085)); s.connect(g); g.connect(o); s.start(t); s.stop(t+.16); },
  /* two coins touching: thin metal partials that die away at different speeds */
  coin:function(c,o,t){ [[0,1,1],[.075,1.13,.75]].forEach(function(h){ [[2093,.1,.34],[3412,.062,.24],[5230,.036,.15],[6890,.02,.09]].forEach(function(p){ const s=c.createOscillator(), g=c.createGain(), a=t+h[0]; s.type='sine'; s.frequency.value=p[0]*h[1]; g.gain.setValueAtTime(.0001,a); g.gain.exponentialRampToValueAtTime(p[1]*h[2],a+.003); g.gain.exponentialRampToValueAtTime(.0001,a+p[2]); s.connect(g); g.connect(o); s.start(a); s.stop(a+p[2]+.02); }); }); },
  /* Edgar: a rough buzz pushed through a beak that opens and closes */
  caw:function(c,o,t,n){ for(let i=0;i<(n||2);i++){ const a=t+i*.33, d=.25-.03*i, k=1-.05*i, s=c.createOscillator(), r=c.createOscillator(), rg=c.createGain(), am=c.createGain(), g=c.createGain(), f1=c.createBiquadFilter(), f2=c.createBiquadFilter(), lp=c.createBiquadFilter(), m=c.createGain();
      s.type='sawtooth'; s.frequency.setValueAtTime(400*k,a); s.frequency.linearRampToValueAtTime(470*k,a+d*.25); s.frequency.linearRampToValueAtTime(330*k,a+d);
      r.type='triangle'; r.frequency.value=74; rg.gain.value=.45; am.gain.value=.55; r.connect(rg); rg.connect(am.gain);
      f1.type=f2.type='bandpass'; f1.Q.value=3.2; f2.Q.value=5; f1.frequency.setValueAtTime(800,a); f1.frequency.linearRampToValueAtTime(1250,a+d*.35); f1.frequency.linearRampToValueAtTime(900,a+d); f2.frequency.setValueAtTime(1900,a); f2.frequency.linearRampToValueAtTime(2350,a+d*.35); f2.frequency.linearRampToValueAtTime(1800,a+d); lp.type='lowpass'; lp.frequency.value=3600; m.gain.value=.6;
      g.gain.setValueAtTime(.0001,a); g.gain.exponentialRampToValueAtTime(.34*k,a+.025); g.gain.setValueAtTime(.34*k,a+d*.55); g.gain.exponentialRampToValueAtTime(.0001,a+d);
      s.connect(am); am.connect(f1); am.connect(f2); f1.connect(g); f2.connect(m); m.connect(g); g.connect(lp); lp.connect(o); s.start(a); r.start(a); s.stop(a+d+.02); r.stop(a+d+.02); } }
};
function bkSound(k,x){ try{ if(SFX.fair(function(c,o){ BKS_V[k](c,o,c.currentTime+.005,x); })&&BKS.hear) BKS.hear(k,x); }catch(e){} }
/* when each action makes its sound (ms in): the coins on a purchase, the raven where the picture says CAW! */
const BKS_CUE={ purchase:[[0,'coin']], deal:[[0,'coin']], broke:[[570,'caw',1]], caw:[[180,'caw',2]], rummage:[[650,'caw',1]] };
{ const play=bkPlay, draw=bkDraw, bub=bkBubbles;
  bkPlay=function(k){ const still=bkCalm(); BKS.act=still?null:k; BKS.i=0; const r=play.apply(this,arguments), q=BKS_CUE[k]; if(BK.on&&q&&k!=='rummage'&&still) bkSound(q[0][1],q[0][2]); else bkCue(); return r; };
  bkDraw=function(){ bkCue(); return draw.apply(this,arguments); };
  /* most bubbles pop silently; a big one always blips, a small one now and then */
  bkBubbles=function(){ const r=bub.apply(this,arguments); BK.bub.forEach(function(b){ if(b.t<b.life||b.snd) return; b.snd=1; if(b.g||(BK.clock-BKS.last>1500&&Math.random()<.5)){ BKS.last=BK.clock; bkSound('pop',!!b.g); } }); return r; }; }
function bkCue(){ const q=BK.on&&BK.act===BKS.act&&BKS_CUE[BK.act]; while(q&&BKS.i<q.length&&BK.t>=q[BKS.i][0]){ const x=q[BKS.i++]; if(BK.t-x[0]<400) bkSound(x[1],x[2]); } }
if(typeof window!=='undefined'){ window.ABC_FAIR.sound={ voices:BKS_V, play:bkSound, onPlay:function(f){ BKS.hear=f; } }; }'''
EDITS=[('SFX exports', '  return { unlock, attack, block, heal, status, ko, attach,', "  return { fair:function(f){ if(!sfxOn||!ctx||ctx.state!=='running') return false; f(ctx,sfxGain); return true; }, unlock, attack, block, heal, status, ko, attach,", 1)]
TAG='[fix_book_fair_sounds]'; MARK='/* fix_book_fair_sounds */'; SRC=os.path.join('src','game.src.html'); AT='function menuScreen(){\n'
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if MARK in s: die('Already applied -- nothing to do.')
if '/* fix_book_fair_keeper */' not in s: die('ERROR: run fix_book_fair_keeper.py first. Nothing written.')
if s.count(AT)!=1: die('ERROR: insertion point not found exactly once. Nothing written.')
if s.index(AT)<s.index('window.ABC_FAIR={'): die('ERROR: fix_book_fair_keeper sits after the insertion point. Nothing written.')
for fn in ('bkPlay','bkDraw','bkBubbles','bkCalm'):
    if len(re.findall(r'(?<![\w.])function %s\('%fn,s))!=1: die('ERROR: %s() not found exactly once. Nothing written.'%fn)
new=s
for name,a,b,n in EDITS:
    if new.count(a)!=n: die('ERROR: anchor "%s" found %d times (expected %d). Nothing written.'%(name,new.count(a),n))
    new=new.replace(a,b)
new=new.replace(AT,JS+'\n'+AT,1)
if new.count(MARK)!=1: die('ERROR: post-check failed. Nothing written.')
bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print(TAG+' Applied.'); print(TAG+' Backup: '+bak); print(TAG+' Next: python3 build.py')
