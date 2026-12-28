#!/usr/bin/env python3
"""Behavior tests for fix_ink_match.py, driven through the built game in Chromium.
   python3 test_ink_match.py dist/academic_battle_cards.html [the build before the patch, to compare]"""
import asyncio,sys,os,io,hashlib
from playwright.async_api import async_playwright
U=['file://'+os.path.abspath(x) for x in sys.argv[1:3]]; R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:500]))
SEED="{ let s=11; Math.random=()=>{ s=(s*16807)%2147483647; return s/2147483647; }; try{localStorage.setItem('abc_intro','off')}catch(e){} }"
PRE="""()=>{ const D=ABC_DEBUG; const S=()=>D.S; const abc=()=>S().you.deck.concat(S().you.hand).filter(c=>c&&c.cat==='abc');
 const W={ attack:s=>{s.pending={card:abc().find(c=>c.type==='ATTACK'),handIdx:0};}, block:s=>{const c=abc().find(c=>c.type==='BLOCK'); s.pending={card:c,handIdx:0,_retried:true,_wrongPick:(c.ans+1)%4};}, reading:s=>{s._af={stage:'offer',side:'you'};},
 climax:s=>{const c=abc()[0]; s._actGate={cid:'x',q:{q:c.q,opts:c.opts,ans:c.ans,tag:'climax'},picked:(c.ans+1)%4};}, choice:s=>{s.picker={title:'Which one?',options:[{label:'First',val:1},{label:'Second',val:2}]};},
 pile:s=>{s.you.discard=abc().slice(0,5); s.you.grave=[s.you.team[1]]; s.viewPile='you'; s.phase='strategize'; s.turn='you'; s.you.attachesLeft=2; s._mgPick=1;}, retry:s=>{s._ip={side:'you',pend:{card:abc()[0],handIdx:0},picks:[1]};},
 opening:s=>{s.drawn=true; s._mullPop=true; s.mullCount=1;}, card:s=>{s._handView=s.you.hand.findIndex(c=>c.cat==='abc');}, bookmark:s=>{const i=s.you.hand.findIndex(c=>c.cat!=='abc'); s._handView=i; s._discConfirm=i;}, boss:s=>{s._bossReveal='claystation';}, won:s=>{s.over=true; s.winner='you';}, lost:s=>{s.over=true; s.winner='opp';}, settings:s=>{s._settings=true;} };
 window.WINS=Object.keys(W); window.OPEN=k=>{ const s=S(); Object.assign(s,{pending:null,defend:null,picker:null,viewPile:null,over:false,_af:null,_ip:null,_actGate:null,_bossReveal:null,_handView:null,_benchView:null,_mullPop:false,_settings:false,_mgPick:null,_discConfirm:null,drawn:false}); if(k) W[k](s); D.render(); const x=document.getElementById('abcPxOver'); if(x) x.remove(); };
 D.APP.mode='custom'; D.APP.youDeck='gatsby'; D.APP.oppDeck='macbeth'; D.APP.screen='tune'; D.render(); }"""
