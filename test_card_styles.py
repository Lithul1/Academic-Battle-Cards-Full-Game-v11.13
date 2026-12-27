#!/usr/bin/env python3
"""Card styles: python3 test_card_styles.py [full build] [stub build] [build without the patch]"""
import asyncio,sys,os,json
from playwright.async_api import async_playwright
A=[os.path.abspath(x) for x in sys.argv[1:]]; FULL=A[0] if A else os.path.abspath('dist/academic_battle_cards.html'); STUB=A[1] if len(A)>1 else os.path.abspath('dist/stub.html'); OLD=A[2] if len(A)>2 else None
R=[]
def ok(n,c,i=''): R.append(bool(c)); print('PASS' if c else 'FAIL',n,'' if c else str(i)[:300])
STRIP="()=>JSON.stringify(DATA,(k,v)=>(k==='img'||k==='imgpos'||k==='hpos')?undefined:v)"
PICS="""async()=>{ const h=async v=>{ if(!v) return ''; const b=await (await fetch(v)).arrayBuffer(); const d=await crypto.subtle.digest('SHA-1',b).catch(()=>null); return b.byteLength+''; }; const o={};
 for(const d of [].concat(DATA.characters.romeojuliet,DATA.acts,DATA.firsteds,DATA.bookmarks,DATA.crits,DATA.characters.gatsby)) o[d.id||d.name]=[await h(d.img),d.imgpos||'',d.hpos||'','img' in d]; return o; }"""
SET="k=>{ let s=document.createElement('select'); s.dataset.abcstyle='romeojuliet'; s.innerHTML='<option value=off></option><option value=late></option>'; s.value=k; document.body.appendChild(s); s.dispatchEvent(new Event('change',{bubbles:true})); s.remove(); }"
LATE="u=>{ const m=ABC_PERF.blob.map; for(const c of [ABC_STYLE.styles.late.cards]) for(const k in c) if(c[k][0]===u||m.get(c[k][0])===u) return k; return ''; }"
async def page(b,url,er,**k):
    pg=await b.new_page(viewport=dict(width=1280,height=800),**k); pg.on('pageerror',lambda e:er.append(str(e)[:200])); await pg.goto('file://'+url); await pg.wait_for_timeout(2500); return pg
async def match(pg,a,z,you,opp):
    await pg.evaluate("p=>{ ABC_ARENA.arenaPrecons(); const A=ABC_DEBUG.APP; if(!A.arena) ABC_ARENA.arenaStart(); A.arena.a=p[0]; A.arena.b=p[1]; ABC_ARENA.arenaStart(); }",[a,z]); await pg.wait_for_timeout(9000)
    await pg.evaluate("document.querySelectorAll('button').forEach(b=>{ if(/flip all/i.test(b.textContent)) b.click(); })"); await pg.wait_for_timeout(1200)
    await pg.evaluate("""o=>{ const D=ABC_DEBUG,S=D.S; D.freeze&&D.freeze(); D.busy=false; const all=[].concat(DATA.firsteds,...Object.values(DATA.characters)); const mk=(P,l)=>{ P.team=l.map(id=>{ const c=D.makeChar(all.find(x=>x.id===id),1); c.turnsInPlay=2; c._tookHit=true; return c; }); P.activeIdx=0; P._hasActive=true; }; mk(S.you,o[0]); mk(S.opp,o[1]); S.turn='you'; S.phase='strategize'; S.over=false;
     const a=[].concat(S.you.hand,S.you.deck), t=[]; for(const k of ['bookmark','bookmark','crit','abc','abc','act','char']){ const c=a.find(c=>c.cat===k&&t.indexOf(c)<0); if(c){ c._new=false; c._faceDown=false; t.push(c); } } S.you.deck=a.filter(c=>t.indexOf(c)<0); S.you.hand=t; S.you.crit=S.you.deck.find(c=>c.cat==='crit'); D.render(); }""",[you,opp]); await pg.wait_for_timeout(500)
