#!/usr/bin/env python3
"""Magazine cards: python3 test_magazine_cards.py [full build] [build with fix_card_styles but without this patch]"""
import asyncio,sys,os
from playwright.async_api import async_playwright
A=[os.path.abspath(x) for x in sys.argv[1:]]; FULL=A[0] if A else os.path.abspath('dist/academic_battle_cards.html'); OLD=A[1] if len(A)>1 else None
R=[]
def ok(n,c,i=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,'' if c else str(i)[:500])
SEED="()=>{ let s=7; Math.random=()=>{ s=(s*16807)%2147483647; return s/2147483647; }; }"
TEAM="""o=>{ const D=ABC_DEBUG,S=D.S; D.freeze&&D.freeze(); D.busy=false; const all=[].concat(DATA.firsteds,...Object.values(DATA.characters)); const mk=(P,l)=>{ P.team=l.map((id,i)=>{ const c=D.makeChar(all.find(x=>x.id===id),1); c.uid='u'+id; c.turnsInPlay=2; return c; }); P.activeIdx=0; P._hasActive=true; }; mk(S.you,o[0]); mk(S.opp,o[1]); S.turn='you'; S.phase='strategize'; S.over=false; S._mullPop=false; S.mull=null;
 const L=ABC_STYLE.styles.late, q=[].concat(S.you.hand,S.you.deck).concat([]); const mkc=(cat,d,x)=>Object.assign({},d,{cat,cid:'k'+x}); const ab=t=>DATA.abcs[o[2]].filter(a=>a.type===t); const bm=DATA.bookmarks.filter(b=>L.bm[b.id]), cr=DATA.crits.filter(b=>L.cr[b.id]);
 S.you.hand=[mkc('abc',ab('ATTACK').find(a=>L.ab[a.q])||ab('ATTACK')[0],1),mkc('abc',ab('BLOCK').find(a=>L.ab[a.q])||ab('BLOCK')[0],2),mkc('bookmark',bm[0],3),mkc('crit',cr[0],4)]; S.you.crit=null; S.you.attachesLeft=2; D.render(); }"""
async def page(b,url,er,style='late',w=1280,h=800,ls={},**k):
    pg=await b.new_page(viewport=dict(width=w,height=h),**k); pg.on('pageerror',lambda e:er.append(str(e)[:200])); await pg.goto('file://'+url); await pg.evaluate("o=>{ localStorage.clear(); for(const k in o) localStorage.setItem(k,o[k]); }",dict(ls,abc_style_romeojuliet=style)); await pg.reload(); await pg.wait_for_timeout(1500); return pg
async def match(pg,you=('mercutio','romeo_1e','juliet'),opp=('tybalt','paris'),a='romeojuliet',z='gatsby'):
    await pg.evaluate("p=>{ ABC_ARENA.arenaStart(); const A=ABC_DEBUG.APP; A.arena.a=p[0]; A.arena.b=p[1]; ABC_ARENA.arenaStart(); }",[a,z]); await pg.wait_for_timeout(8500); await pg.evaluate("document.querySelectorAll('button').forEach(b=>{ if(/flip all/i.test(b.textContent)) b.click(); })"); await pg.wait_for_timeout(1000); await pg.evaluate(TEAM,[list(you),list(opp),a]); await pg.wait_for_timeout(700)
