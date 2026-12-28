#!/usr/bin/env python3
"""Behavior tests for fix_ink_tome.py, driven through the built game in Chromium.
   python3 test_ink_tome.py dist/academic_battle_cards.html"""
import asyncio,sys,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(sys.argv[1]); R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:500]))
PRE="""()=>{ const s=document.querySelector('.ti-skip'); s&&s.click(); const D=ABC_DEBUG,S=D.SCRIM; D.scrimOpen(); D.scrimStartKit('macbeth'); D.scrimSave();
 window.Q=()=>{ S.quest=S.quest||{}; Object.assign(S.quest,{q:'flourish',prog:1,tier:0,oath:'austerity',seen:[],set:true,_oathPicked:true,key:'A'+S.act}); };
 window.GO=(v,o)=>{ D.APP.screen='scrim'; if(v==='board'){ S.quest=null; S.view='map'; } else { Q(); if(o) Object.assign(S,o); if(v.indexOf('tab:')===0){ S.view='shop'; D.handleScrim('v'+v); return; } S.view=v; } D.render(); }; }"""
V=[('kit',''),('map',''),('board',''),('archives',"{draft:[{t:'ab',d:'macbeth',i:0},{t:'bm',i:2},{t:'art',id:'rosetta'}]}"),('reward',"{draft:[{t:'bm',i:1}],_gainedArt:'redpen'}"),('rest',''),('fair','{lf:20}'),('rundeck',"{_deckTab:'deck'}"),('rundeck',"{_deckTab:'team'}"),('rundeck',"{_deckTab:'art',artifacts:['journal','spine','overdue']}"),('bossreward',"{bossReward:DATA.firsteds.slice(0,3).map(f=>f.id)}"),('corruptedreward',''),('doctoralchoice',''),('dead',''),('tab:profile',''),('tab:shop',''),('tab:library',''),('tab:bestiary','')]+[('event',"{event:'%s',_eventResult:null}"%e) for e in('vending','extracredit','professor','overdue','substitute','lostfound','studygroup','mysterymeat','careerfair')]
LEFT="()=>{ const o=[],w=document.createTreeWalker(document.querySelector('.scrim-wrap').parentNode,4); let t; while(t=w.nextNode()){ const m=t.data.match(/\\p{Emoji_Presentation}/gu); if(m) o.push(...m); } return [o,[...document.querySelectorAll('.scrim-wrap .ik use')].filter(u=>!document.querySelector(u.getAttribute('href'))).length,/&lt;svg|<svg/.test(document.querySelector('.scrim-wrap').innerText)]; }"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); all_=[]
        async def new(vw,vh,**k):
            c=await b.new_context(viewport=dict(width=vw,height=vh),**k); g=await c.new_page(); g.er=[]; all_.append(g); g.on('pageerror',lambda e:g.er.append(str(e)[:300])); await g.goto(URL); await g.wait_for_timeout(1200); await g.evaluate(PRE); return g
        for vw,vh,n in((1180,1000,'computer'),(390,844,'phone')):
            g=await new(vw,vh); bad=[]; wide=[]; emo=[]
            for v,o in V:
                await g.evaluate(f"GO({v!r}{','+o if o else ''})"); await g.wait_for_timeout(120); r=await g.evaluate(LEFT)
                if r[0]: emo.append([v,o,r[0]])
                if r[1] or r[2]: bad.append([v,r[1:]])
                if not await g.evaluate("document.documentElement.scrollWidth<=innerWidth"): wide.append(v)
            ok(n+': no emoji left on any of the %d pages'%len(V),not emo,emo); ok(n+': every icon is drawn, none printed as text',not bad,bad); ok(n+': no page scrolls sideways',not wide,wide)
        g=await new(1180,1000); E=g.evaluate; await E("GO('map')"); await g.wait_for_timeout(300)
        r=await E("()=>{ const m=ABC_DEBUG.SCRIM.map; let n=0,l=0; m.cols.forEach(c=>c.forEach(x=>{ n++; l+=(x.next||[]).length; })); return [n===document.querySelectorAll('.st-seal .st-wax .ik').length,l===document.querySelectorAll('#smapLines .st-ink').length,!!document.querySelector('.st-token use'),document.querySelectorAll('.st-legend .glg').length]; }"); ok('the map: a drawn seal per stop, a road per link, the pawn, nine in the key',r==[True,True,True,9],r)
        d="[...document.querySelectorAll('#smapLines .st-ink')].map(p=>p.getAttribute('d')).join()"; a=await E(d); await E("ABC_DEBUG.render()"); await g.wait_for_timeout(200); ok('roads keep their shape when the page redraws',a==await E(d))
        r=await E("()=>{ const D=ABC_DEBUG,b=document.querySelector('.smap-node.reach'); b.click(); return new Promise(d=>setTimeout(()=>d([D.SCRIM.map.pos.c,D.SCRIM.view,D.APP.screen]),1600)); }"); ok('travelling still works',r[0]==1 or r[1]!='map' or r[2]!='scrim',r)
        g=await new(1180,1000); E=g.evaluate; await E("()=>{ GO('map'); const D=ABC_DEBUG,m=D.SCRIM.map,c=m.cols.length-1; m.pos={c:c-1,r:0}; D.render(); D.handleScrim('node:'+c+':0'); }"); r=await E("[!!document.querySelector('.qd-boss .qd-arch'),document.querySelectorAll('.qd-mv .ik').length,!!document.querySelector('[data-st=\"qd:fight\"]')]"); ok('the page before a boss',r==[True,2,True],r)
        await E("GO('event',{event:'careerfair',_eventResult:null,lf:5})"); await g.click('[data-st="qd:start"]'); await g.click('.qd-opt'); await g.wait_for_timeout(1700); r=await E("[!!document.querySelector('.qd-d20 use[href=\"#ik-d20\"]'),/^\\d+$/.test(document.querySelector('.qd-d20 span').textContent)]"); ok('the drawn die rolls and shows its number',r==[True,True],r)
        await E("GO('rest',{})"); await E("()=>{ ABC_DEBUG.SCRIM.team[0].curHp=5; ABC_DEBUG.render(); document.querySelector('[data-scrim=\"rest:heal1\"]').click(); }"); ok('Coffee Break still heals',await E("ABC_DEBUG.SCRIM.team[0].curHp===ABC_DEBUG.SCRIM.team[0].maxHp"))
        r=await E("ABC_INK.text('<a title=\"\\u2694 x > y\">\\u2694 Go</a> \\u{1f9e0}')"); ok('icons go in text, never in attributes','title="\u2694 x > y"' in r and r.count('<svg')==2,r)
        r=await E("()=>[SCRIM_KEEP(),1]".replace('SCRIM_KEEP()',"ABC_DEBUG.scrimTriviaText?!/<svg/.test(JSON.stringify(ABC_DEBUG.SCRIM.artifacts)):true")); ok('the run data holds no drawings',r[0])
        r=await E("()=>{ ABC_DEBUG.scrimSave(); return /<svg/.test(localStorage.getItem('abc_scrim_run')||''); }"); ok('nor does the save',r is False,r)
        r=await E("()=>{ ABC_DEBUG.APP.screen='menu'; ABC_DEBUG.render(); return [...document.querySelectorAll('#game .ik')].length; }"); ok('the main menu is unchanged',r==0,r)
        ok('no page errors',not sum((x.er for x in all_),[]),[x.er for x in all_]); print(f'{sum(R)}/{len(R)} passed'); await b.close()
asyncio.run(main()); sys.exit(0 if all(R) else 1)