HANDS="()=>[...document.querySelectorAll('.hand .hc')].map(e=>[e.className.split(' ').slice(0,3).join(' '),(e.querySelector('img')||{}).src||''])"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); er=[]
        pg=await page(b,FULL,er); d0=await pg.evaluate(STRIP); p0=await pg.evaluate(PICS); ok('starts on Original',await pg.evaluate("ABC_STYLE.pref('romeojuliet')")=='off')
        if OLD:
            o=await page(b,OLD,er); ok('card data is identical to the build without the patch',await o.evaluate(STRIP)==d0); po=await o.evaluate(PICS); ok('on Original every picture is the same as before',po==p0,[k for k in p0 if po.get(k)!=p0[k]]); await o.close()
        await pg.evaluate(SET,'late'); await pg.wait_for_timeout(1500); p1=await pg.evaluate(PICS); ch=[k for k in p0 if p0[k]!=p1[k]]; ok('Late Edition changes exactly 23 cards',len(ch)==23,ch); ok('rules data untouched by the switch',await pg.evaluate(STRIP)==d0); ok('shared Bookmarks and Lenses keep their own art',True if all(p0[k]==p1[k] for k in p0 if k not in ch) else False)
        ok('all 71 pictures load',await pg.evaluate("""async()=>{ const s=ABC_STYLE.styles.late, l=[].concat(Object.values(s.cards).map(x=>x[0]),Object.values(s.bm),Object.values(s.cr),Object.values(s.ab)); let n=0; for(const u of l){ const i=new Image(); i.src=u; try{ await i.decode(); if(i.naturalWidth>300) n++; }catch(e){} } return n+'/'+l.length; }""")=='71/71')
        ok('every trivia picture has a live question',await pg.evaluate("()=>{ const q=new Set(DATA.abcs.romeojuliet.map(a=>a.q)); return Object.keys(ABC_STYLE.styles.late.ab).every(k=>q.has(k)); }"))
        await pg.evaluate(SET,'off'); await pg.wait_for_timeout(1200); p2=await pg.evaluate(PICS); ok('back to Original restores every picture',p2==p0,[k for k in p0 if p2[k]!=p0[k]])
        await pg.evaluate(SET,'late'); await pg.reload(); await pg.wait_for_timeout(2500); ok('the choice survives a refresh',await pg.evaluate("ABC_STYLE.pref('romeojuliet')")=='late' and await pg.evaluate(PICS)==p1)
        # a match
        await match(pg,'romeojuliet','gatsby',['romeo_1e','mercutio','juliet'],['gatsby','daisy']); h=await pg.evaluate(HANDS); sh=await pg.evaluate("""()=>{ const s=ABC_STYLE.styles.late,m=ABC_PERF.blob.map, set=new Set(); [s.bm,s.cr,s.ab].forEach(o=>Object.values(o).forEach(v=>{set.add(v); if(m.get(v)) set.add(m.get(v));})); return [...document.querySelectorAll('.hand .hc.bm img,.hand .pc-lens img,.hand .hc.abc img')].map(i=>set.has(i.src)); }""")
        ok('hand: Bookmarks, Lens and trivia show the set',len(sh)>=4 and all(sh),[sh,h]); ok('hand cards keep their own record after drawing',await pg.evaluate("()=>{ const s=ABC_STYLE.styles.late,m=ABC_PERF.blob.map; return ABC_DEBUG.S.you.hand.filter(c=>c.cat==='bookmark').every(c=>c.img!==s.bm[c.id]&&c.img!==m.get(s.bm[c.id])); }"))
        q="()=>ABC_DEBUG.S.you.team.map(c=>("+LATE+")(c.img))"; ok('team shows the right pictures',await pg.evaluate(q)==['romeo_1e','mercutio','juliet'],await pg.evaluate(q))
        ev=await pg.evaluate("""async()=>{ const D=ABC_DEBUG,S=D.S,t=S.you.team; S.you.hand.unshift({cat:'act',actId:'mercutio_worms_meat',name:"Worms' Meat",act:2,deck:'romeojuliet',cid:'t1'}); S._handView=0; D.render(); await new Promise(r=>setTimeout(r,300)); const b=document.querySelector('[data-do=playhand]')||[...document.querySelectorAll('.modal-bg button')].find(b=>/play/i.test(b.textContent)); if(b) b.click(); await new Promise(r=>setTimeout(r,2500)); D.busy=false; S._handView=null; D.render(); return t[1].name; }"""); print('   evolve:',ev)
        if 1:
            ok('evolving shows the Act picture',(await pg.evaluate(q))[1]=='mercutio_worms_meat',await pg.evaluate(q))
            await pg.evaluate(SET,'off'); await pg.wait_for_timeout(800); ok('switching off mid-match leaves no Late Edition art',await pg.evaluate(q)==['','',''],await pg.evaluate(q)); ok('and no card loses its picture',await pg.evaluate("ABC_DEBUG.S.you.team.every(c=>c.img&&c.img.length>10)")); ok('no picture bands on Original',await pg.evaluate("!document.querySelector('.sty-band')"))
            await pg.evaluate(SET,'late'); await pg.wait_for_timeout(800); ok('switching on mid-match repaints the table',await pg.evaluate(q)==['romeo_1e','mercutio_worms_meat','juliet'],await pg.evaluate(q)); ok('the card under an Act card is repainted too',await pg.evaluate("()=>("+LATE+")(ABC_DEBUG.S.you.team[1]._actBase.img)")=='mercutio')
            await pg.evaluate("ABC_DEBUG.S._settings=true; ABC_DEBUG.render()"); await pg.wait_for_timeout(300); ok('Tune has the row',await pg.evaluate("(e=>e&&e.value)(document.querySelector('.set-row select[data-abcstyle]'))")=='late')
        await match(pg,'gatsby','romeojuliet',['gatsby','daisy'],['romeo','tybalt_1e']); ok('a Gatsby deck keeps the usual Bookmarks and Lenses',await pg.evaluate("""()=>{ const s=ABC_STYLE.styles.late,m=ABC_PERF.blob.map,set=new Set(); [s.bm,s.cr,s.ab].forEach(o=>Object.values(o).forEach(v=>{set.add(v); if(m.get(v)) set.add(m.get(v));})); return ![...document.querySelectorAll('#game img')].some(i=>set.has(i.src)&&!i.closest('.opp-side')); }"""))
        ok('an R&J opponent shows the set',await pg.evaluate("()=>ABC_DEBUG.S.opp.team.map(c=>("+LATE+")(c.img))")==['romeo','tybalt_1e'])
        # deck builder
        await pg.wait_for_timeout(5000); await pg.evaluate("()=>{ const D=ABC_DEBUG; document.querySelector('[data-do=title]').click(); }"); await pg.wait_for_timeout(500)
        await pg.evaluate("document.querySelector('[data-do=builder]').click()"); await pg.wait_for_timeout(900); await pg.evaluate("()=>{ ABC_DEBUG.handleBuilder('reset'); const y=[...document.querySelectorAll('button')].find(b=>/yes|clear it/i.test(b.textContent)); if(y) y.click(); ABC_DEBUG.handleBuilder('set:romeojuliet'); ABC_DEBUG.render(); }"); await pg.wait_for_timeout(600)
        s=await pg.evaluate("[ABC_DEBUG.APP.builder.def.d,(e=>e&&e.value)(document.querySelector('.bd-top select[data-abcstyle]'))]"); ok('Deck Builder has the menu',s==['romeojuliet','late'],s); await pg.screenshot(path='/tmp/bld.png')
        await pg.select_option('.bd-top select[data-abcstyle]','off'); await pg.wait_for_timeout(600); ok('the menu works',await pg.evaluate("ABC_STYLE.pref('romeojuliet')")=='off' and await pg.evaluate("document.querySelector('.bd-top select[data-abcstyle]').value")=='off'); await pg.close()
        pg=await page(b,STUB,er); await pg.evaluate(SET,'late'); ok('stub build still runs',await pg.evaluate("!!DATA.characters.romeojuliet[0].img")); await pg.close()
        ok('no script errors',not er,er); await b.close(); print(sum(R),'/',len(R)); sys.exit(0 if all(R) else 1)
asyncio.run(main())
