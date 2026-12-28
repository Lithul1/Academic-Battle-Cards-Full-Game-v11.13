#!/usr/bin/env python3
"""Behavior tests for fix_own_kit.py, driven through the built game in Chromium.
   python3 test_own_kit.py dist/academic_battle_cards.html [the build before the patch, to compare]"""
import asyncio,sys,os,json
from playwright.async_api import async_playwright
U=['file://'+os.path.abspath(x) for x in sys.argv[1:3]]; R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:500]))
OPEN="()=>{ const D=ABC_DEBUG; D.scrimOpen(); D.handleScrim('new'); }"
WIN="""(won)=>{ const D=ABC_DEBUG,s=D.S; (won?s.opp:s.you).team.forEach(c=>c.hp=0); s.over=true; s.winner=won?'you':'opp'; D.render(); D.render(); const x=document.getElementById('abcPxOver'); if(x) x.remove(); return [s.opp.setKey,s.opp.team.map(c=>c.id),D.META.shelf||[],!!document.querySelector('.ok-won'),(document.querySelector('.ok-won')||{}).textContent]; }"""
FIGHT="""(t)=>{ const D=ABC_DEBUG,S=D.SCRIM; if(S.quest===undefined) S.quest=null; const n={type:t||'scrim',oppDeck:'romeojuliet',c:1,r:0,next:[]}; if(t==='boss') n.boss='claystation'; S.pending={c:1,r:0}; D.scrimStartBattle(n); }"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        async def new(u,w=1180,h=900,ctx=None):
            c=ctx or await b.new_context(viewport=dict(width=w,height=h)); g=await c.new_page(); g.on('pageerror',lambda e:errs.append(str(e)[:250])); await g.goto(u); await g.wait_for_timeout(1300); return g
        g=await new(U[0]); E=g.evaluate; await E(OPEN)
        ok('kit page: six ready-made kits and a place to write your own',await E("[document.querySelectorAll('.kit-card').length,document.querySelectorAll('.ok-card').length].join()")=='6,1')
        await g.click('[data-scrim="own:open"]'); r=await E("[document.querySelectorAll('.ok-c').length,ABC_OWN.shelf().length]"); ok('first shelf is the twelve kit characters',r==[12,12],r)
        await g.click('[data-scrim="own:c:macbeth:macduff"]'); r=await E("[document.querySelector('[data-scrim=\"own:c:tewwg:janie\"]').disabled,document.querySelector('[data-scrim=\"own:c:tewwg:teacake\"]').disabled]"); ok('230 HP limit: Macduff blocks Janie (255) and allows Tea Cake (230)',r==[True,False],r)
        await E("ABC_DEBUG.handleScrim('own:c:tewwg:janie')"); ok('the limit cannot be skipped',await E("ABC_OWN.kit().ch.length")==1)
        await g.click('[data-scrim="own:c:tewwg:teacake"]'); r=await E("(()=>{ const k=ABC_OWN.kit(),f=L=>L.map(x=>x.split(':')[0]); return [k.a.length,k.b.length,ABC_OWN.power(k.a),ABC_OWN.power(k.b),new Set(f(k.a)).size,new Set(k.a).size]; })()"); ok('questions fill themselves: 8 and 8, both books, no repeats, power within 20',r[:2]==[8,8] and max(r[2:4])<=20 and r[4:]==[2,8],r)
        await g.click('[data-scrim="own:tab:q"]'); y0=await E("(window.scrollTo(0,260),scrollY)"); a=await E("ABC_OWN.kit().a.slice()"); await E("document.querySelector('.ok-q.on').click()"); r=await E("[ABC_OWN.kit().a.length,scrollY]"); ok('taking a question out works and the page stays where it was',r[0]==7 and abs(r[1]-y0)<3,[r,y0])
        r=await E("""()=>{ const D=ABC_DEBUG; const big=[...document.querySelectorAll('[data-scrim="own:bk:tewwg"]')][0]; big.click(); let n=0; for(let k=0;k<9;k++){ const o=document.querySelector('.ok-q.on'); if(o) o.click(); } const K=ABC_OWN.kit(); K.a.slice().forEach(r=>D.handleScrim('own:q:'+r)); D.DATA; for(let k=0;k<40;k++){ const L=[...document.querySelectorAll('.ok-q:not(.on):not([disabled])')].sort((x,y)=>parseInt(y.querySelector('small').textContent.slice(6))-parseInt(x.querySelector('small').textContent.slice(6))); if(!L.length) break; L[0].click(); } const k=ABC_OWN.kit(); return [k.a.length,ABC_OWN.power(k.a)]; }"""); ok('picking only the strongest questions stops at 20 power',r[1]<=20,r)
        await g.click('[data-scrim="own:fill"]'); ok('Fill for me puts it right',await E("ABC_OWN.kit().a.length")==8)
        await g.click('[data-scrim="own:next"]'); ok('Next goes to what is missing',await E("!!document.querySelector('[data-scrim=\"own:tab:b\"].on')"))
        n=await E("document.querySelectorAll('.ok-q').length"); ok('first run offers the 16 starter Bookmarks',n==16,n)
        for i in range(5): await g.click('.ok-q:not(.on):not([disabled]) >> nth=0')
        ok('five Bookmarks and no more',await E("ABC_OWN.kit().bm.length===5&&document.querySelectorAll('.ok-q[disabled]').length===11"))
        await g.click('[data-scrim="own:next"]'); await g.click('[data-scrim="own:g:hp"]'); await g.fill('#okName','<b>Night</b> Shift'); ok('the name is kept as plain words',await E("ABC_OWN.kit().name")=='bNight/b Shift',await E("ABC_OWN.kit().name"))
        await g.fill('#okName','The Night Shift'); await g.click('[data-scrim="own:back"]'); ok('a finished kit waits above the ready-made ones',await E("document.querySelector('.ok-card').getBoundingClientRect().top<document.querySelector('.kit-grid').getBoundingClientRect().top&&document.querySelector('.ok-card .kit-nm').textContent==='The Night Shift'"))
        c=g.context; await g.close(); g=await new(U[0],ctx=c); E=g.evaluate; await E(OPEN); ok('the kit survives a reload',await E("ABC_OWN.kit().name==='The Night Shift'&&!ABC_OWN.need()"))
        await g.click('[data-scrim="kit:own"]'); await g.wait_for_timeout(400); r=await E("(()=>{ const s=ABC_DEBUG.SCRIM; return [s.kit,s.team.map(t=>t.deck+':'+t.id+':'+t.maxHp+':'+t.curHp),s.deck.ab.length,s.deck.bm.length,s.deck.cr.length,s.artifacts.length]; })()"); ok('the run starts with exactly that kit, and +15 HP',r==['own',['macbeth:macduff:145:145','tewwg:teacake:115:115'],16,5,0,0],r)
        await E(FIGHT); await g.wait_for_timeout(900); r=await E("[ABC_DEBUG.APP.screen,ABC_DEBUG.S.you.team.map(c=>c.name+c.maxHp).join(),ABC_DEBUG.S.you.deck.concat(ABC_DEBUG.S.you.hand).filter(c=>c.cat==='abc').length,ABC_DEBUG.S.you.setKey]"); ok('both characters fight, with all 16 questions',r==['play','Macduff145,Tea Cake115',16,'macbeth'],r)
        r=await E(WIN,True); ok('a win adds one beaten character, once',len(r[2])==1 and r[2][0].split(':')[0]==r[0] and r[2][0].split(':')[1] in r[1] and r[3],r); got=r[2][0]
        await g.click('[data-scrim="afterbattle"]'); await g.wait_for_timeout(600); await E(FIGHT); await g.wait_for_timeout(700); r=await E(WIN,False); ok('a loss adds nobody',len(r[2])==1 and not r[3],r)
        await E("ABC_DEBUG.handleScrim('afterbattle')"); await g.wait_for_timeout(400); await E(FIGHT,'boss'); await g.wait_for_timeout(900); r=await E(WIN,True); ok('a boss does not join the shelf',len(r[2])==1 and not r[3],r)
        await g.close(); g=await new(U[0],ctx=c); E=g.evaluate; await E("()=>{ ABC_DEBUG.scrimOpen(); ABC_DEBUG.handleScrim('resume'); }"); await g.wait_for_timeout(300); r=await E("[ABC_DEBUG.SCRIM.kit,ABC_DEBUG.SCRIM.team.map(t=>t.id).join()]"); ok('a run with your own kit can be resumed after a reload',r==['own','macduff,teacake'],r)
        await E(OPEN); await g.click('[data-scrim="own:open"]'); await g.click('[data-scrim="own:tab:c"]'); r=await E("(g)=>[document.querySelectorAll('.ok-c').length,!!document.querySelector('[data-scrim=\"own:c:'+g+'\"]')]",got); ok('the earned character can be chosen',r==[13,True],r)
        await g.click('[data-scrim="own:tab:q"]'); ok('and that book\'s questions are open',await E("!!document.querySelector('[data-scrim=\"own:bk:romeojuliet\"]')"))
        r=await E("()=>{ const D=ABC_DEBUG; D.handleScrim('texport'); const code=D.SCRIM._transcript.code; D.META.shelf=[]; D.META.ownKit={}; D.handleScrim('tclose'); return code; }"); await E("(c)=>{ const D=ABC_DEBUG; D.SCRIM.view='shop'; D.SCRIM.vaultTab='profile'; D.handleScrim('timport'); document.getElementById('transcriptIn').value=c; D.handleScrim('trestore'); D.handleScrim('tconfirm'); }",r); q=await E("[ABC_OWN.shelf().length,ABC_OWN.kit().name]"); ok('a Transcript Code carries the shelf and the kit',q==[13,'The Night Shift'],q)
        r=await E("()=>{ const M=ABC_DEBUG.META; M.shelf=['nope:x','gatsby:gatsby','gatsby:gatsby',7]; M.ownKit={name:5,ch:['crucible:abigail','gatsby:gatsby'],a:['x:1','macbeth:9999'],b:3,bm:[999,0,0],gift:'constructor',hand:1}; const k=ABC_OWN.kit(); return [ABC_OWN.shelf().length,k.ch,k.a.length,k.b.length,k.bm,k.gift,ABC_OWN.need()[0]]; }"); ok('a damaged save is cleaned up, not trusted',r==[13,['gatsby:gatsby'],0,0,[0],None,'c'],r); await c.close()
        g=await new(U[0]); E=g.evaluate; await E(OPEN); r=await E("()=>{ const D=ABC_DEBUG; D.handleScrim('own:open'); let bad=0; for(let i=0;i<60;i++){ D.handleScrim('own:rnd'); const k=ABC_OWN.kit(); if(ABC_OWN.need()||ABC_OWN.power(k.a)>20||ABC_OWN.power(k.b)>20) bad++; } return bad; }"); ok('Surprise me always makes a legal kit (60 tries)',r==0,r)
        if len(U)>1:
            o=await new(U[1]); d=[]
            for k in 'gothic scifi drama macbeth wonderland tewwg'.split():
                a=[]
                for q in(o,g): await q.evaluate("Math.random=()=>.4"); await q.evaluate(OPEN); await q.evaluate(f"ABC_DEBUG.handleScrim('kit:{k}')"); a.append(await q.evaluate("(()=>{ const s=ABC_DEBUG.SCRIM; return JSON.stringify([s.kit,s.team,s.deck,s.artifacts,s.map]); })()"))
                if a[0]!=a[1]: d.append(k)
            ok('the six ready-made kits start exactly as before',not d,d); await o.context.close()
        await g.context.close()
        for w,h in((390,844),(320,568),(820,1100),(1500,900)):
            g=await new(U[0],w,h); await g.evaluate(OPEN); bad=[]; await g.evaluate("()=>{ ABC_DEBUG.META.shelf=['gatsby:gatsby','crucible:abigail','oz:tinwoodman','odyssey:scylla','hamlet:rosencrantz_guildenstern']; ABC_DEBUG.handleScrim('own:open'); }")
            for t in 'cqbg':
                await g.evaluate(f"ABC_DEBUG.handleScrim('own:tab:{t}')"); await g.wait_for_timeout(150)
                r=await g.evaluate("[document.documentElement.scrollWidth<=innerWidth,[...document.querySelectorAll('.ok-pg button')].filter(b=>b.scrollWidth>b.clientWidth+3||b.offsetHeight<44).map(b=>b.textContent.slice(0,20)+b.offsetHeight),document.querySelector('.ok-bar').getBoundingClientRect().bottom<=innerHeight+1]")
                if not(r[0] and not r[1] and r[2]): bad.append([t,r])
                if t=='c': await g.evaluate("ABC_DEBUG.handleScrim('own:rnd')")
            ok(f'{w} wide: every page fits, buttons are big enough, the summary stays in view',not bad,bad); await g.context.close()
        ok('no page errors',not errs,errs); await b.close()
    print(f'{sum(R)}/{len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main())
