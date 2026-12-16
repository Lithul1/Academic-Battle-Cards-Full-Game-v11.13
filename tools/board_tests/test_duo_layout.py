import asyncio, os, pathlib
_ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = (pathlib.Path(os.environ.get('ABC_STUB', _ROOT / 'dist' / 'stub.html')).resolve()).as_uri()
_CHROME = os.environ.get('ABC_CHROME')
def _launch_kw(): return {'executable_path': _CHROME} if _CHROME else {}
from playwright.async_api import async_playwright
R=[]; ok=lambda n,c: R.append(('PASS' if c else 'FAIL')+'  '+n)
SHOT=os.environ.get('DUO_SHOTS')
LENS="""(()=>{const D=ABC_DEBUG,S=D.S; D.freeze&&D.freeze(); const L=n=>{const c=JSON.parse(JSON.stringify(DATA.crits.find(x=>x.name.includes(n))));c.cat='crit';return c;};
 S.you.crit=L('Reader'); S.opp.crit=L('Marxist'); S.turn='you'; S.phase='strategize'; D.busy=false; D.render(); })()"""
GEOM="""(()=>{const st=document.querySelector('.abc-stage'), b=document.body.classList, sr=st.getBoundingClientRect(), k=parseFloat(st.style.getPropertyValue('--abc-k'))||1;
 const R=e=>{const r=e.getBoundingClientRect();return {l:(r.left-sr.left)/k,t:(r.top-sr.top)/k,r:(r.right-sr.left)/k,b:(r.bottom-sr.top)/k,w:r.width/k,h:r.height/k};};
 const vis=e=>{const cs=getComputedStyle(e);return cs.display!=='none'&&cs.visibility!=='hidden'&&e.getBoundingClientRect().width>0;};
 const sel='.tb-btns,.logtoggle,.side .side-meta,.side .bench,.side .char,.side .piles,.side .lenschip,.phasehud,.actions';
 const items=[...st.querySelectorAll(sel)].filter(vis).map(e=>Object.assign({n:(e.closest('.opp-side')?'opp ':e.closest('.you-side')?'you ':'')+e.className.toString().split(' ')[0]},R(e)));
 const off=items.filter(i=>i.l<-1||i.t<-1||i.r>st.offsetWidth+1||i.b>st.offsetHeight+1).map(i=>i.n);
 const big=['side-meta','bench','char','piles','lenschip','actions','tb-btns','logtoggle'];
 const cand=items.filter(i=>big.includes(i.n.split(' ').pop()));
 const hit=[];for(let a=0;a<cand.length;a++)for(let c=a+1;c<cand.length;c++){const A=cand[a],B=cand[c];const ix=Math.min(A.r,B.r)-Math.max(A.l,B.l),iy=Math.min(A.b,B.b)-Math.max(A.t,B.t);if(ix>3&&iy>3)hit.push(A.n+' × '+B.n);}
 const fs=document.querySelector('.tb-btns .abc-fsbtn'); if(fs&&vis(fs)){const F=R(fs);cand.forEach(i=>{if(i.n.endsWith('side-meta')||i.n.endsWith('lenschip')){const ix=Math.min(F.r,i.r)-Math.max(F.l,i.l),iy=Math.min(F.b,i.b)-Math.max(F.t,i.t);if(ix>3&&iy>3)hit.push('fullscreen × '+i.n);}});}
 return {cls:[...b].filter(c=>c.startsWith('abc-')).join(' '), w:st.offsetWidth, h:st.offsetHeight, k, sw:Math.round(sr.width), sh:Math.round(sr.height), off, hit,
   tilt:b.contains('abc-tilt'), ph:R(document.querySelector('.phasehud'))};})()"""
