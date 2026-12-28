#!/usr/bin/env python3
"""Behavior tests for fix_pack_types.py, driven through the built game in Chromium.
   python3 test_pack_types.py dist/academic_battle_cards.html [folder for screenshots]"""
import asyncio,sys,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(sys.argv[1]); SH=sys.argv[2] if len(sys.argv)>2 else ''; R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS ' if c else 'FAIL ')+n+('' if c else '  -> '+str(x)[:500]))
KILL="['abcBooster','packOverlay'].forEach(i=>{const e=document.getElementById(i); e&&e.remove();})"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        async def new(save=None,vw=390,vh=844,**k):
            c=await b.new_context(viewport=dict(width=vw,height=vh),**k); g=await c.new_page(); g.er=[]; g.on('pageerror',lambda e:g.er.append(str(e)[:300])); await g.goto(URL); await g.wait_for_timeout(900)
            if save is not None: await g.evaluate("s=>localStorage.setItem('abc_meta',JSON.stringify(s))",save); await g.reload(); await g.wait_for_timeout(1300)
            await g.evaluate("()=>{ try{sessionStorage.setItem('abc_intro_seen','1')}catch(e){} const s=document.querySelector('.ti-skip'); s&&s.click(); }"); await g.wait_for_timeout(300); return g
        async def shot(g,n,full=False):
            if SH: await g.wait_for_timeout(500); await g.screenshot(path=f'{SH}/{n}.png',full_page=full)
        async def shop(g): await g.evaluate("ABC_DEBUG.scrimOpen()"); await g.click('[data-scrim="vtab:shop"]'); await g.wait_for_timeout(250)
        g=await new(dict(ip=5000,commanders=[],packs=0)); E=g.evaluate
        # ---- start state and Shop
        r=await E("()=>['modern_hamlet','sengekokujo','frankenstein_2077'].map(x=>ABC_PT.open(x))"); ok('a new save starts with all three expansions locked',r==[False]*3,r)
        await shop(g); t=await g.inner_text('.pt'); ok('the Shop has three parts',all(x in t for x in('Standard packs','Art style packs','Expansion packs')),t)
        r=await E("[...document.querySelectorAll('.pt [data-scrim^=\"buy:\"]')].map(e=>e.dataset.scrim)"); ok('one art style pack, no buying a locked expansion',r==['buy:base|bronze','buy:base|silver','buy:base|gold','buy:sty_late|sty_late'],r)
        ok('styles without card art are not listed','Midnight' not in t and 'Save Point' not in t); await shot(g,'shop',True)
        r=await E("()=>[document.documentElement.scrollWidth<=innerWidth,[...document.querySelectorAll('.pt button')].filter(e=>e.getBoundingClientRect().height<44).length,[...document.querySelectorAll('.pt img')].filter(i=>!i.naturalWidth).length]"); ok('fits a phone, tap targets 44px, every wrapper loads',r==[True,0,0],r)
        r=await E("()=>{ const M=ABC_DEBUG.META, w=M.ip; ABC_DEBUG.handleScrim('buy:modern_hamlet|modern_hamlet'); ABC_DEBUG.handleScrim('buy:modern_hamlet|gold'); return [M.ip===w,(M.editionCards||[]).length]; }"); ok('a locked expansion cannot be bought by any route',r==[True,0],r)
        await E("ABC_DEBUG.handleScrim('shopset:sherlock')"); t=await g.inner_text('.pt'); ok('a locked book shows its license','Deck License' in t and '350 IP' in t); await g.click('[data-scrim="license:sherlock"]'); r=await E("[...document.querySelectorAll('.pt [data-scrim^=\"buy:sherlock\"]')].length"); ok('after the license its three packs show',r==3,r); await E("ABC_DEBUG.handleScrim('shopset:base')")
        # ---- the gift and Late Edition
        r=await E("ABC_PT.list().map(p=>[p.t,p.s])"); ok('the welcome gift is a Late Edition pack',r==[['sty_late','sty_late']],r)
        await g.click('[data-scrim^="earned:"]'); await g.wait_for_timeout(300); r=await E("()=>[document.querySelector('#abcBooster').className,ABC_LIB.sty('late').own.length,/data:image/.test(document.querySelector('.bp-bk').style.backgroundImage),document.querySelector('.bp-bk').style.backgroundImage===`url(\"${window.CARD_BACK}\")`]"); ok('it opens in its own theme with its own card back',('bp-late' in r[0]) and r[1]==5 and r[2] and not r[3],r)
        async def openit(name=None):
            await g.locator('#abcBooster .bp-pack').last.click(force=True) if False else await E("[...document.querySelectorAll('#abcBooster .bp-pack')].find(e=>e.tagName==='BUTTON').click()")
            await g.wait_for_function("document.querySelector('#abcBooster .bp-all')&&!document.querySelector('#abcBooster .bp-all').hidden",timeout=15000); await E("document.querySelector('#abcBooster .bp-all').click()"); await g.wait_for_selector('#abcBooster .bp-done:not([hidden])'); await g.wait_for_timeout(900)
            if name: await shot(g,name)
            await E("document.querySelector('#abcBooster .bp-done').click()"); await g.wait_for_timeout(450)
        await openit('late_open'); ok('it closes cleanly',await g.locator('#abcBooster').count()==0)
        r=await E("()=>{ const M=ABC_DEBUG.META, w=M.ip; ABC_DEBUG.handleScrim('buy:sty_late|gold'); const a=[w-M.ip,ABC_LIB.sty('late').own.length]; %s; return a; }"%KILL); ok('an old style-pack link still charges one price, 100 IP',r==[100,10],r)
        # ---- Library checklist
        await E("ABC_DEBUG.handleScrim('vtab:library')"); t=await g.inner_text('.lb'); ok('the shelf shows steps on locked expansions',t.count('0 of 3 steps')==3,t[-400:]); await shot(g,'shelf',True)
        for x in('modern_hamlet','sengekokujo','frankenstein_2077'):
            await E("x=>ABC_DEBUG.handleScrim('lb:open:'+x)",x); n=await g.locator('.pt-st').count(); im=await E("()=>new Promise(r=>setTimeout(()=>r([...document.querySelectorAll('.pt-st img')].filter(i=>!i.naturalWidth).length),600))"); ok(x+': three steps with pictures',n==3 and im==0,[n,im])
        await E("ABC_DEBUG.handleScrim('lb:open:modern_hamlet')"); await shot(g,'steps',True); r=await E("()=>[document.documentElement.scrollWidth<=innerWidth,[...document.querySelectorAll('.pt-q button')].filter(e=>e.getBoundingClientRect().height<44).length]"); ok('the checklist fits a phone',r==[True,0],r)
        ok('no Shop link while it is locked',await g.locator('.lb-rt [data-scrim^="lb:shop:"]').count()==0)
        # ---- Quickplay with a chosen book, for real
        await g.click('[data-scrim="pt:play:modern_hamlet:0"]'); await g.wait_for_timeout(300); t=await g.inner_text('#game'); ok('Play Hamlet goes to the difficulty page and says the book','You play as Hamlet' in t,t[:200]); await shot(g,'difficulty')
        await E("ABC_DEBUG.noAI=true"); await g.click('[data-diff="passfail"]'); await g.wait_for_timeout(500); r=await E("[ABC_DEBUG.APP.mode,ABC_DEBUG.S.you.setKey,ABC_DEBUG.S.opp.team.filter(c=>c.fe).length]"); ok('you get Hamlet; the enemy brings two First Editions',r==['quick','hamlet',2],r)
        # answer through the real trivia panel
        ans="""(k)=>{ const D=ABC_DEBUG, S=D.S, c=Object.assign({cat:'abc'},JSON.parse(JSON.stringify(DATA.abcs[k.b][k.i])),{cid:'t'+Math.random()}); S.you.hand.push(c); S.turn='you'; S.phase='strategize'; S.you.attachesLeft=2; const a=S.you.team[S.you.activeIdx]; a.atkCharge=[]; a.blkCharge=[]; D.openTrivia(c,S.you.hand.length-1,a.uid); D.answerTrivia(k.ok?c.ans:(c.ans+1)%c.opts.length,true); }"""
        for i,o in((0,True),(1,True),(1,True),(2,False),(3,True)): await E(ans,dict(b='hamlet',i=i,ok=o))
        await E(ans,dict(b='gatsby',i=0,ok=True)); r=await E("ABC_PT.n('modern_hamlet',2)"); ok('only different, correct Hamlet questions count (3 of 6)',r==3,r)
        r=await E("()=>{ ABC_PT.end(false,false); return ABC_PT.n('modern_hamlet',0); }"); ok('a loss adds no win',r==0,r)
        async def quick(book,diff='passfail'):
            await E("([b,d])=>{ const A=ABC_DEBUG.APP; A.mode='quick'; A.drawnMode=false; A.youDeck=b; A.customDeck=null; A.oppDeck='random'; ABC_DEBUG.noAI=true; ABC_DEBUG.startBattle(); }",[book,diff])
        for i in range(3):
            await quick('hamlet'); r=await E("()=>{ ABC_PT.end(true,false); ABC_PT.end(true,false); return ABC_PT.n('modern_hamlet',0); }")
        ok('three Hamlet wins finish step 1, one per match',r==3,r)
        r=await E("()=>[ABC_DEBUG.META.editionCards,(document.getElementById('ptBan')||{}).textContent]"); ok('the step gives its card and a banner',r[0]==['mh:char:laertes'] and 'Laertes' in (r[1] or ''),r); await shot(g,'banner')
        await quick('gatsby'); r=await E("()=>{ ABC_PT.end(true,false); return [ABC_PT.n('modern_hamlet',0),ABC_PT.n('sengekokujo',0)]; }"); ok('a win with another book counts for nothing here',r==[3,0],r)
        # ---- Scrimmage bosses and Galvanic Spark, through the real engine
        await E("()=>{ ABC_DEBUG.scrimOpen(); ABC_DEBUG.scrimStartKit('drama'); }")
        for i in range(2): r=await E("()=>{ ABC_DEBUG.scrimStartBattle({type:'boss',boss:Object.keys(ABC_DEBUG.SCRIM_BOSSES)[0]}); ABC_DEBUG.APP.mode='scrim'; ABC_PT.end(true,true); return ABC_PT.n('modern_hamlet',1); }")
        ok('two bosses with the Dramatist finish step 2',r==2,r)
        await E("ABC_DEBUG.scrimStartKit('gothic')"); r=await E("""()=>{ const D=ABC_DEBUG; D.scrimStartBattle({type:'boss',boss:Object.keys(D.SCRIM_BOSSES)[0]}); D.APP.mode='scrim'; const S=D.S, a=S.you.team[S.you.activeIdx]; a.hp=0; D.checkKO(S.you,'you'); const n=ABC_PT.n('frankenstein_2077',1), up=a.hp>0; ABC_PT.end(true,true); return [n,up,ABC_PT.n('frankenstein_2077',0),ABC_PT.n('modern_hamlet',1)]; }"""); ok('Galvanic Spark counts as one brought back; the boss counts for the Novelist',r==[1,True,1,2],r)
        await quick('frankenstein'); r=await E("""()=>{ const D=ABC_DEBUG, S=D.S; for(let k=0;k<2;k++){ const g=S.you.team.find((c,i)=>i!==S.you.activeIdx&&c.hp>0); g.hp=0; S.you.grave.push(g); const card=Object.assign({cat:'bookmark',cid:'df'+k},JSON.parse(JSON.stringify(DATA.bookmarks.find(b=>b.effect==='defib')))); S.you.hand=[card].concat(DATA.abcs.frankenstein.slice(0,4).map((a,i)=>Object.assign({cat:'abc',cid:'h'+k+i},a))); S.turn='you'; S.phase='strategize'; D.playBookmark('you',0); if(S._pick||S.pick){ } } return ABC_PT.n('frankenstein_2077',1); }"""); ok('the Defibrillator counts too',r==3,r)
        for i in range(5): await E(ans,dict(b='frankenstein',i=i,ok=True))
        a=await E("ABC_PT.n('frankenstein_2077',2)"); await E(ans,dict(b='hamlet',i=9,ok=False)); c=await E("ABC_PT.n('frankenstein_2077',2)"); await E(ans,dict(b='frankenstein',i=6,ok=False)); d=await E("ABC_PT.n('frankenstein_2077',2)"); ok('streak: 5, untouched by another book, reset by a miss',[a,c,d]==[5,5,0],[a,c,d])
        for i in range(4): await E(ans,dict(b='frankenstein',i=i,ok=True))
        await quick('frankenstein')
        for i in range(4,8): await E(ans,dict(b='frankenstein',i=i,ok=True))
        r=await E("()=>[ABC_PT.open('frankenstein_2077'),ABC_PT.list().filter(p=>p.s==='frankenstein_2077').length,ABC_DEBUG.META.editionCards.filter(c=>c.startsWith('f77:')).sort()]"); ok('the streak carries over; all three steps unlock it with 3 cards and one free pack',r==[True,1,['f77:char:clerval','f77:char:creature','f77:char:elizabeth']],r)
        r=await E("()=>{ ABC_DEBUG.S.over=true; return ABC_PT.note(); }"); ok('the match-over note shows it','unlocked!' in r and 'data-scrim="earned:' in r,r[:300])
        # ---- Arena and First Editions
        await E("ABC_DEBUG.scrimOpen()"); await E("ABC_DEBUG.handleScrim('lb:open:sengekokujo')"); await g.click('[data-scrim="pt:play:sengekokujo:0"]'); await g.wait_for_timeout(300); r=await E("()=>[ABC_DEBUG.APP.screen,PRECONS.find(p=>p.id===ABC_DEBUG.APP.arena.a).d,ABC_DEBUG.APP.arena.a!==ABC_DEBUG.APP.arena.b,ABC_DEBUG.APP.arena.ctrlA,ABC_DEBUG.APP.arena.ctrlB]"); ok('the Arena opens with the Macbeth deck on your side',r==['arena','macbeth',True,'human','ai'],r)
        await E("document.querySelector('[data-do=\"arena-start\"],[data-do^=\"arena-play\"],[data-do^=\"arena-go\"]').click()"); await g.wait_for_timeout(400)
        r=await E("""()=>{ const D=ABC_DEBUG,S=D.S, o=[S.arena,S.you.setKey], ev=(id)=>{ const A=DATA.acts.find(a=>a.id===id), base=DATA.characters.macbeth.find(c=>c.id===A.base[1]), c=D.makeChar(base,1); c.act=2; S.you.team.push(c); S.you.hand.unshift({cat:'act',actId:id,name:A.name,act:A.act,cid:'z'+Math.random()}); ABC_PT.evolve('you',0,c); return ABC_PT.n('sengekokujo',1); }; o.push(ev('macbeth_thane_of_cawdor'),ev('macbeth_tyrant_of_dunsinane'),ev('macbeth_tyrant_of_dunsinane'),ev('macduff_agent_of_justice')); ABC_PT.end(true,false); o.push(ABC_PT.n('sengekokujo',0)); return o; }"""); ok('Act III counts 2 different characters, not Act II or a repeat; the Arena win counts',r==[True,'macbeth',0,1,1,2,1],r)
        await quick('macbeth'); r=await E("""()=>{ const D=ABC_DEBUG,S=D.S,O=S.opp, o=[]; const f=O.team.filter(c=>c.fe), n=O.team.find(c=>!c.fe); O.activeIdx=O.team.indexOf(n); n.hp=0; D.checkKO(O,'opp'); o.push(ABC_PT.n('sengekokujo',2)); f.forEach(c=>{ S.over=false; O.activeIdx=O.team.indexOf(c); c.hp=0; D.checkKO(O,'opp'); }); o.push(ABC_PT.n('sengekokujo',2)); return o; }"""); ok('only enemy First Editions count',r==[0,2],r)
        # ---- unlock, reload, open the free pack in each theme
        await E("()=>{ ABC_DEBUG.APP.mode='scrim'; ABC_PT.set('sengekokujo',0,2); ABC_PT.set('sengekokujo',2,5); ABC_PT.set('modern_hamlet',2,20); }"); await g.reload(); await g.wait_for_timeout(1500)
        r=await E("()=>['modern_hamlet','sengekokujo','frankenstein_2077'].map(x=>[ABC_PT.open(x),ABC_PT.list().filter(p=>p.s===x).length])"); ok('everything survives a reload',r==[[True,1]]*3,r)
        await E("()=>{const s=document.querySelector('.ti-skip'); s&&s.click()}"); await shop(g); await shot(g,'shop_unlocked',True)
        for x,cls in(('modern_hamlet','bp-elsinore'),('frankenstein_2077','bp-neon'),('sengekokujo','bp-senge')):
            n=await E("ABC_DEBUG.META.editionCards.length"); ip=await E("ABC_DEBUG.META.ip"); await g.click(f'[data-pt="{x}"] [data-scrim^="earned:"]'); await g.wait_for_timeout(350); c=await E("document.querySelector('#abcBooster').className"); await shot(g,'open_'+x); await openit('cards_'+x); r=await E("[ABC_DEBUG.META.editionCards.length,ABC_DEBUG.META.ip]"); ok(x+': free pack, own theme, 5 new cards, no IP',cls in c and r==[n+5,ip],[c,n,r])
        r=await E("[...document.querySelectorAll('.pt [data-scrim^=\"buy:\"]')].map(e=>e.dataset.scrim).slice(4)"); ok('unlocked expansions sell one pack each',r==['buy:modern_hamlet|modern_hamlet','buy:sengekokujo|sengekokujo','buy:frankenstein_2077|frankenstein_2077'],r)
        r=await E("()=>{ const M=ABC_DEBUG.META, o={}; M.ip=99999; ['modern_hamlet','sengekokujo','frankenstein_2077','sty_late'].forEach(x=>{ let n=0,w=M.ip; while(ABC_LIB.progress(x).got<ABC_LIB.progress(x).total&&n<60){ M.packs=1; ABC_LIB.open(x,x); %s; n++; } o[x]=[ABC_LIB.progress(x).got,ABC_LIB.progress(x).total,n,w-M.ip]; }); return o; }"%KILL); ok('every set can be finished, no duplicates, 100 IP a pack',all(v[0]==v[1] and v[3]==v[2]*100 and v[2]<=v[1]/5+1 for v in r.values()),r); print('   packs to finish:',{k:v[2] for k,v in r.items()})
        r=await E("()=>{ const M=ABC_DEBUG.META, w=M.ip; ABC_LIB.open('sengekokujo','sengekokujo'); return M.ip===w; }"); ok('a finished set takes no IP',r)
        # ---- earned packs
        g3=await new(dict(ip=0,commanders=[])); r=await g3.evaluate("()=>{ ABC_DEBUG.APP.shopSet='modern_hamlet'; const a=ABC_PT.epSet().id; ABC_DEBUG.APP.shopSet='sty_late'; return [a,ABC_PT.epSet().id]; }"); ok('earned Bronze, Silver and Gold open from standard sets',r==['base','base'],r)
        g4=await new(dict(ip=0,commanders=[],lib=dict(gift=1),earned=dict(packs=[dict(id=1,t='bronze',w='First win with Hamlet'),dict(id=2,t='gold',w='7-day streak')],decks=[],bosses=[],n=2))); await shop(g4)
        for n in(5,6):
            await g4.click('[data-scrim^="earned:"]'); await g4.wait_for_timeout(300); r=await g4.evaluate("()=>[document.querySelector('#abcBooster').className,document.querySelectorAll('.bp-card').length,ABC_DEBUG.META.ip]"); ok('an earned '+('Bronze' if n==5 else 'Gold')+' pack still opens as before',('bp-fx' not in r[0]) and r[1]==n and r[2]==0,r); await g4.evaluate("()=>{ %s }"%KILL); await shop(g4)
        ok('no errors from earned packs',not g4.er,g4.er)
        # ---- old saves, transcripts
        g2=await new(dict(ip=10,commanders=[],editionCards=['mh:char:hamlet'],lib=dict(gift=1,sty=dict(late=dict(own=['romeo'],off=[],claim=[]))),earned=dict(packs=[dict(id=1,t='silver',w='x',s='sty_late'),dict(id=2,t='gold',w='y')],decks=[],bosses=[],n=2)))
        r=await g2.evaluate("()=>[['modern_hamlet','sengekokujo','frankenstein_2077'].map(x=>ABC_PT.open(x)),ABC_PT.list().map(p=>p.t),ABC_LIB.sty('late').own]"); ok('an old save keeps its open expansion, its packs and its art',r==[[True,False,False],['sty_late','gold'],['romeo']],r)
        code=await E("ABC_LIB.encode()"); r=await g3.evaluate("c=>{ const d=ABC_LIB.decode(c); ABC_LIB.restore(d.snap); return ['modern_hamlet','sengekokujo','frankenstein_2077'].map(x=>ABC_PT.open(x)); }",code); ok('a Transcript Code carries the unlocks',r==[True]*3,r)
        ga=await new(dict(ip=0,commanders=[])); await ga.evaluate("()=>{ ABC_DEBUG.APP.mode='scrim'; ABC_PT.set('modern_hamlet',0,3); }"); await ga.reload(); await ga.wait_for_timeout(1300); r=await ga.evaluate("[ABC_PT.open('modern_hamlet'),ABC_PT.n('modern_hamlet',0),ABC_DEBUG.META.editionCards.length]"); ok('a step card alone does not open the expansion after a reload',r==[False,3,1],r)
        # ---- casual play, simulations, reduced motion, the run guard
        r=await ga.evaluate("()=>{ const D=ABC_DEBUG,A=D.APP; A.mode='custom'; A.youDeck='macbeth'; A.customDeck=null; D.noAI=true; D.startBattle(); ABC_PT.ko('opp',{fe:true,uid:1}); ABC_PT.end(true,false); return [ABC_PT.n('sengekokujo',2),ABC_PT.n('sengekokujo',0)]; }"); ok('Custom Play counts for nothing',r==[0,0],r)
        await ga.evaluate("()=>{ ABC_DEBUG.scrimOpen(); ABC_DEBUG.handleScrim('lb:open:frankenstein_2077'); }"); await ga.click('[data-scrim="pt:play:frankenstein_2077:0"]'); await ga.wait_for_timeout(300); r=await ga.evaluate("()=>[(document.querySelector('.kit-card.pt-hot')||{dataset:{}}).dataset.scrim,ABC_DEBUG.SCRIM.active]"); ok('Go to Scrimmage opens the kits with the right one marked, and starts nothing',r[0]=='kit:gothic' and not r[1],r); await shot(ga,'kits')
        await ga.click('[data-scrim="kit:gothic"]'); await ga.evaluate("()=>{ ABC_DEBUG.scrimSave(); ABC_DEBUG.scrimOpen(); ABC_DEBUG.handleScrim('lb:open:frankenstein_2077'); }"); await ga.click('[data-scrim="pt:play:frankenstein_2077:0"]'); r=await ga.evaluate("()=>[ABC_DEBUG.SCRIM.view,document.querySelectorAll('[data-scrim=\"resume\"]').length,(document.getElementById('toast')||{}).textContent]"); ok('a run in progress is never overwritten',r[0]=='shop' and r[1]>=1 and 'in progress' in r[2],r)
        gr=await new(dict(ip=500,commanders=[],editionCards=['mac2:char:ross']),reduced_motion='reduce'); await shop(gr); await gr.click('[data-scrim="buy:sengekokujo|sengekokujo"]'); await gr.wait_for_timeout(300); await gr.evaluate("[...document.querySelectorAll('#abcBooster .bp-pack')].find(e=>e.tagName==='BUTTON').click()"); await gr.wait_for_timeout(500); r=await gr.evaluate("()=>[document.querySelector('.bp-all').hidden,document.querySelectorAll('.pf-l').length]"); ok('reduced motion goes straight to the cards',r==[False,0],r)
        for z,vw in((await new(dict(ip=500,commanders=[]),1280,800),1280),(await new(dict(ip=500,commanders=[]),844,390),844)):
            await shop(z); r=await z.evaluate("document.documentElement.scrollWidth<=innerWidth"); ok(f'the Shop fits {vw} wide',r); await shot(z,f'shop_{vw}'); await z.evaluate("ABC_DEBUG.handleScrim('lb:open:sengekokujo')"); await shot(z,f'steps_{vw}'); ok('no errors at '+str(vw),not z.er,z.er)
        ok('no page errors',not(g.er+g2.er+g3.er+ga.er+gr.er),g.er+g2.er+g3.er+ga.er+gr.er)
        print(f'{sum(R)}/{len(R)} passed'); await b.close()
asyncio.run(main()); sys.exit(0 if all(R) else 1)