N="s=>document.querySelectorAll(s).length"
DOM="()=>document.querySelector('#game').innerHTML.replace(/blob:[^\"')]+/g,'B').replace(/data:image[^\"')]+/g,'B')"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); er=[]; pg=await page(b,FULL,er); await match(pg)
        ok('board: Active cards and Backstage take the look',await pg.evaluate(N,'.side .char.mc .mast')==2 and await pg.evaluate(N,'.bench-mini.mc')==3); ok('hand: all four card types',await pg.evaluate(N,'.hand .hc.mc-h')==4)
        ok('fonts are loaded',await pg.evaluate("document.fonts.ready.then(()=>document.fonts.check('700 20px \"ABC Caslon\"')&&[...document.fonts].filter(f=>/ABC/.test(f.family)&&f.status==='loaded').length>=2)"))
        # Inspect, live numbers
        I="()=>{ const m=document.querySelector('.magc'); return m&&[m.querySelector('.mg-nm').textContent,m.querySelector('.mg-hp').textContent,m.querySelectorAll('.mg-pips .on').length,m.querySelectorAll('.mg-st span').length,m.querySelector('.mg-tx h3').textContent]; }"
        await pg.click('.you-side .char .pc-flip'); await pg.wait_for_timeout(500); a=await pg.evaluate(I); ok('Inspect opens the page',a and a[0]=='Mercutio' and a[1]=='60HP' and a[2]==0,a)
        await pg.evaluate("()=>{ const D=ABC_DEBUG,c=D.active(D.S.you); c.hp=30; c.atkCharge=[{cat:'abc',type:'ATTACK',power:1,cid:'z',q:'x'}]; c.status.burn=1; c.atk=Object.assign({},c.atk,{n:'Renamed Move'}); D.render(); }"); await pg.wait_for_timeout(400); a=await pg.evaluate(I); ok('HP, charge, status and an edited name all update',a==['Mercutio','30OF 60 HP',1,1,'Renamed Move'],a)
        await pg.click('.pcb-close'); await pg.wait_for_timeout(400); ok('Close closes it',await pg.evaluate(N,'.magc')==0)
        # trivia, by clicks
        await pg.evaluate("()=>{ const S=ABC_DEBUG.S; ABC_DEBUG.active(S.you).atkCharge=[]; ABC_DEBUG.render(); }"); await pg.evaluate("document.querySelector('.hand .hc.mc-abc').click()"); await pg.wait_for_timeout(600); ok('tapping a hand card opens its page',await pg.evaluate(N,'.hand-view .mg-q')==1); ok('no answers on it',await pg.evaluate("()=>{ const c=ABC_DEBUG.S.you.hand[0], t=document.querySelector('.hand-view .magc').textContent; return !c.opts.some(o=>t.indexOf(o)>=0); }"))
        await pg.click('[data-do=playhand]'); await pg.wait_for_timeout(700); ok('Play opens the matching question window',await pg.evaluate(N,'.trivia.mag-t .tri-opt')==4)
        i=await pg.evaluate("ABC_DEBUG.S.pending.card.ans"); await pg.click(f'.trivia.mag-t [data-ans="{i}"]'); await pg.wait_for_timeout(3000); ok('a right answer charges the character',await pg.evaluate("ABC_DEBUG.active(ABC_DEBUG.S.you).atkCharge.length")==1,await pg.evaluate("[ABC_DEBUG.S.pending&&1,ABC_DEBUG.active(ABC_DEBUG.S.you).atkCharge.length]"))
        await pg.evaluate("ABC_DEBUG.busy=false; document.querySelector('.hand .hc.mc-lens').click()"); await pg.wait_for_timeout(500); ok('Lens page',await pg.evaluate(N,'.hand-view .mg-lens')==1); await pg.click('[data-do=playhand]'); await pg.wait_for_timeout(1500); await pg.mouse.move(640,5); await pg.wait_for_timeout(300); ok('Play equips the Lens',await pg.evaluate("!!ABC_DEBUG.S.you.crit")); 
        await pg.evaluate("()=>{ ABC_DEBUG.S.you._lensOpen=true; ABC_DEBUG.render(); }"); await pg.wait_for_timeout(400); ok('equipped Lens opens as a page',await pg.evaluate(N,'.pc-lensinsp .mg-lens')==1); await pg.evaluate("()=>{ ABC_DEBUG.S.you._lensOpen=false; ABC_DEBUG.render(); }")
        await pg.evaluate("()=>{ const D=ABC_DEBUG,S=D.S,c=S.you.team[0]; D.busy=false; c._tookHit=true; c.hp=40; S._handView=null; S.you.hand.unshift({cat:'act',actId:'mercutio_worms_meat',name:\"Worms' Meat\",act:2,deck:'romeojuliet',cid:'t1'}); S._handView=0; D.render(); }"); await pg.wait_for_timeout(400); ok('Act card page',(await pg.evaluate(I.replace("'.magc'","'.hand-view .magc'")) or [''])[0]=='Worms\u2019 Meat'); await pg.click('[data-do=playhand]'); await pg.wait_for_timeout(3000); ok('evolving repaints the board card',await pg.evaluate("(document.querySelector('.you-side .char.mc .mast')||{}).textContent")=='Worms\u2019 Meat'); await pg.close()
        # not this book
        pg=await page(b,FULL,er); await match(pg,('gatsby','daisy'),('romeo','tybalt_1e'),'gatsby','romeojuliet'); ok('a Gatsby deck keeps its own look',await pg.evaluate(N,'.you-side .mc,.hand .mc')==0); ok('its Romeo & Juliet opponent has the magazine look',await pg.evaluate(N,'.opp-side .char.mc')==1); await pg.close()
        # switches
        for nm,st,ls in(('Original','off',{}),('"Printed card frames" off','late',{'abc_pframe':'off'})):
            pg=await page(b,FULL,er,st,ls=ls); await match(pg); ok(nm+': no magazine cards',await pg.evaluate(N,'.mc,.magw,.mast')==0)
            if OLD:
                o=await page(b,OLD,er,st,ls=ls); await match(o)
                for v in("1","S._benchView={side:'you',uid:'umercutio'}","S._benchView=null;S._handView=0","S._handView=3"):
                    d=[]
                    for q in(pg,o): await q.evaluate("s=>{ const S=ABC_DEBUG.S; eval(s); S.log=[]; S.you.deck=[]; S.opp.deck=[]; S.opp.hand=[]; ABC_DEBUG.render(); }",v); await q.wait_for_timeout(500); d.append(await q.evaluate(DOM))
                    d=[__import__('re').sub(r'(--tbf[^;]*;|\bt[0-9a-z]{6,}\b)','',x) for x in d]; ok(f'{nm}: screen is identical to the build without the patch ({v[:22]})',d[0]==d[1],next((d[0][max(0,i-80):i+80]+' <> '+d[1][max(0,i-80):i+80] for i in range(min(map(len,d))) if d[0][i]!=d[1][i]),''))
                await o.close()
            await pg.close()
        # a fault in the new layer must not stop the game
        pg=await page(b,FULL,er); await match(pg); await pg.evaluate("()=>{ ABC_MAGZ.data.late.cards.mercutio=[{toString(){throw new Error('x')}},0,0]; try{ ABC_DEBUG.render(); }catch(e){ window.__t=1; } }"); await pg.wait_for_timeout(300); ok('a broken card entry falls back, no crash',await pg.evaluate("!window.__t&&!!document.querySelector('.you-side .char')")); await pg.close()
        # speed
        t=[]
        for u in(FULL,OLD) if OLD else(FULL,):
            pg=await page(b,u,er); await match(pg); t.append(await pg.evaluate("()=>{ const D=ABC_DEBUG; for(let i=0;i<20;i++) D.render(); const a=performance.now(); for(let i=0;i<60;i++) D.render(); return (performance.now()-a)/60; }")); await pg.close()
        ok('redraw time stays about the same',len(t)<2 or t[0]<t[1]*1.6+2,t); print('   ms per redraw',[round(x,1) for x in t])
        ok('no script errors',not er,er); await b.close(); print(sum(R),'/',len(R)); sys.exit(0 if all(R) else 1)
if __name__=='__main__': asyncio.run(main())
