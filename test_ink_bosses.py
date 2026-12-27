#!/usr/bin/env python3
"""Switches, fallbacks and clean-up for the hand-drawn bosses. Usage: python3 test_ink_bosses.py [full build] [stub build]"""
import sys,os
FULL=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else 'dist/academic_battle_cards.html'); STUB=os.path.abspath(sys.argv[2] if len(sys.argv)>2 else 'dist/stub.html')
os.environ['ABC']=FULL
import asyncio,sys,os
from playwright.async_api import async_playwright
URL='file://'+os.environ.get('ABC','/home/claude/work/ink/dist/academic_battle_cards.html')
async def start(pg,boss,speed='normal'):
    await pg.evaluate(f"localStorage.setItem('abc_speed','{speed}'); localStorage.removeItem('abc_scrim_run'); localStorage.removeItem('abc_scrim_quest'); ABC_DEBUG.scrimOpen()"); await pg.wait_for_timeout(150)
    await pg.evaluate("ABC_DEBUG.handleScrim('new')"); await pg.wait_for_timeout(100)
    await pg.evaluate("ABC_DEBUG.SCRIM._honorsSel=0; ABC_DEBUG.handleScrim('kit:gothic')"); await pg.wait_for_timeout(300)
async def boss(pg,b,speed='normal'):
    await start(pg,b,speed)
    # turn the first place on the route into this boss, then really walk to it
    await pg.evaluate("""b=>{ const D=ABC_DEBUG, m=D.SCRIM.map; m.cols[1].forEach((n,i)=>{ if(b==='overlord'){ n.type='boss'; n.superboss=true; delete n.boss; } else { n.type='boss'; n.boss=b; } }); D.SCRIM.quest=D.SCRIM.quest||{}; D.SCRIM.view='map'; D.APP.screen='scrim'; }""",b)
    await pg.evaluate("ABC_DEBUG.handleScrim('node:1:0')"); await pg.wait_for_timeout(500)
    if await pg.evaluate("!!document.querySelector('[data-st=\"qd:fight\"]')"): await pg.click('[data-st="qd:fight"]'); await pg.wait_for_timeout(400)

