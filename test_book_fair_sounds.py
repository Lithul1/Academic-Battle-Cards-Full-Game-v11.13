#!/usr/bin/env python3
"""Behavior tests for fix_book_fair_sounds.py, driven through the built game in Chromium.
   python3 test_book_fair_sounds.py dist/academic_battle_cards.html"""
import asyncio,sys,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(sys.argv[1]); R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:400]))
FAIR="(lf)=>{ const D=ABC_DEBUG; D.scrimOpen(); D.scrimStartKit('macbeth'); D.SCRIM.lf=lf; D.SCRIM.team[0].curHp=10; D.SCRIM.view='fair'; D.APP.screen='scrim'; D.render(); window.H=[]; ABC_FAIR.sound.onPlay((k,x)=>H.push(k+(k==='caw'?x:x?'+':''))); }"
TAP="s=>document.querySelector('[data-scrim=\"'+s+'\"]').click()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--autoplay-policy=user-gesture-required']); all_=[]
        async def new(gesture=True,**k):
            c=await b.new_context(viewport=dict(width=390,height=844),**k); g=await c.new_page(); g.er=[]; all_.append(g); g.on('pageerror',lambda e:g.er.append(str(e)[:300])); await g.goto(URL); await g.wait_for_timeout(1200); await g.evaluate("()=>{ const s=document.querySelector('.ti-skip'); s&&s.click(); }"); await g.evaluate(FAIR,30)
            if gesture: await g.mouse.click(195,60); await g.wait_for_timeout(300)
            await g.wait_for_timeout(1500); return g
        q=await new(False); await q.evaluate("()=>{ ABC_FAIR.play('caw'); }"); await q.wait_for_timeout(700); r=await q.evaluate("H"); ok('silent until the first tap, and no error',r==[],r)
        g=await new(); E=g.evaluate; H=lambda:E("H.filter(k=>k.indexOf('pop')<0)")
        async def take(tap,ms): await E("H.length=0"); await E(TAP,tap) if ':' in tap or tap=='tomap' else await E("k=>ABC_FAIR.play(k)",tap); await g.wait_for_timeout(ms); return await H()
        r=await take('fairbuy:healall',1500); ok('a purchase: one coin clink',r==['coin'],r)
        await E("()=>{ ABC_DEBUG.render(); ABC_DEBUG.render(); }"); r=await H(); ok('the screen redrawing does not repeat it',r==['coin'],r)
        r=await take('caw',900); ok('the raven: a double caw',r==['caw2'],r)
        r=await take('rummage',1200); ok('rummaging startles him: one caw',r==['caw1'],r)
        r=await take('lecture',900); ok('a lecture is quiet',r==[],r)
        await E("H.length=0"); await g.wait_for_timeout(8500); n=await E("H.filter(k=>k.indexOf('pop')===0).length"); ok('bubbles pop now and then, not all the time',1<=n<=7,n)
        await E("()=>{ ABC_DEBUG.SCRIM.lf=1; ABC_DEBUG.render(); }"); r=await take('fairno:healall',1000); ok('no funds: a caw and no coin',r==['caw1'],r)
        await E("document.getElementById('btnSfx').click()"); r=await take('caw',800); a=await E("H.length"); ok('sound button off: silence',r==[] and a==0,r); await E("document.getElementById('btnSfx').click()"); r=await take('caw',800); ok('sound button on: he is back',r==['caw2'],r)
        await E("()=>{ ABC_DEBUG.SCRIM.lf=9; ABC_DEBUG.render(); }"); r=await take('fairbuy:draft',1300); ok('the card draft: one coin',r==['coin'],r)
        await E("H.length=0"); await g.wait_for_timeout(2000); r=await E("H"); ok('nothing plays after leaving the fair',r==[],r)
        c=await new(reduced_motion='reduce'); await c.evaluate("H.length=0"); await c.evaluate(TAP,'fairbuy:healall'); await c.wait_for_timeout(700); r=await c.evaluate("H"); ok('reduced motion: the coin still plays, bubbles stay quiet',r==['coin'],r)
        ok('no page errors',not sum((x.er for x in all_),[]),[x.er for x in all_]); print(f'{sum(R)}/{len(R)} passed'); await b.close()
asyncio.run(main()); sys.exit(0 if all(R) else 1)
