#!/usr/bin/env python3
"""Behavior tests for fix_ink_story.py, driven through the built game in Chromium.
   python3 test_ink_story.py dist/academic_battle_cards.html"""
import asyncio,sys,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(sys.argv[1]); R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:400]))
ST="[ABC_TI_()&&1,ABC_TIX.state.stage,ABC_TIX.story.i]".replace('ABC_TI_()','ABC_TIX.state.el')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        async def new(vw,vh,q='?intro=1',seen=False,**k):
            c=await b.new_context(viewport=dict(width=vw,height=vh),**k)
            if seen: await c.add_init_script("localStorage.setItem('abc_story_seen','1')")
            g=await c.new_page(); g.on('pageerror',lambda e:errs.append(str(e)[:300])); await g.goto(URL+q); await g.wait_for_timeout(1600); return g
        for vw,vh,n,N in((1280,860,'computer',5),(390,844,'phone',10),(1024,768,'tablet',5),(320,568,'small phone',10)):
            g=await new(vw,vh); E=g.evaluate
            ok(f'{n}: closed book, the whole story queued',await E("ABC_TIX.story.full&&ABC_TIX.state.stage===0&&ABC_TIX.story.seq.length")==N)
            over=[]; vis=[]
            for i in range(N):
                await g.mouse.click(vw/2,vh/2); await g.wait_for_timeout(3700)
                r=await E("""()=>{ const o=[...document.querySelectorAll('.ts-pg.on')]; return [o.map(x=>x.dataset.pg), o.filter(x=>{ const c=x.querySelector('.ts-cap'),f=x.querySelector('.ts-fol'); const l=document.createRange(); l.selectNodeContents(c); return x.scrollHeight>x.clientHeight+2||(f&&l.getBoundingClientRect().bottom>f.getBoundingClientRect().top+2); }).map(x=>x.dataset.pg), o.filter(x=>!x.querySelector('svg').getBoundingClientRect().width).map(x=>x.dataset.pg)]; }"""); vis+=sorted(r[0]); over+=r[1]+r[2]
            ok(f'{n}: a tap turns each page, in story order',[*dict.fromkeys(vis)]==['1L','1R','2L','2R','3L','3R','4L','4R','5L'],vis)
            ok(f'{n}: every picture shows and every caption fits its page',not over,over)
            ok(f'{n}: ends on the title page with a start button',await E("document.querySelector('.ts.titled .ti-begin').getBoundingClientRect().height>=44"))
            x=await g.locator('.ti-begin').bounding_box(); await g.mouse.click(x['x']+x['width']/2,x['y']+x['height']/2); await g.wait_for_timeout(420); ok(f'{n}: the menu shows through as the last page turns',await E("(()=>{ const o=document.getElementById('abcIntro'); return !o||getComputedStyle(o).backgroundColor==='rgba(0, 0, 0, 0)'&&getComputedStyle(o).backgroundImage==='none'; })()")); await g.wait_for_timeout(2300); ok(f'{n}: Tap to begin opens the menu',await E("!document.getElementById('abcIntro')&&!!document.querySelector('.mb-book')&&document.documentElement.scrollWidth<=innerWidth"))
            if n=='computer':
                d=await E("[...document.querySelectorAll('.mb [data-do]')].map(x=>x.dataset.do).join()"); ok('menu: every button is still there',all(k in d for k in 'go-tutorial go-quick go-custom go-pagemaster go-arena go-scrim go-challenges builder go-index go-guide'.split()),d)
                r=await E("""()=>{ const rb=document.querySelector('.mb-ribbon').getBoundingClientRect(); return [...document.querySelectorAll('.mb-pg')].filter(x=>x.getBoundingClientRect().right>rb.left+1).length; }"""); ok('menu: the ribbon does not cover the page numbers',r==0,r)
                r=await E("""()=>{ const o=[],w=document.createTreeWalker(document.querySelector('.mb'),4); let t; while(t=w.nextNode()){ const m=t.data.match(/\\p{Emoji_Presentation}/gu); if(m) o.push(...m); } return [o,[...document.querySelectorAll('.mb use')].filter(u=>!document.querySelector(u.getAttribute('href'))).length]; }"""); ok('menu: icons are drawn, no emoji left',not r[0] and not r[1],r)
                h=await E("document.querySelectorAll('.mb-row')[2].offsetHeight"); await g.hover('.mb-row >> nth=2'); await g.wait_for_timeout(300); ok('menu: rows keep their height on hover',h==await E("document.querySelectorAll('.mb-row')[2].offsetHeight"))
                await g.click('.mb-story'); await g.wait_for_timeout(2500); ok('menu: "Read the story so far" plays it again',await E("ABC_TIX.story.full&&ABC_TIX.story.i===0"))
                await g.keyboard.press('ArrowRight'); await g.wait_for_timeout(1000); a=await E("ABC_TIX.story.i"); await g.keyboard.press('ArrowLeft'); await g.wait_for_timeout(1000); ok('arrow keys turn on and back',a==1 and await E("ABC_TIX.story.i")==0,a)
                await g.keyboard.press('Escape'); await g.wait_for_timeout(700); ok('Esc skips to the menu',await E("!document.getElementById('abcIntro')&&!document.body.classList.contains('ti-on')"))
            await g.context.close()
        g=await new(1280,860); await g.mouse.click(640,430); await g.wait_for_timeout(1500); a=await g.evaluate("ABC_TIX.story.i"); await g.wait_for_timeout(9700); ok('pages turn by themselves',a==0 and await g.evaluate("ABC_TIX.story.i")==1); 
        await g.click('.ti-skip'); await g.wait_for_timeout(700); ok('Skip ends it',await g.evaluate("!document.getElementById('abcIntro')")); await g.context.close()
        for vw,vh in((1280,860),(390,844)):
            g=await new(vw,vh,seen=True); await g.mouse.click(vw/2,vh/2); await g.wait_for_timeout(3900); ok(f'{vw}: a later visit riffles straight to the title',await g.evaluate("!ABC_TIX.story.full&&!!document.querySelector('.ts.titled')"))
            await g.click('.ts-again'); await g.wait_for_timeout(2200); ok(f'{vw}: "The story so far" reads it from page one',await g.evaluate("ABC_TIX.story.full&&ABC_TIX.story.i===0")); await g.context.close()
        g=await new(1280,860,q='',reduced_motion='reduce'); ok('reduce motion: the opening stays off',await g.evaluate("!document.getElementById('abcIntro')"))
        await g.click('.mb-story'); await g.wait_for_timeout(1500); r=await g.evaluate("[document.querySelector('.ts').offsetWidth>0,document.getElementById('abcIntro').getAnimations({subtree:true}).filter(a=>a.playState==='running').length,[...document.querySelectorAll('.ts-pg.on .pop')].every(x=>getComputedStyle(x).opacity==='1')]"); ok('reduce motion: asked for by hand it opens, and nothing moves',r==[True,0,True],r); await g.context.close()
        g=await b.new_page(); await g.goto(URL); await g.wait_for_timeout(1500); ok('automated visits skip the opening',await g.evaluate("!document.getElementById('abcIntro')"))
        ok('no page errors',not errs,errs); await b.close()
    print(f'{sum(R)}/{len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main())
