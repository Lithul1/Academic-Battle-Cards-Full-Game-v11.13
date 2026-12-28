#!/usr/bin/env python3
"""Behavior tests for fix_shop_stall.py, driven through the built game in Chromium.
   python3 test_shop_stall.py dist/academic_battle_cards.html [the build before the patch, to compare]"""
import asyncio,sys,os
from playwright.async_api import async_playwright
U=['file://'+os.path.abspath(x) for x in sys.argv[1:3]]; R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:500]))
OPEN="(o)=>{ const D=ABC_DEBUG; D.scrimOpen(); Object.assign(D.META,o||{}); D.handleScrim('vtab:shop'); }"
SEED="()=>{ let a=12345; Math.random=()=>{ a|=0; a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; }"
COLL="()=>{ const M=ABC_DEBUG.META; return JSON.stringify([M.ip,M.packs,M.perks,M.commanders,M.crits,M.bmCopies,M.lib&&M.lib.sty,M.foils]); }"
DONE="()=>{ const e=document.getElementById('abcBooster'); const b=e.querySelector('.bp-done'); b.hidden=false; b.click(); }"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        async def new(u,w=1100,h=950,ctx=None,**k):
            c=ctx or await b.new_context(viewport=dict(width=w,height=h),**k); g=await c.new_page(); g.on('pageerror',lambda e:errs.append(str(e)[:250])); await g.goto(u); await g.wait_for_timeout(1300); return g
        async def st(g): return await g.evaluate("ABC_SHOP.state()")
        g=await new(U[0]); E=g.evaluate; await E(OPEN,{'ip':1000,'packs':18}); await g.wait_for_timeout(300)
        r=await E("[document.querySelectorAll('.jb-w .jb-i').length,document.querySelectorAll('.jb-f .jb-i.lk').length,document.querySelectorAll('.jb-k').length,document.querySelectorAll('.pt,.ep-box,.vault-perk').length]"); ok('six packs on the wall, three locked expansions, six Standing Orders, old lists gone',r==[6,3,6,0],r)
        r=await E("[document.querySelector('.jb-chip b').textContent,ABC_DEBUG.META.earned.packs.length,ABC_DEBUG.META.packs]"); ok('Packs shows packs waiting, not packs opened',r==['3',3,18],r)
        await g.click('[data-pt=silver]'); r=await E("[document.querySelector('.jb-tx b').textContent,[...document.querySelectorAll('.jb-go .jb-b')].map(x=>x.textContent)]"); ok('a tap opens the ticket with both choices and the price',r==['Silver pack',['Open now100 IP','Save for later100 IP']],r)
        await g.click('.jb-tk .jb-x'); ok('the x closes it',await E("!document.querySelector('.jb-tk').children.length&&!document.querySelector('.jb.tk')"))
        await g.click('[data-pt=silver]'); await g.click('[data-pt=silver]'); ok('so does a second tap on the pack',(await st(g))['sel'] is None)
        await g.click('[data-pt=silver]'); await g.keyboard.press('Escape'); ok('and Escape',(await st(g))['sel'] is None)
        # save
        await g.click('[data-pt=gold]'); c0=await E(COLL); await g.click('[data-scrim="jb:save"]'); r=await E("[ABC_DEBUG.META.ip,ABC_DEBUG.META.packs,ABC_DEBUG.META.earned.packs.slice(-1)[0],document.querySelector('.jb-chip b').textContent,!!document.getElementById('abcBooster')]"); ok('Save for later: paid, waiting, not opened, not counted as opened',r[0]==700 and r[1]==18 and r[2]['t']=='gold' and r[2]['s']=='base' and r[3]=='4' and not r[4],r)
        ok('he answers with a storage line',(await st(g))['act']=='rummage')
        c=g.context; await g.close(); g=await new(U[0],ctx=c); E=g.evaluate; await E(OPEN); await g.wait_for_timeout(200); ok('the saved pack survives a reload',await E("document.querySelector('.jb-chip b').textContent")=='4')
        r=await E("()=>{ const D=ABC_DEBUG; D.handleScrim('texport'); const code=D.SCRIM._transcript.code, n=D.META.earned.packs.length; D.META.earned=null; D.handleScrim('timport'); D.handleScrim('vtab:profile'); document.getElementById('transcriptIn').value=code; D.handleScrim('trestore'); D.handleScrim('tconfirm'); D.handleScrim('vtab:shop'); return [n,D.META.earned.packs.length,D.META.earned.packs.slice(-1)[0].s]; }"); ok('and a Transcript Code',r==[4,4,'base'],r)
        # list
        await g.click('.jb-chip'); await g.wait_for_timeout(200); r=await E("[...document.querySelectorAll('#jbWin .jb-p')].map(x=>x.querySelector('b').textContent+'/'+x.querySelector('small').textContent)"); ok('the list names each pack and where it came from',len(r)==4 and r[0]=='Late Edition pack/Welcome gift.' and r[3]=='Gold pack/Bought in the Shop. Faculty Lounge.',r)
        n=await E("ABC_DEBUG.META.packs"); await g.click('#jbWin .jb-p:last-child .jb-b'); await g.wait_for_timeout(400); r=await E("[!!document.getElementById('abcBooster'),document.getElementById('jbWin').hidden,ABC_DEBUG.META.ip>=700,ABC_DEBUG.META.packs]"); ok('Open plays the pack opening, free, and the list steps aside',r==[True,True,True,n+1],r)
        await E(DONE); await g.wait_for_timeout(700); r=await E("[!!document.getElementById('jbWin')&&!document.getElementById('jbWin').hidden,document.querySelectorAll('#jbWin .jb-p').length]"); ok('then the list comes back with one less',r==[True,3],r)
        await E("()=>{ const D=ABC_DEBUG; D.META.decks=(D.META.decks||[]).concat('othello'); const e=D.META.earned; e.packs=[{id:90,t:'silver',w:'First boss beaten'}]; D.render(); }"); await g.wait_for_timeout(100); r=await E("[...document.querySelectorAll('#jbWin option')].map(x=>x.value)"); ok('an earned standard pack lets you choose the book, unlocked ones only',r==['base','othello'],r)
        await g.select_option('#jbWin select','othello'); await E("ABC_DEBUG.render()"); ok('the choice holds when the page redraws',await E("document.querySelector('#jbWin select').value")=='othello')
        q=await E("JSON.stringify(ABC_DEBUG.META.deckCards.othello||{}).length"); await g.click('#jbWin .jb-b'); await g.wait_for_timeout(300); r=await E("[...document.querySelectorAll('#abcBooster .bp-card')].length+'/'+JSON.stringify(ABC_DEBUG.META.deckCards.othello||{}).length"); ok('and the cards come from that book',int(r.split('/')[1])>q,[q,r]); await E(DONE); await g.wait_for_timeout(700)
        ok('empty list says how to earn packs',await E("document.querySelector('#jbWin h2').textContent==='No packs waiting'&&document.querySelectorAll('#jbWin li').length===3")); await g.click('#jbWin .jb-x'); ok('the list closes; the counter is dim at zero',await E("!document.getElementById('jbWin')&&!document.querySelector('.jb-chip.has')&&document.querySelector('.jb-chip b').textContent==='0'"))
        # short of IP, limits
        await E("()=>{ ABC_DEBUG.META.ip=40; ABC_DEBUG.render(); }"); await g.click('[data-pt=bronze]'); await g.click('[data-scrim="jb:buy"]'); r=await E("[ABC_DEBUG.META.ip,ABC_SHOP.state().act,ABC_SHOP.state().wait,document.querySelector('.jb').classList.contains('talk')]"); ok('short of Intellect: he grumbles and nothing is sold',r==[40,'broke',False,True],r); await g.click('[data-scrim="jb:save"]'); ok('nor saved',await E("ABC_DEBUG.META.earned.packs.length")==0)
        r=await E("()=>{ const D=ABC_DEBUG; D.META.ip=99999; D.handleScrim('jb:close'); let n=0; for(let i=0;i<60;i++){ D.handleScrim('jb:sel:sty_late'); if(D.SCRIM&&ABC_SHOP.state().sel!=='sty_late') D.handleScrim('jb:sel:sty_late'); D.handleScrim('jb:save'); } n=D.META.earned.packs.length; return [n,ABC_SHOP.left('sty_late','sty_late'),D.META.ip,ABC_SHOP.state().line]; }"); ok('saving stops when the saved packs already cover the set',r[0]*5>=r[1] and (r[0]-1)*5<r[1] and r[2]==99999-100*r[0] and 'saved enough' in r[3],r)
        r=await E("()=>{ const D=ABC_DEBUG; D.META.earned.packs=[]; D.handleScrim('jb:close'); D.handleScrim('jb:sel:sengekokujo'); const a=document.querySelector('.jb-go').textContent, ip=D.META.ip; D.handleScrim('jb:buy'); D.handleScrim('jb:save'); return [a,D.META.ip===ip,D.META.earned.packs.length]; }"); ok('a locked expansion shows its steps and cannot be bought',r==['See the steps',True,0],r)
        await g.click('.jb-go .jb-b'); await g.wait_for_timeout(200); ok('See the steps opens its Library page',await E("!!document.querySelector('.pt-q')||!!document.querySelector('.lb-trk')")); await E(OPEN)
        # book tabs, license
        await E("()=>{ ABC_DEBUG.META.decks=[]; ABC_DEBUG.META.ip=5000; ABC_DEBUG.handleScrim('jb:close'); ABC_DEBUG.render(); }"); await g.click('[data-pt=gold]'); await g.click('[data-scrim="jb:book:sherlock"]'); t=await E("document.querySelector('.jb-go').textContent"); lic=await E("window.DECK_LICENSE"); await g.click('[data-scrim="jb:license"]'); r=await E("[ABC_DEBUG.META.ip,ABC_DEBUG.META.decks.join(),document.querySelectorAll('.jb-go .jb-b').length]"); ok('a locked book offers its license, then its packs',str(lic) in t and r==[5000-lic,'sherlock',2],[t,r]); await g.click('[data-scrim="jb:book:base"]')
        # orders
        await E("()=>{ const M=ABC_DEBUG.META; M.perks=['hardy']; M.loadout=[]; ABC_DEBUG.render(); }"); await g.click('[data-scrim="jb:sel:o_hardy"]'); await g.click('.jb-go .jb-b'); r=await E("[ABC_DEBUG.META.loadout.join(),document.querySelector('.jb-go').textContent.slice(0,7),!!document.querySelector('.jb-k.on')]"); ok('a Standing Order is equipped from its ticket',r==['hardy','Unequip',True],r); await g.click('.jb-go .jb-b'); ok('and taken off',await E("ABC_DEBUG.META.loadout.length")==0); await g.click('[data-scrim="jb:sel:o_chair"]'); ok('one not found yet is explained, without a button',await E("!document.querySelector('.jb-go')&&/Not found yet/.test(document.querySelector('.jb-tx').textContent)"))
        await E("()=>{ ABC_DEBUG.handleScrim('lb:shop:sty_save'); }"); await g.wait_for_timeout(200); ok('links from the Library land on the right ticket',(await st(g))['sel']=='sty_save')
        # open now, three bits in turn, skip
        await E("()=>{ ABC_DEBUG.META.ip=5000; ABC_DEBUG.handleScrim('jb:close'); scrollTo(0,0); }"); await g.wait_for_timeout(300); acts=[]
        for i in range(3):
            ip=await E("ABC_DEBUG.META.ip"); await g.click('[data-pt=sty_mid]'); await g.click('[data-scrim="jb:buy"]'); await g.wait_for_timeout(150); s=await st(g); acts.append(s['act']); early=await E("[ABC_DEBUG.META.ip,!!document.getElementById('abcBooster')]")
            if i==0:
                await g.wait_for_timeout(2500)
            else: await g.mouse.click(500,300)
            await g.wait_for_timeout(150); r=await E("[ABC_DEBUG.META.ip,!!document.getElementById('abcBooster')]"); ok('Open now, %s: pays when the pack opens%s'%(s['act'],', a tap skips' if i else ''),s['wait'] and early==[ip,False] and r==[ip-100,True],[s,early,r]); await E(DONE); await g.wait_for_timeout(500)
        ok('bubble, Edgar and the toss take turns',acts==['bubble','edgar','purchase'],acts)
        await g.wait_for_timeout(6000); r=await st(g); ok('at rest nothing is being drawn',not r['raf'] and r['act'] is None,r)
        await E("()=>{ ABC_DEBUG.META.ip=5000; ABC_DEBUG.render(); }"); r=await E("()=>{ for(const [a,T] of [['bubble',[100,500,1000,1700,1900,2300,2700]],['edgar',[50,500,1000,1500,1900,2400,2900]]]) for(const t of T) ABC_SHOP.at(a,t,'gold'); return true; }"); ok('every moment of both bits draws without an error',r and not errs,errs)
        await E("()=>{ const D=ABC_DEBUG; D.handleScrim('back'); }"); await g.wait_for_timeout(400); await E(OPEN); await g.wait_for_timeout(300); await E("ABC_DEBUG.handleScrim('vtab:library')"); await g.wait_for_timeout(200); ok('he packs up when you leave the Shop',not (await st(g))['on'])
        await E("()=>{ const D=ABC_DEBUG; D.handleScrim('new'); D.handleScrim('kit:gothic'); D.SCRIM.lf=9; D.SCRIM.view='fair'; D.render(); }"); await g.wait_for_timeout(900); r=await E("[ABC_FAIR.state().on,document.querySelector('.bk-st p').textContent,!!document.querySelector('.bk-st canvas')]"); ok('the Book Fair still runs',r[0] and r[2] and len(r[1])>5,r)
        await E("ABC_DEBUG.handleScrim('vtab:shop')"); await g.wait_for_timeout(600); ok('from the Fair to the Shop and back is clean',(await st(g))['on'] and await E("document.querySelectorAll('.jb-cv').length===1&&!document.querySelector('.bk-st')")); await g.context.close()
        # damaged save, phone, calm
        g=await new(U[0],390,844,has_touch=True,is_mobile=True); E=g.evaluate; await E(OPEN,{'ip':300,'earned':{'packs':[None,{'id':1,'t':'nope'},{'id':2,'t':'gold','s':'gone'}]}}); await g.wait_for_timeout(500); await g.tap('.jb-chip'); r=await E("[document.querySelectorAll('#jbWin .jb-p').length,document.querySelector('#jbWin h2').textContent]"); ok('a damaged pack list does no harm',r[0]<=1,r); await g.tap('#jbWin .jb-x')
        for w in (320,360,390,430,700):
            await g.set_viewport_size(dict(width=w,height=780)); await g.wait_for_timeout(350); await E("ABC_DEBUG.handleScrim('jb:close')"); await E("document.querySelector('[data-pt=gold]').click()"); r=await E("[document.documentElement.scrollWidth<=innerWidth,Math.min(...[...document.querySelectorAll('.jb button')].map(x=>x.offsetHeight)),document.querySelectorAll('.jb-cv').length]"); ok('width %d: nothing runs off, every button 44 px tall or more'%w,r[0] and r[1]>=44 and r[2]==1,r)
        await g.set_viewport_size(dict(width=390,height=844)); await g.wait_for_timeout(300); r=await E("()=>{ const a=document.getElementById('audioCtl').getBoundingClientRect(); return [...document.querySelectorAll('.vtab')].some(t=>{ const b=t.getBoundingClientRect(); return a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top; }); }"); ok('the sound buttons cover no tab',not r); await g.context.close()
        g=await new(U[0],reduced_motion='reduce'); E=g.evaluate; await E(OPEN,{'ip':300}); await g.wait_for_timeout(700); ok('reduced motion: he holds still',not (await st(g))['raf']); await g.click('[data-pt=bronze]'); await g.click('[data-scrim="jb:buy"]'); await g.wait_for_timeout(900); ok('and the pack opens at once',await E("!!document.getElementById('abcBooster')")); await g.context.close()
        if len(U)>1:
            out=[]
            for i in (1,0):
                g=await new(U[i]); E=g.evaluate; await E(OPEN,{'ip':1000,'packs':18}); await g.wait_for_timeout(300); await E("()=>{ window.IntersectionObserver=undefined; }")
                if i==0: await E("()=>{ ABC_DEBUG.handleScrim('vtab:library'); ABC_DEBUG.handleScrim('vtab:shop'); }")
                await E(SEED); await E("ABC_DEBUG.handleScrim('buy:base|silver')"); x=await E(COLL); await E(DONE); await g.wait_for_timeout(500); await E(SEED); await E("ABC_DEBUG.handleScrim('buy:sty_save|sty_save')"); out.append([x,await E(COLL)]); await g.context.close()
            ok('same seed, same cards and prices as before the patch',out[0]==out[1],out)
            px=[]
            for i in (1,0):
                g=await new(U[i],reduced_motion='reduce'); await g.evaluate("()=>{ const D=ABC_DEBUG; D.scrimOpen(); D.handleScrim('new'); D.handleScrim('kit:gothic'); D.SCRIM.lf=9; D.SCRIM.view='fair'; D.render(); }"); await g.wait_for_timeout(1200); px.append(await g.evaluate("()=>{ const o=[]; for(const a of ['purchase','broke','lecture']){ ABC_FAIR.at(a,1300); o.push(document.querySelector('.bk-st canvas').toDataURL()); } return o.join('|'); }")); await g.context.close()
            ok('the Book Fair picture is the same, dot for dot',px[0]==px[1],[x[:9] for x in px])
        ok('no page errors',not errs,errs); await b.close()
    print('%d/%d'%(sum(R),len(R))); sys.exit(0 if all(R) else 1)
asyncio.run(main())
