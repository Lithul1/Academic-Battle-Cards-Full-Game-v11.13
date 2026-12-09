import asyncio, os, pathlib
_ROOT = pathlib.Path(__file__).resolve().parents[2]
URL = (pathlib.Path(os.environ.get('ABC_STUB', _ROOT / 'dist' / 'stub.html')).resolve()).as_uri()
_CHROME = os.environ.get('ABC_CHROME')
def _launch_kw(): return {'executable_path': _CHROME} if _CHROME else {}
from playwright.async_api import async_playwright
R=[]; ok=lambda n,c: R.append(('PASS' if c else 'FAIL')+'  '+n)
SHOT=os.environ.get('LS_SHOTS')
SETUP="""(()=>{ const D=ABC_DEBUG,S=D.S; D.freeze(); D.busy=false; S.turn='you'; S.phase='strategize';
  const a=JSON.parse(JSON.stringify(DATA.crits.find(x=>/marx/i.test(x.name))||DATA.crits[0])); a.cat='crit';
  const b=JSON.parse(JSON.stringify(DATA.crits.find(x=>/reader/i.test(x.name))||DATA.crits[1])); b.cat='crit'; b._new=false;
  S.you.crit=a; S.you.critTurn={}; S.you.hand.unshift(b); D.render(); return [a.name,b.name]; })()"""
async def fresh(b,w,h,touch=False):
  pg=await b.new_page(viewport={'width':w,'height':h},has_touch=touch,is_mobile=touch); pg._e=[]; pg.on('pageerror',lambda e: pg._e.append(str(e)))
  await pg.goto(URL); await pg.wait_for_timeout(1000)
  await pg.evaluate("localStorage.setItem('abc_speed','instant'); ABC_DEBUG.APP.drawnMode=false; ABC_DEBUG.startBattle()"); await pg.wait_for_timeout(3000); return pg
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(**_launch_kw())
    for w,h,touch,tag in [(1280,800,False,'desk'),(390,844,True,'phone')]:
      pg=await fresh(b,w,h,touch); old,new=await pg.evaluate(SETUP)
      hc=await pg.evaluate("(()=>{ const e=document.querySelector('#game .hand .hc.crit[data-idx=\"0\"]'); return e?[e.classList.contains('playable'), e.textContent.includes('Tap to swap'), !document.body.textContent.includes('A Lens is already active')]:null; })()")
      ok(f'{tag} a Lens in hand stays lit and reads "Tap to swap" while another is active ({hc})', hc and all(hc))
      await pg.evaluate("ABC_DEBUG.S._handView=0; ABC_DEBUG.render()"); await pg.wait_for_timeout(250)
      r=await pg.evaluate("(()=>{ const btn=document.querySelector('.hv2-play'); const n=document.querySelector('.hv2-note'); return [!!btn && !btn.disabled, btn&&btn.textContent, n&&n.textContent]; })()")
      ok(f'{tag} card view: Swap is enabled and the note names the Lens to be archived ({r[1]}; {(r[2] or "")[:60]})', r[0] and 'Swap' in r[1] and old in (r[2] or ''))
      if SHOT: await pg.screenshot(path=SHOT+f'_{tag}.png')
      g0=await pg.evaluate("ABC_DEBUG.S.you.grave.length")
      n0=await pg.evaluate(f"ABC_DEBUG.S.you.hand.filter(c=>c.cat==='crit'&&c.name==={new!r}).length")
      await pg.click('.hv2-play'); await pg.wait_for_timeout(400)
      pk=await pg.evaluate("document.querySelectorAll('.pick-opt').length")
      if pk: await pg.click('.pick-opt[data-pick="ATTACK"]'); await pg.wait_for_timeout(500)
      r=await pg.evaluate(f"(()=>{{ const P=ABC_DEBUG.S.you; return [P.crit&&P.crit.name, P.discard.some(c=>c.name==={old!r}), P.hand.filter(c=>c.cat==='crit'&&c.name==={new!r}).length, P.grave.length]; }})()")
      ok(f'{tag} Swap (after Reader-Response names its type) equips {new}, archives {old} (discard + archive marker), and removes that copy from hand ({r}; copies before {n0})', r[0]==new and r[1] and r[2]==n0-1 and r[3]==g0+1)
      ok(f'{tag} no page errors', not pg._e); await pg.close()
    # drag a Lens onto the slot while one is active
    pg=await fresh(b,1280,800); old,new=await pg.evaluate(SETUP); await pg.wait_for_timeout(150)
    ok('a Lens is draggable while another is active', await pg.evaluate("ABC_DDX&&ABC_DDX.kind?ABC_DDX.kind(ABC_DEBUG.S.you.hand[0])==='lens':true"))
    a=await pg.evaluate("""(()=>{ const el=document.querySelector('#game .hand .hc.crit[data-idx="0"]'); const r=el.getBoundingClientRect();
      for(const fy of [0.35,0.2,0.5]) for(const fx of [0.1,0.25,0.5,0.75]){ const x=r.left+r.width*fx,y=r.top+r.height*fy,h=document.elementFromPoint(x,y); if(h&&h.closest('.hc')===el) return [x,y]; } return [r.left+12,r.top+r.height*.35]; })()""")
    t=await pg.evaluate("(()=>{ const e=document.querySelector('#game .you-side .lenschip')||document.querySelector('#game .lenschip'); const r=e.getBoundingClientRect(); return [r.left+r.width/2,r.top+r.height/2]; })()")
    await pg.mouse.move(*a); await pg.mouse.down(); await pg.mouse.move(a[0]+10,a[1]-10)
    for k in range(1,9): await pg.mouse.move(a[0]+(t[0]-a[0])*k/8, a[1]+(t[1]-a[1])*k/8); await pg.wait_for_timeout(16)
    await pg.wait_for_timeout(80)
    chips=await pg.evaluate("[...document.querySelectorAll('.dd-chip')].map(c=>c.textContent).join('|')")
    await pg.mouse.up(); await pg.wait_for_timeout(400)
    if await pg.evaluate("document.querySelectorAll('.pick-opt').length"): await pg.click('.pick-opt[data-pick="BLOCK"]'); await pg.wait_for_timeout(500)
    r=await pg.evaluate("[ABC_DEBUG.S.you.crit&&ABC_DEBUG.S.you.crit.name, ABC_DEBUG.S.you.crit&&ABC_DEBUG.S.you.crit.declared]")
    ok(f'dragging it onto the Lens slot swaps ("{chips}" → {r})', 'Swap Lens' in chips and r[0]==new and r[1]=='BLOCK')
    ok('no page errors (drag)', not pg._e); await pg.close()
    # no Lens active: unchanged
    pg=await fresh(b,1280,800); await pg.evaluate(SETUP); await pg.evaluate("ABC_DEBUG.S.you.crit=null; ABC_DEBUG.S._handView=0; ABC_DEBUG.render()"); await pg.wait_for_timeout(200)
    ok('with no Lens active the view still reads Play, with no swap note', await pg.evaluate("/Play/.test(document.querySelector('.hv2-play').textContent) && !document.querySelector('.hv2-note')"))
    ok('no page errors (plain)', not pg._e); await pg.close()
    await b.close()
  print('\n'.join(R)); fails=sum(1 for x in R if x.startswith('FAIL')); print(f'\n{len(R)-fails}/{len(R)} passed'); raise SystemExit(1 if fails else 0)
asyncio.run(main())