CMD="()=>[...document.querySelectorAll('.modal-bg,.modal-bg *')].map(e=>Object.keys(e.dataset).map(k=>k+'='+e.dataset[k]).join('|')+(e.getAttribute('onclick')||'')+(e.disabled?'!':'')).filter(Boolean).join('\\n')"
TXT="()=>[...document.querySelectorAll('.modal-bg')].map(e=>e.textContent).join().replace(/\\p{Extended_Pictographic}|[\\u26ca\\u25b6\\u21c4\\u2715\\ufe0f]|\\s/giu,'')"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); errs=[]
        async def new(u,w,h):
            g=await b.new_page(viewport=dict(width=w,height=h)); g.on('pageerror',lambda e:errs.append(str(e)[:200])); await g.add_init_script(SEED); await g.goto(u); await g.wait_for_timeout(1300); await g.evaluate(PRE); await g.click('[data-do=start]'); await g.wait_for_timeout(2500); await g.evaluate("ABC_DEBUG.freeze()"); return g
        for w,h,n in((1180,860,'computer'),(390,844,'phone'),(320,568,'small phone'),(844,390,'phone on its side')):
            g=await new(U[0],w,h); bad=[]; emo=[]; miss=[]; small=[]
            for v in await g.evaluate("WINS"):
                await g.evaluate(f"OPEN({v!r})"); await g.wait_for_timeout(260)
                r=await g.evaluate("""()=>{ const m=[...document.querySelectorAll('.modal-bg')].pop(); if(!m) return null; const x=m.firstElementChild, q=x.getBoundingClientRect(), o=[]; const w=document.createTreeWalker(m,4); let t; while(t=w.nextNode()){ if(t.parentNode.closest('option,.hc,.hv-card')) continue; const e=t.data.match(/\\p{Emoji_Presentation}|[\\u2694\\u26ca\\u2620\\u26a0]/gu); if(e) o.push(...e); }
                  const btn=[...m.querySelectorAll('button')].filter(b=>b.offsetWidth&&!b.closest('.hc,.hv-card')); return [q.left>=-1&&q.right<=innerWidth+1&&q.top>=-1&&(q.bottom<=innerHeight+1||m.scrollHeight>m.clientHeight), (x.matches('.hand-view')||x.scrollWidth<=x.clientWidth+2)&&btn.every(b=>b.matches('.hv2-b')||b.scrollWidth<=b.clientWidth+3), o, [...m.querySelectorAll('use')].filter(u=>!document.querySelector(u.getAttribute('href'))).length, btn.filter(b=>b.offsetHeight<44).map(b=>b.textContent.trim()+b.offsetHeight)]; }""")
                if not r: bad.append(v+' did not open'); continue
                if not(r[0] and r[1]): bad.append([v,r[:2]])
                if r[2]: emo.append([v,r[2]])
                if r[3]: miss.append(v)
                if r[4]: small.append([v,r[4]])
            ok(n+': every window opens, fits and keeps its words inside',not bad,bad); ok(n+': no emoji left',not emo,emo); ok(n+': every icon has a drawing',not miss,miss); ok(n+': every button is big enough to tap',not small,small); await g.close()
        g=await new(U[0],1180,860); E=g.evaluate
        if len(U)>1:
            o=await new(U[1],1180,860); c=[]; t=[]
            for v in await E("WINS"):
                a=[]
                for q in(o,g): await q.evaluate(f"OPEN({v!r})"); await q.wait_for_timeout(200); a.append([await q.evaluate(CMD),await q.evaluate(TXT)])
                if a[0][0]!=a[1][0]: c.append(v)
                if a[0][1]!=a[1][1] and v not in('won','lost'): t.append([v,a[0][1][:90],a[1][1][:90]])
            ok('every button and command is identical to the build before',not c,c); ok('every word is identical to the build before',not t,t)
            s=[]
            for q in(o,g): await q.evaluate("OPEN(null)"); await q.wait_for_timeout(300); s.append(await q.evaluate("[...document.querySelectorAll('#game *')].map(e=>{ const r=e.getBoundingClientRect(),c=getComputedStyle(e); return e.className+[r.x,r.y,r.width,r.height].map(Math.round)+c.color+c.backgroundColor+c.fontFamily+c.fontSize; }).join('\\n')"))
            ok('with no window open the board is identical',s[0]==s[1],[ (x,y) for x,y in zip(s[0].split('\n'),s[1].split('\n')) if x!=y][:2]); await o.close()
        await E("OPEN(null)"); await E("()=>{ const s=ABC_DEBUG.S; s.turn='you'; s.phase='strategize'; s.you.attachesLeft=2; ABC_DEBUG.render(); const i=s.you.hand.findIndex(c=>c.cat==='abc'); ABC_DEBUG.openTrivia(s.you.hand[i],i,s.you.team[s.you.activeIdx].uid); }"); await g.wait_for_timeout(500)
        if await E("!!ABC_DEBUG.S.pending"):
            a=await E("ABC_DEBUG.S.pending.card.ans"); await g.click(f'[data-ans="{a}"]'); await g.wait_for_timeout(1500); ok('trivia: a right answer still counts',await E("!ABC_DEBUG.S.pending&&(ABC_DEBUG.S.you.team[ABC_DEBUG.S.you.activeIdx].atkCharge.length+ABC_DEBUG.S.you.team[ABC_DEBUG.S.you.activeIdx].blkCharge.length)>0"))
        else: ok('trivia opens',False,'no question')
        await E("OPEN('pile')"); await g.click('.viewer .pl.pick >> nth=2'); ok('discard pile: a card can be picked to reclaim',await E("ABC_DEBUG.S._mgPick")==2)
        await g.click('.mg-no'); ok('discard pile: Close closes it',await E("!ABC_DEBUG.S.viewPile"))
        await E("OPEN('card')"); await g.click('[data-do=closehand].hv2-b'); ok('an opened card closes',await E("ABC_DEBUG.S._handView==null"))
        await E("OPEN(null)"); r=await E("""()=>{ const D=ABC_DEBUG,s=D.S; s.turn='opp'; s.phase='engage'; const o=s.opp.team[s.opp.activeIdx],y=s.you.team[s.you.activeIdx],q=s.you.deck.concat(s.you.hand).filter(c=>c.cat==='abc'); o.status={}; y.status={}; y.hp=y.maxHp; o.atkCharge=s.opp.deck.concat(s.opp.hand).filter(c=>c.type==='ATTACK').slice(0,6); y.blkCharge=q.filter(c=>c.type==='BLOCK').slice(0,4); D.busy=false; window._hp=y.hp; D.performAttack('opp','atk'); return 1; }"""); await g.wait_for_timeout(1800); a=await E("!!document.querySelector('.defend')"); ok('defend: an attack opens the window',a)
        if a: await g.click('[data-def="0"]'); await g.wait_for_timeout(2500); ok('defend: taking the hit costs HP',await E("!document.querySelector('.defend')&&ABC_DEBUG.S.you.team.some(c=>c.hp<c.maxHp)"))
        await E("OPEN('won')"); await g.wait_for_timeout(300); ok('the result reads as words',(await E("getComputedStyle(document.querySelector('.over-title'),'::before').content")).lower().find('win')>=0); await g.click('[data-do=rematch]',force=True); await g.wait_for_timeout(1500); ok('Rematch starts again',await E("ABC_DEBUG.APP.screen==='play'&&!ABC_DEBUG.S.over"))
        ok('no page errors',not errs,errs); await b.close()
    print(f'{sum(R)}/{len(R)}'); sys.exit(0 if all(R) else 1)
asyncio.run(main())
