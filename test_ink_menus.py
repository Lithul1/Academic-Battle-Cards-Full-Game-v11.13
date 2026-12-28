#!/usr/bin/env python3
"""Behavior tests for fix_ink_menus.py, driven through the built game in Chromium.
   python3 test_ink_menus.py dist/academic_battle_cards.html [the build before the patch, to compare every button]"""
import asyncio,sys,os
from playwright.async_api import async_playwright
U=['file://'+os.path.abspath(x) for x in sys.argv[1:3]]; R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:500]))
PRE="""()=>{ const D=ABC_DEBUG,A=D.APP; window.TAP=(k,v)=>{ const x=document.createElement('button'); x.dataset[k]=v; document.querySelector('#game').append(x); x.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true})); };
 window.GO=k=>{ A.indexOpen=false; A.pmCommanders=k==='pmpick2'?(D.DATA||DATA).firsteds.slice(0,2).map(f=>f.id):[]; if(k[0]==='b'&&k[1]===':'){ if(!A.builder) TAP('do','builder'); A.builder.tab=k.slice(2); A.screen='builder'; } else if(k==='index'){ A.screen='menu'; A.indexOpen=true; } else A.screen=k.replace('2',''); D.render(); scrollTo(0,0); }; }"""
V=['difficulty','custom','pmpick','pmpick2','arena','tune','challenges','guide','tutorial','b:ch','b:fe','b:ab','b:bm','b:cr','index']
CMD="()=>[...document.querySelectorAll('#game *')].map(e=>Object.keys(e.dataset).filter(k=>k!=='v').map(k=>k+'='+e.dataset[k]).join('|')+(e.value!==undefined&&e.tagName!=='BUTTON'?'#'+e.value+(e.checked||''):'')+(e.disabled?'!':'')).filter(Boolean).join('\\n')"
TXT="()=>document.querySelector('#game').textContent.replace(/\\p{Extended_Pictographic}|\\u26ca|\\ufe0f|\\s|challenges|\\d+h\\d+m/giu,'')"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        async def new(u,w,h):
            g=await b.new_page(viewport=dict(width=w,height=h)); g.on('pageerror',lambda e:errs.append(str(e)[:200])); await g.add_init_script('{ let s=7; Math.random=()=>{ s=(s*16807)%2147483647; return s/2147483647; }; }'); await g.route('**/drive.google.com/**',lambda r:r.abort()); await g.goto(u); await g.wait_for_timeout(1300); await g.evaluate(PRE); return g
        small={}
        for w,h,n in((1180,900,'computer'),(1500,900,'wide'),(820,1100,'tablet'),(390,844,'phone'),(320,568,'small phone')):
            g=await new(U[0],w,h); wide=[]; emo=[]; miss=[]; clip=[]
            for v in V:
                await g.evaluate('GO',v) if False else await g.evaluate(f"GO({v!r})"); await g.wait_for_timeout(120)
                r=await g.evaluate("""()=>{ const o=[],w=document.createTreeWalker(document.querySelector('#game'),4); let t; while(t=w.nextNode()){ if(t.parentNode.closest('option')) continue; const m=t.data.match(/\\p{Emoji_Presentation}/gu); if(m) o.push(...m); }
                  const vis=e=>{ const r=e.getBoundingClientRect(); return r.width&&r.height&&getComputedStyle(e).visibility!=='hidden'; };
                  return [document.documentElement.scrollWidth<=innerWidth,o,[...document.querySelectorAll('#game use')].filter(u=>!document.querySelector(u.getAttribute('href'))).map(u=>u.getAttribute('href')),
                   [...document.querySelectorAll('#game :is(.bigbtn,.toolbtn,.diff-name,.bd-nm,.bdk-tab,.bdk-start,.bdk-confirm,.sub-h,.pm-cmd,.chs-c)')].filter(e=>vis(e)&&e.scrollWidth>e.clientWidth+3&&getComputedStyle(e).display!=='inline').map(e=>e.className+':'+e.textContent.slice(0,24)) ]; }""")
                if not r[0]: wide.append(v)
                if r[1]: emo.append([v,r[1]])
                if r[2]: miss.append([v,r[2]])
                if r[3]: clip.append([v,r[3][:4]])
            ok(n+': no screen scrolls sideways',not wide,wide); ok(n+': no emoji left',not emo,emo); ok(n+': every icon has a drawing',not miss,miss); ok(n+': no words run out of their buttons',not clip,clip); await g.close()
        g=await new(U[0],1180,900); E=g.evaluate
        if len(U)>1:
            o=await new(U[1],1180,900); bad=[]; tx=[]
            for v in V:
                a=[]; 
                for q in (o,g): await q.evaluate(f"ABC_DEBUG.APP.builder&&0;GO({v!r})"); a.append([await q.evaluate(CMD),await q.evaluate(TXT)])
                if a[0][0]!=a[1][0]: bad.append(v)
                if a[0][1]!=a[1][1]: i=len(os.path.commonprefix([a[0][1],a[1][1]])); tx.append([v,a[0][1][max(0,i-20):i+30],a[1][1][max(0,i-20):i+30]])
            ok('every button, slider and switch is identical to the build before',not bad,bad); ok('every word is identical to the build before',not tx,tx); await o.close()
        await E("GO('difficulty')"); await g.click('[data-diff] >> nth=2'); await g.wait_for_timeout(900); r=await E("[ABC_DEBUG.APP.screen,ABC_DEBUG.APP.difficulty]"); ok('choosing a difficulty moves on',r[0] in('custom','play') ,r)
        await E("ABC_DEBUG.APP.mode='custom'; GO('custom')"); await g.click('[data-deck="hamlet"]'); await g.click('[data-opp="macbeth"]'); r=await E("[ABC_DEBUG.APP.youDeck,ABC_DEBUG.APP.oppDeck]"); ok('a deck and an opponent can be picked',r==['hamlet','macbeth'],r)
        await g.click('[data-do="to-tune"]'); await g.wait_for_timeout(700); ok('Set house rules opens the ledger',await E("ABC_DEBUG.APP.screen")=='tune')
        await E("()=>{ const i=document.querySelector('[data-set=koTarget]'); i.value=5; i.dispatchEvent(new Event('input',{bubbles:true})); i.dispatchEvent(new Event('change',{bubbles:true})); }"); a=await E("ABC_DEBUG.APP.settings.autoBlock"); await g.click('[data-set="autoBlock"]'); r=await E("[ABC_DEBUG.APP.settings.koTarget,ABC_DEBUG.APP.settings.autoBlock]"); ok('a slider and a switch still change the rules',r==[5,not a],r)
        await g.click('[data-do="start"]'); await g.wait_for_timeout(1500); ok('Start the battle starts a match',await E("ABC_DEBUG.APP.screen")=='play')
        await E("()=>{ ABC_DEBUG.APP.screen='menu'; ABC_DEBUG.render(); }")
        await E("GO('pmpick')"); await g.click('.pm-cmd >> nth=0'); await g.click('.pm-cmd >> nth=1'); r=await E("[document.querySelectorAll('.pm-slot.filled').length,document.querySelector('[data-do=pm-build]').disabled]"); ok('Pagemaster: two commanders fill the slots and open the build button',r==[2,False],r)
        await E("GO('arena')"); a=await E("document.querySelectorAll('.toolbtn.on').length"); await g.click('[data-do^="arena-lever"] >> nth=0'); ok('Arena: a rule lever flips',a!=await E("document.querySelectorAll('.toolbtn.on').length"))
        await E("GO('b:bm')"); a=await E("+document.querySelector('.bd-step b').textContent"); await g.click('.bd-step button >> nth=1'); ok('Deck Builder: + adds a Bookmark',await E("+document.querySelector('.bd-step b').textContent")==a+1)
        await g.click('[data-bld="bdtab:ch"]'); a=await E("document.querySelectorAll('.bd-chip.ch.on').length"); await g.click('.bd-chip.ch.on .bd-nm >> nth=0'); ok('Deck Builder: tapping a character takes it out',await E("document.querySelectorAll('.bd-chip.ch.on').length")==a-1)
        await g.click('.bd-pv >> nth=0'); await g.wait_for_timeout(300); ok('Deck Builder: the magnifier opens the card',await E("document.querySelector('#cardPreview').classList.contains('show')"))
        await E("document.querySelector('#cardPreview').remove()"); await E("GO('index')"); await g.fill('#idx-in','zzz'); await g.click('[data-do="index-go"]'); await g.wait_for_timeout(200); ok('Index: a search answers',await E("!!document.querySelector('.idx-msg')"))
        ok('no page errors',not errs,errs); await b.close()
    print(f'{sum(R)}/{len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main())