async def boot(b,w,h,q=''):
  pg=await b.new_page(viewport={'width':w,'height':h},has_touch=True,is_mobile=True); pg._e=[]; pg.on('pageerror',lambda e: pg._e.append(str(e)))
  await pg.goto(URL+q); await pg.wait_for_timeout(1000)
  await pg.evaluate("localStorage.setItem('abc_speed','instant'); ABC_DEBUG.APP.drawnMode=false; ABC_DEBUG.startBattle()"); await pg.wait_for_timeout(3200)
  await pg.evaluate(LENS); await pg.wait_for_timeout(400); return pg
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(**_launch_kw())
    # ---- each posture, at full size and with Safari's bars taking some height ----
    for tag,w,h,want,W,H in [('cover',466,678,'c',466,678),('cover · Safari bars',466,600,'c',466,678),('open sideways',890,626,'l',890,626),('open sideways · Safari bars',890,556,'l',890,626),
                             ('open upright',626,890,'p',626,890),('open upright · Safari bars',626,800,'p',626,890)]:
      pg=await boot(b,w,h); g=await pg.evaluate(GEOM)
      k=min(w/W,h/H)
      ok(f'{tag} {w}×{h}: Duo posture "{want}", {W}×{H} stage scaled {k:.3f} to fit ({g["cls"]}; k {g["k"]})', ('abc-duo-'+want) in g['cls'] and 'abc-phone' in g['cls'] and g['w']==W and g['h']==H and abs(g['k']-k)<0.002 and not g['tilt'])
      ok(f'{tag}: every board part on the stage and none overlapping ({g["off"]} / {g["hit"]})', not g['off'] and not g['hit'])
      if want in 'lp':
        if want=='l': mid=W/2; inband=g['ph']['l']<=mid<=g['ph']['r']
        else: mid=H/2; inband=g['ph']['t']<=mid<=g['ph']['b']
        ok(f'{tag}: the phase spine lies on the hinge ({g["ph"]})', inband)
        clash=await pg.evaluate(f"""(()=>{{const st=document.querySelector('.abc-stage'),sr=st.getBoundingClientRect(),k=parseFloat(st.style.getPropertyValue('--abc-k'))||1;const out=[];
          document.querySelectorAll('.abc-stage button,.abc-stage .hc,.abc-stage .bench-mini,.abc-stage .side .char,.abc-stage .pc-move,.abc-stage .deckstack,.abc-stage .discardpile,.abc-stage .lenschip').forEach(e=>{{
            if(e.closest('.phasehud'))return; const r=e.getBoundingClientRect(); if(!r.width)return; const a='{'x' if want=='l' else 'y'}';
            const lo=(a==='x'?(r.left-sr.left):(r.top-sr.top))/k, hi=(a==='x'?(r.right-sr.left):(r.bottom-sr.top))/k, m={(W/2 if want=='l' else H/2)};
            if(hi>m-16&&lo<m+16) out.push(e.className.toString().slice(0,30)); }}); return out; }})()""")
        ok(f'{tag}: nothing to tap within 16 pt of the hinge ({clash[:4]})', not clash)
      if SHOT and 'Safari' not in tag: await pg.screenshot(path=f'{SHOT}_{want}.png')
      # a real tap on the action button works through the scaled stage
      t0=await pg.evaluate("ABC_DEBUG.S.phase")
      btn=await pg.query_selector('.actions .bigbtn')
      if btn: await btn.tap(); await pg.wait_for_timeout(600)
      t1=await pg.evaluate("ABC_DEBUG.S.phase")
      ok(f'{tag}: tapping the action button works ({t0} → {t1})', btn is not None and t1!=t0)
      ok(f'{tag}: no page errors', not pg._e); await pg.close()
    # ---- every kind of card opened sideways reads on the right page, clear of the fold ----
    pg=await boot(b,890,626)
    hc=await pg.query_selector('.hand .hc'); await hc.tap(); await pg.wait_for_timeout(500)
    ok('open sideways: tapping a hand card opens the card view', await pg.evaluate("!!document.querySelector('.modal-bg .hand-view')"))
    await pg.evaluate("ABC_DEBUG.S._handView=null; ABC_DEBUG.render()")
    for kind,js in [('Lens',"(()=>{const c=JSON.parse(JSON.stringify(DATA.crits[0]));c.cat='crit';c._new=false;return c;})()"),('Bookmark',"(()=>{const c=JSON.parse(JSON.stringify(DATA.bookmarks[0]));c.cat='bookmark';c._new=false;return c;})()"),('trivia',None)]:
      if js: await pg.evaluate(f"ABC_DEBUG.S.you.hand.unshift({js})")
      else: await pg.evaluate("(()=>{const H=ABC_DEBUG.S.you.hand,i=H.findIndex(c=>c.cat==='abc'); H.unshift(H.splice(i,1)[0]);})()")
      await pg.evaluate("ABC_DEBUG.S._handView=0; ABC_DEBUG.render()"); await pg.wait_for_timeout(450)
      r=await pg.evaluate("(()=>{const m=document.querySelector('.modal-bg'),v=m&&m.querySelector('.hand-view');if(!v)return null;let l=9e9,rr=0,bt=0;[v].concat([...v.querySelectorAll('*')]).forEach(e=>{const q=e.getBoundingClientRect();if(q.width){l=Math.min(l,q.left);rr=Math.max(rr,q.right);bt=Math.max(bt,q.bottom);}});return [Math.round(m.getBoundingClientRect().left),Math.round(l),Math.round(rr),Math.round(bt),!!v.querySelector('.hv2-b')];})()")
      ok(f'open sideways: a {kind} card view sits wholly on the right page, clear of the fold and the screen edge ({r})', r and r[0]>=445 and r[1]>=445+16 and r[2]<=890 and r[3]<=626 and r[4])
      if SHOT: await pg.screenshot(path=f'{SHOT}_l_view_{kind}.png')
      await pg.evaluate("ABC_DEBUG.S._handView=null; ABC_DEBUG.render()")
    await pg.close()
    for w,h in [(466,678),(626,890)]:
      pg=await boot(b,w,h); hc=await pg.query_selector('.hand .hc'); await hc.tap(); await pg.wait_for_timeout(500)
      ok(f'{w}×{h}: a hand card opens as on a phone (full screen)', await pg.evaluate("(()=>{const m=document.querySelector('.modal-bg');return !!m&&m.getBoundingClientRect().left<=1;})()"))
      await pg.close()
    # ---- unfold and fold mid-game: layout follows, the match does not reset ----
    pg=await boot(b,466,678)
    await pg.evaluate("window.__S=ABC_DEBUG.S; window.__H=ABC_DEBUG.S.you.hand.map(c=>c.name).join('|')")
    seq=[]
    for w,h,want in [(890,626,'l'),(626,890,'p'),(466,678,'c'),(390,844,'')]:
      await pg.set_viewport_size({'width':w,'height':h}); await pg.wait_for_timeout(600)
      c=await pg.evaluate("[...document.body.classList].filter(c=>c.startsWith('abc-duo-')).join('')")
      seq.append((want,c))
    same=await pg.evaluate("window.__S===ABC_DEBUG.S && window.__H===ABC_DEBUG.S.you.hand.map(c=>c.name).join('|') && !!ABC_DEBUG.S.you.crit")
    ok(f'fold / unfold / rotate switches posture live and keeps the match ({seq})', all((('abc-duo-'+a) if a else '')==c for a,c in seq) and same)
    ok('no page errors (posture changes)', not pg._e); await pg.close()
    # ---- every other device keeps its layout ----
    for w,h,mode in [(390,844,'phone'),(430,932,'phone'),(820,1180,'phone'),(1280,720,'desk'),(1280,800,'desk'),(1024,768,'desk'),(1600,900,'desk')]:
      pg=await boot(b,w,h); g=await pg.evaluate(GEOM)
      exp=(390,844) if mode=='phone' else (1280,720)
      ok(f'{w}×{h}: no Duo layout; {mode} stage as before ({g["cls"]}; {g["w"]}×{g["h"]})', 'abc-duo' not in g['cls'] and (g['w'],g['h'])==exp)
      await pg.close()
    # ---- test switches: ?duo=, localStorage, classic escape hatch ----
    pg=await boot(b,1280,800,'?duo=l'); g=await pg.evaluate(GEOM)
    ok(f'?duo=l on a desktop window shows the sideways layout ({g["cls"]}, {g["sw"]}×{g["sh"]})', 'abc-duo-l' in g['cls'] and g['w']==890)
    await pg.close()
    pg=await boot(b,466,678,'?duo=off'); g=await pg.evaluate(GEOM)
    ok(f'?duo=off on a cover-sized window falls back to the phone stage ({g["cls"]})', 'abc-duo' not in g['cls'] and g['w']==390)
    await pg.close()
    pg=await boot(b,1280,800); await pg.evaluate("localStorage.setItem('abc_duo','p'); dispatchEvent(new Event('resize'))"); await pg.wait_for_timeout(600); g=await pg.evaluate(GEOM)
    ok(f'localStorage abc_duo=p forces the upright layout ({g["cls"]})', 'abc-duo-p' in g['cls'])
    await pg.evaluate("localStorage.removeItem('abc_duo'); localStorage.setItem('abc_layout','classic')"); await pg.set_viewport_size({'width':466,'height':678}); await pg.wait_for_timeout(600)
    ok('the classic-board escape hatch still wins on a Duo', await pg.evaluate("!document.body.classList.contains('abc-duo') && !document.body.classList.contains('abc-arena')"))
    await pg.evaluate("localStorage.removeItem('abc_layout')"); ok('no page errors (switches)', not pg._e); await pg.close()
    await b.close()
  print('\n'.join(R)); fails=sum(1 for x in R if x.startswith('FAIL')); print(f'\n{len(R)-fails}/{len(R)} passed'); raise SystemExit(1 if fails else 0)
asyncio.run(main())
