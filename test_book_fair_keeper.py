#!/usr/bin/env python3
"""Behavior tests for fix_book_fair_keeper.py, driven through the built game in Chromium.
   python3 test_book_fair_keeper.py dist/academic_battle_cards.html"""
import asyncio,sys,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(sys.argv[1]); R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:400]))
FAIR="(lf)=>{ const D=ABC_DEBUG; D.scrimOpen(); D.scrimStartKit('macbeth'); D.SCRIM.lf=lf; D.SCRIM.team[0].curHp=10; D.SCRIM.view='fair'; D.APP.screen='scrim'; D.render(); }"
TAP="s=>document.querySelector('[data-scrim=\"'+s+'\"]').click()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); all_=[]
        async def new(vw=390,vh=844,lf=20,**k):
            ph=vw<500; c=await b.new_context(viewport=dict(width=vw,height=vh),is_mobile=ph,has_touch=ph,**k); g=await c.new_page(); g.er=[]; all_.append(g); g.on('pageerror',lambda e:g.er.append(str(e)[:300])); await g.goto(URL); await g.wait_for_timeout(1200); await g.evaluate("()=>{ const s=document.querySelector('.ti-skip'); s&&s.click(); }"); await g.evaluate(FAIR,lf); await g.wait_for_function("ABC_FAIR.state().act==='enter'||document.body.classList.contains('calm-fx')||matchMedia('(prefers-reduced-motion:reduce)').matches",timeout=8000); return g
        g=await new(); E=g.evaluate; st=lambda:E("ABC_FAIR.state()"); lf=lambda:E("ABC_DEBUG.SCRIM.lf"); view=lambda:E("ABC_DEBUG.SCRIM.view")
        ok('he greets you',(await st())['act']=='enter')
        r=await E("()=>[document.querySelector('[data-scrim=tomap]').getBoundingClientRect().bottom<=innerHeight,document.documentElement.scrollWidth<=innerWidth,[...document.querySelectorAll('.rest-opt')].every(e=>e.getBoundingClientRect().height>=44)]"); ok('phone: every offer and Leave fit on one screen, 44px or taller',all(r),r)
        await g.wait_for_timeout(2600); r=await st(); ok('then he settles and blows bubbles',r['act'] is None and r['bubbles']>0,r)
        r=await E("()=>{ const a=document.querySelector('.bk-st'); ABC_DEBUG.render(); ABC_DEBUG.render(); return Promise.resolve().then(()=>[a===document.querySelector('.bk-st'),document.querySelectorAll('.bk-st').length]); }"); ok('the same stall survives the game redrawing the screen',r==[True,1],r)
        hp=await E("ABC_DEBUG.SCRIM.team[0].curHp"); await E(TAP,'fairbuy:healall'); r=[await lf(),await E("ABC_DEBUG.SCRIM.team[0].curHp")-hp,(await st())['act']]; ok('recovery: 3 fees, 25 HP, right away, and he tosses a book',r==[17,25,'purchase'],r)
        r=await E("()=>{ const t=document.querySelector('#toast').getBoundingClientRect(), s=document.querySelector('.bk-st').getBoundingClientRect(); return [t.bottom,s.top]; }"); await g.wait_for_timeout(400); r=await E("()=>{ const t=document.querySelector('#toast').getBoundingClientRect(), s=document.querySelector('.bk-st').getBoundingClientRect(); return [t.bottom,s.top]; }"); ok('the purchase message does not cover the stall',r[0]<=r[1],r)
        ip=await E("ABC_DEBUG.META.ip||0"); await E(TAP,'fairbuy:ip'); r=[await lf(),await E("ABC_DEBUG.META.ip")-ip]; ok('annotations: 4 fees, +10 Intellect Points',r==[13,10],r)
        await E(TAP,'fairno:revive'); r=[await lf(),(await st())['act'],await g.inner_text('.bk-st p')]; ok('tutoring with nobody down: he says so, no charge',r[:2]==[13,'broke'] and 'standing' in r[2],r)
        await E("()=>{ ABC_DEBUG.SCRIM.team[0].curHp=0; ABC_DEBUG.render(); }"); await E(TAP,'fairbuy:revive'); r=[await lf(),await E("ABC_DEBUG.SCRIM.team[0].curHp>0")]; ok('tutoring revives for 6',r==[7,True],r)
        await E(TAP,'fairbuy:draft'); r=[await view(),await lf(),(await st())['wait']]; ok('the draft waits for the deal',r==['fair',7,True],r); await g.wait_for_timeout(1300); r=[await view(),await lf(),await E("(ABC_DEBUG.SCRIM.draft||[]).length>=2"),(await st())['on']]; ok('then opens, charged once, stall gone',r==['archives',2,True,False],r)
        await E("()=>{ const D=ABC_DEBUG; D.SCRIM.draft=null; D.SCRIM.view='fair'; D.render(); }"); await g.wait_for_timeout(300)
        r=await E("[...document.querySelectorAll('.rest-opt')].map(e=>e.dataset.scrim)"); ok('with 2 fees nothing can be bought',r==['fairno:healall','fairno:draft','fairno:revive','fairno:ip','tomap'],r)
        await E(TAP,'fairno:healall'); r=[await lf(),(await st())['act']]; ok('a tap on one makes him grumble, no charge',r==[2,'broke'],r)
        await E("ABC_DEBUG.handleScrim('fairbuy:healall')"); ok('the game still refuses a purchase you cannot afford',await lf()==2)
        await E(TAP,'tomap'); a=[await view(),(await st())['act']]; await g.wait_for_timeout(1200); r=[await view(),await st()]; ok('leaving: he waves, then the map, and drawing stops',a==['fair','leave'] and r[0]=='map' and not r[1]['on'] and not r[1]['raf'],[a,r])
        await E("()=>{ const D=ABC_DEBUG; D.SCRIM.view='fair'; D.render(); }"); await g.wait_for_timeout(200); await E(TAP,'tomap'); await E(TAP,'tomap'); ok('a second tap skips the wave',await view()=='map')
        await E("()=>{ const D=ABC_DEBUG; D.SCRIM.lf=9; D.SCRIM.view='fair'; D.render(); }"); await g.wait_for_timeout(200); await E(TAP,'fairbuy:draft'); await E(TAP,'fairbuy:draft'); await g.wait_for_timeout(1200); ok('a double tap on the draft charges once',await lf()==4,await lf())
        await E("()=>{ const D=ABC_DEBUG; D.SCRIM.view='fair'; D.render(); }"); await g.wait_for_timeout(200); await E(TAP,'tomap'); await E("()=>{ ABC_DEBUG.APP.screen='menu'; ABC_DEBUG.render(); }"); await g.wait_for_timeout(1200); r=[await E("ABC_DEBUG.APP.screen"),await st()]; ok('leaving by another way never drags you back',r[0]=='menu' and not r[1]['raf'],r)
        await E(FAIR,20); await g.wait_for_timeout(300); await g.locator('.bk-st canvas').click(position=dict(x=130,y=80)); a=(await st())['act']; await g.locator('.bk-st canvas').click(position=dict(x=265,y=80)); r=[a,(await st())['act']]; ok('tapping him or the raven gets a remark',r[0] in('lecture','rummage') and r[1]=='caw',r)
        # austerity oath still sees purchases
        r=await E("()=>{ const S=ABC_DEBUG.SCRIM; S.quest={oath:'austerity'}; ABC_DEBUG.handleScrim('fairbuy:healall'); return JSON.stringify(S.quest); }"); ok('the Oath of Austerity still notices a purchase',r!='{"oath":"austerity"}',r)
        d=await new(1280,800); r=await d.evaluate("()=>[ABC_FAIR.state().wide,document.querySelector('[data-scrim=tomap]').getBoundingClientRect().bottom<=innerHeight]"); ok('computer: the wide stall, Leave on screen',r==[True,True],r)
        for n,k,c in(('Calm effects',{},"()=>{ ABC_DEBUG.META.calmFx=true; ABC_DEBUG.applyCalmFx(); }"),('reduced motion',dict(reduced_motion='reduce'),"()=>0")):
            q=await new(**k); await q.evaluate(c); await q.wait_for_timeout(2300); r=await q.evaluate("()=>{ const c=document.querySelector('.bk-st canvas'), a=c.toDataURL(); return new Promise(d=>setTimeout(()=>d([a===c.toDataURL(),ABC_FAIR.state().raf]),700)); }"); await q.evaluate(TAP,'tomap'); r.append(await q.evaluate("ABC_DEBUG.SCRIM.view")); ok(n+': he holds still and leaving is instant',r==[True,False,'map'],r)
        ok('no page errors',not sum((x.er for x in all_),[]),[x.er for x in all_]); print(f'{sum(R)}/{len(R)} passed'); await b.close()
asyncio.run(main()); sys.exit(0 if all(R) else 1)
