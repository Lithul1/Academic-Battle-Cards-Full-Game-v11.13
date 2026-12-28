#!/usr/bin/env python3
"""Behavior tests for fix_library.py, driven through the built game in Chromium.
   python3 test_library.py dist/academic_battle_cards.html"""
import asyncio,sys,os,json
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(sys.argv[1]); R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:400]))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        async def new(save=None,style=None):
            c=await b.new_context(viewport=dict(width=1280,height=800)); g=await c.new_page(); g.er=[]; g.on('pageerror',lambda e:g.er.append(str(e)[:300]))
            await g.goto(URL); await g.wait_for_timeout(900)
            if save is not None or style:
                await g.evaluate("([s,t])=>{ if(s) localStorage.setItem('abc_meta',JSON.stringify(s)); if(t) localStorage.setItem('abc_style_romeojuliet',t); }",[save,style]); await g.reload(); await g.wait_for_timeout(1200)
            return g
        g=await new(); E=g.evaluate
        # ---- art starts locked, unlocks card by card
        r=await E("""()=>{ const L=ABC_LIB, I=L.items('late'), M=ABC_DEBUG.META, D=id=>DATA.characters.romeojuliet.find(c=>c.id===id), a=D('romeo').img, j=D('juliet').img; const o={n:I.length,r:['C','U','R'].map(x=>I.filter(i=>i.r===x).length),own:L.sty('late').own.length,ids:new Set(I.map(i=>i.id)).size,gift:M.earned.packs.filter(p=>p.s==='sty_late').length};
          o.lock=ABC_MAGZ.find(D('romeo'))===null; L.grant(I.find(i=>i.id==='romeo')); L.sync('romeojuliet'); o.on=!!ABC_MAGZ.find(D('romeo')); o.other=ABC_MAGZ.find(D('juliet'))===null; o.jsame=D('juliet').img===j; return o; }""")
        ok('71 art cards: 30 Common, 30 Uncommon, 11 Rare, ids unique',r['n']==71 and r['r']==[30,30,11] and r['ids']==71,r); ok('a new save owns no art and has one gift pack',r['own']==0 and r['gift']==1,r); ok('a locked card has no magazine look',r['lock'],r); ok('one unlock changes that card only',r['on'] and r['other'] and r['jsame'],r)
        await g.wait_for_timeout(600)
        r=await E("""()=>{ const D=DATA.characters.romeojuliet.find(c=>c.id==='romeo'), late=D.img, L=ABC_LIB, s=L.sty('late'); s.off.push('romeo'); L.sync('romeojuliet'); const off=ABC_MAGZ.find(D)===null; s.off=[]; L.sync('romeojuliet'); ABC_STYLE.set('romeojuliet','off'); const sw=ABC_MAGZ.find(D)===null; ABC_STYLE.set('romeojuliet','late'); return {off,sw,back:!!ABC_MAGZ.find(D),names:D.name,hp:D.hp}; }""")
        ok('per-card and whole-book switches turn the art off and on',r['off'] and r['sw'] and r['back'],r)
        r=await E("()=>{ const A=ABC_DEBUG.APP; A.mode='quick'; const o=ABC_LIB.sty('late').own.length, n=ABC_MAGZ.find(DATA.characters.romeojuliet.find(c=>c.id==='juliet')); const c=ABC_LIB.feOwned('juliet_1e'); A.mode=null; return [o,n,c,ABC_LIB.feOwned('juliet_1e')]; }")
        ok('Quickplay lends commanders but never art',r==[1,None,True,False],r)
        # ---- one free commander per book
        r=await E("()=>{ const o={}; DATA.firsteds.forEach(f=>{ (o[f.deck]=o[f.deck]||[]).push(ABC_LIB.feOwned(f.id)?f.id:0); }); return o; }"); lk=('sherlock','othello','wonderland')
        ok('each open book has exactly one commander free, locked books none',all(sum(1 for x in v if x)==(0 if k in lk else 1) for k,v in r.items()),r)
        r=await E("()=>Object.keys(DATA.characters).filter(k=>!['sherlock','othello','wonderland'].includes(k)).map(k=>{ const d=ABC_LIB.starter(k), n=d.fe.length; return [k,n,ABC_LIB.clamp(JSON.parse(JSON.stringify(d))).fe.length]; })"); ok('ready-made decks keep both commanders in a match',all(x[1]==x[2]==2 for x in r),r)
        r=await E("()=>{ const d=JSON.parse(JSON.stringify(ABC_LIB.starter('romeojuliet'))); delete d._starter; return ABC_LIB.clamp(d).fe; }"); ok('your own deck holds only commanders you have',r==['romeo_1e'],r)
        r=await E("""()=>{ const A=ABC_DEBUG.APP; A.mode='custom'; A.youDeck='romeojuliet'; A.oppDeck='gatsby'; A.customDeck=null; A.drawnMode=false; ABC_DEBUG.noAI=true; ABC_DEBUG.startBattle(); const S=ABC_DEBUG.S, f=P=>P.team.filter(c=>c.fe).length+P.hand.concat(P.deck).filter(c=>c.fe||(c._cdef&&c._cdef.fe)).length; const r=[f(S.you),f(S.opp),S.you.team.length,S.opp.team.length]; ABC_DEBUG.stopTurnTimer(); return r; }"""); ok('Custom Play starts with both commanders on each side',r[0]==2 and r[1]==2,r)
        # ---- packs
        g=await new(dict(ip=100000,commanders=[],packs=0)); E=g.evaluate
        r=await E("""()=>{ const L=ABC_LIB, M=ABC_DEBUG.META; ABC_DEBUG.APP.mode='scrim'; const kill=()=>['abcBooster','packOverlay'].forEach(i=>{const e=document.getElementById(i); e&&e.remove();}); let n=0, dup=0, ip=M.ip; while(L.progress('sty_late').got<71&&n<60){ const a=L.sty('late').own.length; L.open('sty_late','silver'); kill(); if(new Set(L.sty('late').own).size!==L.sty('late').own.length) dup++; n++; } const spent=ip-M.ip, w=M.ip; L.open('sty_late','gold'); kill(); return {n,dup,spent,left:M.ip===w,p:L.progress('sty_late'),done:L.done('romeojuliet')}; }""")
        ok('Silver packs finish Late Edition with no duplicates',r['p']['got']==71 and r['dup']==0 and r['n']<=16 and r['spent']==100*r['n'],r); ok('a finished set refuses to take IP',r['left'],r); ok('art alone does not finish the book',not r['done'],r)
        r=await E("""()=>{ const L=ABC_LIB, M=ABC_DEBUG.META, kill=()=>['abcBooster','packOverlay'].forEach(i=>{const e=document.getElementById(i); e&&e.remove();}); const s=L.sty('late'), I=L.items('late'); s.own=I.filter(i=>i.r!=='R').map(i=>i.id); const w=M.ip; L.open('sty_late','bronze'); kill(); const a=M.ip===w; L.open('sty_late','silver'); kill(); return [a,L.sty('late').own.length>60]; }"""); ok('Bronze refuses when only Rares are left; Silver still works',r==[True,True],r)
        r=await E("""()=>{ const L=ABC_LIB, M=ABC_DEBUG.META, kill=()=>['abcBooster','packOverlay'].forEach(i=>{const e=document.getElementById(i); e&&e.remove();}), o={}; ['modern_hamlet','frankenstein_2077','sengekokujo','base'].forEach(id=>{ let n=0; while(L.progress(id).got<L.progress(id).total&&n<200){ L.open(id,'gold'); kill(); n++; } o[id]=[L.progress(id).got,L.progress(id).total,n]; }); return o; }""")
        ok('every set can be finished; Sengekokujo holds all 46',all(v[0]==v[1] for v in r.values()) and r['sengekokujo'][1]==46,r)
        ok('no errors while opening packs',not g.er,g.er)
        r=await E("()=>{ const M=ABC_DEBUG.META; return ['romeojuliet','odyssey','gatsby','crucible','hamlet','frankenstein','oz','macbeth','tewwg','modern_hamlet','frankenstein_2077','sengekokujo'].map(k=>[k,ABC_LIB.done(k)||k==='romeojuliet']).filter(x=>!x[1]); }"); ok('every open book and expansion can reach its Master Set',r==[],r)
        r=await E("()=>{ const d=ABC_LIB.starter('macbeth'); delete d._starter; d.edbm={'mac2:bm:onryo':1}; return ABC_LIB.clamp(d).edbm; }"); ok('booster-only Bookmarks can go in a deck',r=={'mac2:bm:onryo':1},r)
        # ---- rewards, through real taps
        await E("()=>{ ABC_LIB.all('late'); ABC_DEBUG.scrimOpen(); }"); await g.click('[data-scrim="vtab:library"]'); await g.click('.lb-shelf [data-scrim="lb:open:romeojuliet"]')
        w=await E("[ABC_DEBUG.META.ip,window.CARD_BACK]")
        for i in range(4): await g.click(f'[data-scrim="lb:claim:{i}"]'); await g.wait_for_timeout(100)
        r=await E("()=>{ const M=ABC_DEBUG.META; ABC_DEBUG.handleScrim('lb:claim:0'); return [M.ip,window.CARD_BACK,M.earned.packs.filter(p=>p.s&&p.t==='silver').length,document.querySelectorAll('.lb-stp .y').length]; }"); ok('four rewards: +250 IP, one Silver pack, the card back, each once',r[0]==w[0]+250 and r[1]!=w[1] and r[2]==1 and r[3]==4,[w[0],r[0],r[2:]])
        await g.click('[data-scrim="lb:master"]'); r=await E("[document.querySelector('.lb-pk h2').textContent,!!document.querySelector('.lb-pk .lb-big:not(.m) img')]"); ok('Master reward: title and Romi & Julian',r==['Master of Verona',True],r)
        await g.click('[data-scrim="lb:close"]'); await g.click('[data-scrim="vtab:profile"]'); ok('the title shows on the profile card','Master of Verona' in await g.inner_text('.lc-card'))
        # ---- saves
        r=await E("()=>{ const c=ABC_LIB.encode(), d=ABC_LIB.decode(c); return [d.snap&&d.snap.lib.sty.late.own.length,d.snap&&d.snap.lib.title,c.length]; }"); ok('a Transcript Code carries the Library',r[0]==71 and r[1]=='romeojuliet',r)
        n=await E("ABC_DEBUG.META.earned.packs.length"); await g.reload(); await g.wait_for_timeout(1500); r=await E("()=>[ABC_LIB.sty('late').own.length,ABC_LIB.lib().back,window.CARD_BACK.length,!!ABC_MAGZ.find(DATA.characters.romeojuliet[0]),ABC_DEBUG.META.earned.packs.length]"); ok('everything survives a reload, and the gift is given once',r[0]==71 and r[1]=='ink' and r[3] and r[4]==n,r+[n])
        code=await E("()=>{ const c=ABC_LIB.encode(); return c; }")
        g2=await new(); r=await g2.evaluate("""c=>{ const a=JSON.parse(decodeURIComponent(escape(atob(c.split('-')[1])))), old=a.slice(0,-1), ck=s=>{ let h=5381; for(let i=0;i<s.length;i++) h=((h*33)^s.charCodeAt(i))>>>0; return ('0000'+h.toString(36)).slice(-4); }, p=btoa(unescape(encodeURIComponent(JSON.stringify(old)))).replace(/=+$/,''), d=ABC_LIB.decode('LUL2-'+p+'-'+ck(p)); if(d.err) return d; ABC_LIB.restore(d.snap); const ip=ABC_DEBUG.META.ip, o=ABC_LIB.sty('late').own.length; ABC_LIB.restore(ABC_LIB.decode(c).snap); return [ip,o,ABC_LIB.sty('late').own.length]; }""",code); ok('an older code still restores; a new one restores the art too',r[1]==0 and r[2]==71,r)
        # ---- upgrading a save made before this patch
        g=await new(dict(ip=40,commanders=['juliet_1e'],packs=3,decks=['sherlock'],deckCards=dict(sherlock=dict(ch=[],ab=[]))),'late'); E=g.evaluate
        r=await E("[ABC_LIB.feOwned('juliet_1e'),ABC_LIB.feOwned('romeo_1e'),ABC_LIB.feOwned('tybalt_1e'),ABC_LIB.feOwned('holmes_1e'),ABC_LIB.feOwned('moriarty_1e'),ABC_LIB.sty('late').own.length]"); ok('an old save keeps pulled commanders; the old art switch no longer unlocks everything',r==[True,True,False,True,False,0],r)
        # ---- the gift pack, the Library links, old tabs
        await E("ABC_DEBUG.scrimOpen()"); await g.click('[data-scrim="vtab:shop"]'); await g.click('[data-scrim^="earned:"]'); await g.wait_for_timeout(400); r=await E("[ABC_LIB.sty('late').own.length,ABC_LIB.lib().fresh.length,ABC_DEBUG.META.ip]"); ok('the gift opens from Late Edition: 5 new cards, no IP spent',r==[5,5,40],r)
        await E("document.getElementById('abcBooster').remove()"); await E("ABC_DEBUG.handleScrim('vtab:archive')"); ok('old tab names open the Library',await g.locator('.lb-hd').count()==1); r=await E("[...document.querySelectorAll('.vtab')].map(e=>e.textContent.trim())"); ok('five Vault tabs',len(r)==5,r); ok('no testing button',await g.locator('[data-scrim="devunlock"]').count()==0)
        # ---- counts agree everywhere, every page and every card opens
        r=await E("""()=>{ const L=ABC_LIB, H=ABC_DEBUG.handleScrim, bad=[]; let cards=0; ['romeojuliet','odyssey','gatsby','crucible','hamlet','frankenstein','sherlock','oz','macbeth','tewwg','modern_hamlet','frankenstein_2077','sengekokujo','shared'].forEach(b=>{ L.sets(b).forEach(s=>{ H('lb:open:'+b); H('lb:set:'+s.id); ['all','got','mis','new'].forEach(f=>{ H('lb:flt:'+f); const n=+document.querySelector('.lb-flt [aria-pressed=true] b').textContent, t=document.querySelectorAll('.lb-tl').length, w=f==='new'?0:s.words.filter(x=>f==='all'||x.own===(f==='got')).length; if(n!==t+w) bad.push([b,s.id,f,n,t,w]); }); H('lb:flt:all');
            s.items.forEach(i=>{ H('lb:card:'+i.key); cards++; const d=document.querySelector('#lbDlg .lb-big'); if(!d||!d.firstElementChild||!d.innerText.trim()||/undefined|\\[object|NaN/.test(d.innerText)) bad.push([b,i.key,(d||{}).innerText]); }); }); });
          document.getElementById('lbDlg').close(); return [bad,cards]; }"""); ok(f'filters match their counts and all {r[1]} cards open cleanly',r[0]==[] and r[1]>400,r[0][:6])
        r=await E("()=>['modern_hamlet','frankenstein_2077','sengekokujo'].map(k=>[ABC_LIB.progress(k).total,ABC_LIB.sets(k).reduce((a,s)=>a+s.all,0)])"); ok('Shop and Library agree on every expansion total',all(a==c for a,c in r),r)
        r=await E("()=>{ ABC_DEBUG.handleScrim('lb:open:romeojuliet'); ABC_DEBUG.handleScrim('lb:set:base'); return document.querySelector('.lb').innerHTML; }"); a=await E("DATA.abcs.romeojuliet.slice(0,30).map(q=>q.opts[q.ans]).filter(x=>x.length>12)"); ok('the question list never shows answers','correct' not in r and 'opts' not in r,'')
        ok('no page errors',not g.er,g.er); await b.close()
    print(f'{sum(R)}/{len(R)} passed'); sys.exit(0 if all(R) else 1)
asyncio.run(main())