R=[]
def ok(n,c,i=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,i if not c else '')
ST="""(()=>{ const el=document.querySelector('#abcInkBoss'); return {ink:!!el&&ABC_INKB.on(), el:!!el, px:document.body.classList.contains('px-boss'), inkc:document.body.classList.contains('ink-boss'), pxv:!!document.querySelector('#abcPxBoss')}; })()"""
async def until(pg,js,ms=9000):
    for _ in range(ms//60):
        if await pg.evaluate(js): return True
        await pg.wait_for_timeout(60)
    return False
async def page(b,url,er,ls={},**k):
    pg=await b.new_page(viewport=dict(width=1280,height=800),**k); pg.on('pageerror',lambda e:er.append(str(e)[:200])); await pg.goto('file://'+url); await pg.evaluate("o=>{ for(const k in o) localStorage.setItem(k,o[k]); }",ls); await pg.reload(); await pg.wait_for_timeout(900); return pg
async def go(pg,b,sp='normal'):
    await boss(pg,b,sp); await pg.evaluate("document.querySelector('.brv-go')&&document.querySelector('.brv-go').click()"); await pg.wait_for_timeout(3500)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); er=[]
        pg=await page(b,FULL,er); await go(pg,'dyefone'); s=await pg.evaluate(ST); ok('on by default',s['ink'] and not s['pxv'],s)
        # Tune row: off, then on again, in the middle of a fight
        T="on=>{ let i=document.querySelector('[data-abcink]'); if(!i){ i=document.createElement('input'); i.type='checkbox'; i.setAttribute('data-abcink',''); document.body.appendChild(i); } i.checked=on; i.dispatchEvent(new Event('change',{bubbles:true})); ABC_DEBUG.render(); }"
        await pg.evaluate(T,False); await pg.wait_for_timeout(1200); s=await pg.evaluate(ST); ok('switch off: old pixel boss returns',not s['el'] and s['px'],s); ok('choice is saved',await pg.evaluate("localStorage.getItem('abc_inkboss')==='off'"))
        await pg.evaluate(T,True); ok('switch on: hand-drawn boss returns',await until(pg,"ABC_INKB.on()"))
        # resize
        k=await pg.evaluate("ABC_INKB.INK.k"); await pg.set_viewport_size(dict(width=844,height=390)); await pg.wait_for_timeout(900); s=await pg.evaluate("(()=>{ const r=document.querySelector('#abcInkBoss').getBoundingClientRect(), c=document.querySelector('.char.opp.boss').getBoundingClientRect(); return [ABC_INKB.INK.k, Math.abs((r.left+r.right)/2-(c.left+c.right)/2), c.width]; })()"); ok('follows a rotated screen',s[1]<s[2],[k]+s); await pg.set_viewport_size(dict(width=1280,height=800))
        # frame budget while idle
        await pg.wait_for_timeout(1500); n=await pg.evaluate("new Promise(r=>{ const cv=document.querySelector('#abcInkBoss canvas')||document.querySelector('canvas#abcInkBoss'), c=cv.getContext('2d'), f=c.clearRect; let n=0; c.clearRect=function(){ n++; return f.apply(c,arguments); }; setTimeout(()=>{ c.clearRect=f; r(n); },3000); })"); ok('idle stays under 16 drawings a second',0<n/3<=16,n/3); print('   idle drawings/s',round(n/3,1))
        n=await pg.evaluate("(()=>{ const f=document.querySelector('.char.opp.boss'); const R=ABC_INKB.INK.rig, t=performance.now(); for(let i=0;i<1;i++); return performance.now()-t; })()")
        # leaving
        await pg.evaluate("document.querySelector('[data-do=title]').click()"); await pg.wait_for_timeout(500); s=await pg.evaluate(ST); ok('leaving the fight clears it',not s['el'] and not s['inkc'],s)
        await go(pg,'sandroid','instant'); ok('instant speed: boss is just there',await pg.evaluate("ABC_INKB.on()&&!ABC_INKB.INK.rig.busy()"))
        # ordinary fight
        for ty in('scrim','corrupted'):
            await start(pg,None); await pg.evaluate("ty=>{ const m=ABC_DEBUG.SCRIM.map; m.cols[1].forEach(n=>{ n.type=ty; if(ty==='corrupted') n.corrupted=true; delete n.boss; delete n.superboss; }); ABC_DEBUG.handleScrim('node:1:0'); }",ty); await pg.wait_for_timeout(700)
            if await pg.evaluate("!!document.querySelector('[data-st=\"qd:fight\"]')"): await pg.click('[data-st="qd:fight"]')
            await pg.wait_for_timeout(1500); s=await pg.evaluate("[ABC_DEBUG.APP.screen,!!(ABC_DEBUG.S&&ABC_DEBUG.S.scrim)]"); t=await pg.evaluate(ST); ok({'scrim':'ordinary scrimmage fight','corrupted':'O.T. & Desi fight'}[ty]+' has no ink boss',s==['play',True] and not t['el'] and not t['inkc'],[s,t])
        await pg.close()
        pg=await page(b,FULL,er,{'abc_pxfx':'off'}); await go(pg,'hexbox'); s=await pg.evaluate(ST); ok('pixel effects off: plain card',not s['el'] and not s['px'],s); await pg.close()
        pg=await page(b,FULL,er,reduced_motion='reduce'); await go(pg,'hexbox'); s=await pg.evaluate(ST); ok('reduced motion: no moving boss',not s['el'],s); await pg.close()
        pg=await page(b,STUB,er); await go(pg,'hexbox'); s=await pg.evaluate(ST); ok('stub build falls back without art',not s['el'],s); await pg.close()
        pg=await page(b,FULL,er); await go(pg,'pintendo'); await pg.evaluate("ABC_INKB.INK.rig.draw=ABC_INKB.INK.rig.play=()=>{throw new Error('x')}; try{ abcPxBossEvent }catch(e){}"); await pg.evaluate("(()=>{ const D=ABC_DEBUG,S=D.S; S.turn='you'; S.phase='engage'; D.busy=false; const a=D.active(S.you); a.atk={n:'T',dmg:20,cost:1,label:'20/1',t:''}; a.atkCharge=[{cat:'abc',type:'ATTACK',power:1,cid:'z'}]; D.render(); D.performAttack('you','atk'); })()"); await pg.wait_for_timeout(2500); await pg.evaluate("ABC_DEBUG.render()"); await pg.wait_for_timeout(500); s=await pg.evaluate(ST); hp=await pg.evaluate("(c=>c.hp<c.maxHp)(ABC_DEBUG.active(ABC_DEBUG.S.opp))"); ok('a drawing fault never stops the fight',hp and not s['el'] and s['px'],[s,hp]); await pg.close()
        ok('no script errors',not er,er); await b.close(); print(sum(R),'/',len(R)); sys.exit(0 if all(R) else 1)
asyncio.run(main())
