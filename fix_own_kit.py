#!/usr/bin/env python3
"""fix_own_kit.py -- Lit Scrim: write your own kit.

Run from the repo root:   python3 fix_own_kit.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak file this writes.
Needs:                    fix_ink_tome.py first (frames and icons).

WHAT IT DOES
  * A seventh starter kit the player builds: 2 characters, 8 attack and 8 block questions, 5 Bookmarks, 1 opening gift and a name.
  * The shelf starts with the 12 characters of the ready-made kits. Each battle won in Lit Scrim, with any kit, adds one of the
    characters just beaten for good, and opens that book's questions.
  * Limits on every run: the pair may total 230 HP, and each eight questions 20 power. No signature power.
  * The shelf and the kit are saved, and are added to the end of Transcript Codes. Older codes still work.

TO CHANGE THE LIMITS
  OK_HP and OK_PW, at the top of the JS block.
"""
import os, sys, re, shutil, datetime
JS=r'''/* fix_own_kit */ /* ---- Lit Scrim: write your own kit ----
   A seventh starter kit that the player builds: two characters, eight attack and eight block questions, five Bookmarks and one opening gift.
   The first shelf is the twelve characters of the ready-made kits. Every battle won in Lit Scrim, with any kit, adds one of the characters
   just beaten to the shelf for good (META.shelf), and that book's questions with them. Limits hold on every run, so a longer shelf is more
   choice and not more strength: OK_HP for the pair, OK_PW for each eight questions. No signature power, no Act cards, no First Editions.
   Saved as META.ownKit; both fields travel in Transcript Codes. */
const OK_HP=230, OK_PW=20;
const OK_GIFTS={ hp:['heart','+15 Max HP','Your two starters begin tougher.'], redpen:['redpen','Red Pen','Your attacks deal +10% damage.'], legalpad:['pad','Legal Pad','+1 card in your opening hand each battle.'], tenuretrack:['up','Tenure Track','+2 Late Fees after every battle.'], journal:['journal','Sabbatical Journal','Your team heals 5 HP after every node.'] };
const OKU={ tab:'c', type:'ATTACK', book:null };
const okDef=function(r){ const a=String(r).split(':'); return (DATA.characters[a[0]]||[]).find(function(c){ return c.id===a[1]&&!c.act; }); }, okBook=function(r){ return String(r).split(':')[0]; };
function okFirst(){ const o=[]; Object.keys(SCRIM_KITS).forEach(function(k){ SCRIM_KITS[k].chars.forEach(function(id){ o.push(SCRIM_KITS[k].deck+':'+id); }); }); return o; }
function okShelf(){ const f=okFirst(); return f.concat((Array.isArray(META.shelf)?META.shelf:[]).filter(function(r,i,a){ return okDef(r)&&f.indexOf(r)<0&&a.indexOf(r)===i; })); }
function okTotal(){ return Object.keys(DATA.characters).reduce(function(n,k){ return n+DATA.characters[k].filter(function(c){ return !c.act; }).length; },0); }
function okBms(){ return DATA.bookmarks.map(function(b,i){ return i; }).filter(function(i){ return DATA.bookmarks[i].pool!==false&&bmOwned(i)>0; }); }
const okQ=function(r){ const a=String(r).split(':'); return (DATA.abcs[a[0]]||[])[+a[1]]; }, okPw=function(L){ return L.reduce(function(n,r){ const q=okQ(r); return n+(q&&q.power||1); },0); }, okHp=function(K){ return K.ch.reduce(function(n,r){ return n+okDef(r).hp; },0); };
/* the saved kit, with anything that is no longer allowed taken out */
function okKit(){ const K=META.ownKit=(META.ownKit&&typeof META.ownKit==='object')?META.ownKit:{}, S0=okShelf(), B=okBms(), uniq=function(r,i,a){ return a.indexOf(r)===i; }, arr=function(x){ return Array.isArray(x)?x:[]; };
  K.name=String(K.name==null?'My Own Kit':K.name).replace(/[<>&"]/g,'').slice(0,24); K.ch=arr(K.ch).filter(function(r){ return S0.indexOf(r)>=0; }).filter(uniq).slice(0,2); while(K.ch.length&&okHp(K)>OK_HP) K.ch.pop();
  K.bm=arr(K.bm).filter(function(i){ return B.indexOf(i)>=0; }).filter(uniq).slice(0,5); if(!Object.prototype.hasOwnProperty.call(OK_GIFTS,K.gift)) K.gift=null;
  const books=okBooks(); ['a','b'].forEach(function(t){ const ty=t==='a'?'ATTACK':'BLOCK'; K[t]=arr(K[t]).filter(function(r){ const q=okQ(r); return q&&q.type===ty&&books.indexOf(okBook(r))>=0; }).filter(uniq).slice(0,8); while(okPw(K[t])>OK_PW) K[t].pop(); });
  if(!K.hand) okFill(K); return K; }
function okBooks(){ const o=[]; okShelf().forEach(function(r){ const b=okBook(r); if(o.indexOf(b)<0) o.push(b); }); return o; }
/* eight and eight from the two characters' books, in the order the ready-made kits use */
function okFill(K){ K.a=[]; K.b=[]; const bk=K.ch.map(okBook).filter(function(b,i,a){ return a.indexOf(b)===i; }); if(K.ch.length<2) return;
  [['a','ATTACK'],['b','BLOCK']].forEach(function(t){ const L=bk.map(function(d){ return DATA.abcs[d].map(function(q,i){ return [d+':'+i,q]; }).filter(function(x){ return x[1].type===t[1]; }); }); let n=0, sum=0, guard=0;
    while(K[t[0]].length<8&&guard++<400&&L.some(function(l){ return l.length; })){ const l=L[n++%L.length]; if(!l.length) continue; const left=7-K[t[0]].length, i=l.findIndex(function(x){ return sum+(x[1].power||1)+left<=OK_PW; }); if(i<0){ l.length=0; continue; } const x=l.splice(i,1)[0]; K[t[0]].push(x[0]); sum+=x[1].power||1; } }); }
function okNeed(K){ return K.ch.length<2?['c','Choose '+(K.ch.length?'one more character':'two characters')]:K.a.length<8||K.b.length<8?['q','Choose your questions']:K.bm.length<5?['b','Choose '+(K.bm.length?(5-K.bm.length)+' more':'five')+' Bookmark'+(K.bm.length===4?'':'s')]:!K.gift?['g','Choose a gift']:null; }
const okImg=function(d,cls){ return d.img?'<img class="'+(cls||'')+'" alt="" src="'+d.img+'" style="object-position:'+(d.imgpos||'50% 18%')+'">':'<span class="'+(cls||'')+' ok-mono" style="background:'+(d.accent||'#5a4636')+'">'+initials(d.name)+'</span>'; };
/* hidden from the list of ready-made kits, but there for everything that looks up the kit of a run. The kits are declared further down this file, so this waits for the page. */
let okReady=false;
function okInit(){ if(okReady) return; try{ Object.defineProperty(SCRIM_KITS,'own',{ enumerable:false, value:{ ic:'\u270f', blurb:'Written by you.', get name(){ return okKit().name||'My Own Kit'; }, get deck(){ const c=okKit().ch[0]; return c?okBook(c):'hamlet'; }, get chars(){ return okKit().ch.map(function(r){ return r.split(':')[1]; }); } } });
  ['shelf','ownKit'].forEach(function(k){ if(TRANSCRIPT_V2_ORDER.indexOf(k)<0) TRANSCRIPT_V2_ORDER.push(k); if(TRANSCRIPT_FIELDS.indexOf(k)<0) TRANSCRIPT_FIELDS.push(k); }); okReady=true; }catch(e){} }

function okCard(){ const K=okKit(), need=okNeed(K), n=okShelf().length, D=K.ch.map(okDef);
  return '<section class="ok-card" id="okCard"><div class="kit-ic">'+inkIcon('pencil')+'</div><div class="ok-cx"><div class="kit-nm">'+(need?'Write your own kit':K.name||'My Own Kit')+'</div>'
    +(need?'<div class="kit-bl">Choose two characters, sixteen questions, five Bookmarks and an opening gift. Every battle you win in Lit Scrim adds a character to choose from.</div>':'<div class="kit-ch">Starters: '+D.map(function(d){ return d.name; }).join(' \u00b7 ')+'</div><div class="kit-kick">Start: '+OK_GIFTS[K.gift][1]+'</div>')
    +'<div class="ok-shelfn">On your shelf: '+n+' of '+okTotal()+' characters</div></div>'+(need?'':'<div class="ok-pair">'+D.map(function(d){ return okImg(d); }).join('')+'</div>')
    +'<div class="ok-acts">'+(need?'':'<button type="button" class="ok-go" data-scrim="kit:own">Begin</button>')+'<button type="button" class="'+(need?'ok-go':'ok-sm')+'" data-scrim="own:open">'+(need?(K.ch.length?'Keep writing':'Start writing'):'Edit')+'</button></div></section>'; }
function okPeople(K){ const hp=okHp(K), first=okFirst();
  return '<p>Choose two. Together they may have up to '+OK_HP+' HP, about the same as the strongest ready-made kit.</p><div class="ok-grid">'+okShelf().map(function(r){ const d=okDef(r), on=K.ch.indexOf(r)>=0, big=!on&&hp+d.hp>OK_HP, no=!on&&(K.ch.length>=2||big);
    return '<button type="button" class="ok-c'+(on?' on':'')+'" data-scrim="own:c:'+r+'" aria-pressed="'+on+'"'+(no?' disabled':'')+'>'+'<span class="ok-im">'+okImg(d)+(on?'<em class="ok-tk">chosen</em>':K.ch.length<2&&big?'<em class="ok-tk dim">too much HP</em>':first.indexOf(r)<0?'<em class="ok-tk new">earned</em>':'')+'</span><span><b>'+d.name+'</b><i>'+setName(okBook(r))+'</i><i>'+d.hp+' HP \u00b7 '+(d.archetype||'')+'</i><span class="ok-mv"><em>'+(d.atk.label||'')+'</em> '+d.atk.n+'</span><span class="ok-mv b"><em>'+(d.blk.label||'')+'</em> '+d.blk.n+'</span></span></button>'; }).join('')+'</div>'; }
function okQuestions(K){ if(K.ch.length<2) return '<p>Choose your two characters first. Their books fill this page for you.</p>'; const B=okBooks(), t=OKU.type==='ATTACK'?'a':'b', sel=K[t], pw=okPw(sel); if(B.indexOf(OKU.book)<0) OKU.book=okBook(K.ch[0]);
  const tb=function(ty,k,l){ return '<button type="button" class="ok-chip'+(OKU.type===ty?' on':'')+'" data-scrim="own:ty:'+ty+'" aria-pressed="'+(OKU.type===ty)+'">'+l+' '+K[k].length+'/8</button>'; };
  return '<p>Filled for you from your characters\u2019 books. To swap one, tap it to take it out, then tap another. Each eight may add up to '+OK_PW+' power.</p><div class="ok-row">'+tb('ATTACK','a','Attack')+tb('BLOCK','b','Block')+'<button type="button" class="ok-chip" data-scrim="own:fill">Fill for me</button><span class="ok-pw">Power '+pw+' of '+OK_PW+'</span></div><div class="ok-row">'+B.map(function(b){ return '<button type="button" class="ok-chip'+(b===OKU.book?' on':'')+'" data-scrim="own:bk:'+b+'" aria-pressed="'+(b===OKU.book)+'">'+setName(b)+'</button>'; }).join('')+'</div>'
    +DATA.abcs[OKU.book].map(function(q,i){ if(q.type!==OKU.type) return ''; const r=OKU.book+':'+i, on=sel.indexOf(r)>=0, no=!on&&(sel.length>=8||pw+(q.power||1)>OK_PW); return '<button type="button" class="ok-q'+(on?' on':'')+'" data-scrim="own:q:'+r+'" aria-pressed="'+on+'"'+(no?' disabled':'')+'>'+inkIcon(t==='a'?'scrim':'shield')+'<span>'+scrimTriviaText(q.q)+'</span><small>power '+(q.power||1)+'</small></button>'; }).join(''); }
function okMarks(K){ return '<p>Five different Bookmarks, one copy of each. Bookmarks you find in packs appear here too.</p>'+okBms().map(function(i){ const b=DATA.bookmarks[i], on=K.bm.indexOf(i)>=0; return '<button type="button" class="ok-q'+(on?' on':'')+'" data-scrim="own:b:'+i+'" aria-pressed="'+on+'"'+(!on&&K.bm.length>=5?' disabled':'')+'><span><b>'+b.name+'</b><br><i>'+(b.text||'')+'</i></span></button>'; }).join(''); }
function okGiftPage(K){ return '<p>One opening gift. Ready-made kits also have a signature power; yours trades that for free choice.</p>'+Object.keys(OK_GIFTS).map(function(k){ const g=OK_GIFTS[k], on=K.gift===k; return '<button type="button" class="ok-q'+(on?' on':'')+'" data-scrim="own:g:'+k+'" aria-pressed="'+on+'">'+inkIcon(g[0])+'<span><b>'+g[1]+'</b><br><i>'+g[2]+'</i></span></button>'; }).join(''); }
function okScreen(){ const K=okKit(), need=okNeed(K), hp=okHp(K), D=K.ch.map(okDef), T=[['c','Characters',K.ch.length+'/2'],['q','Questions',(K.a.length+K.b.length)+'/16'],['b','Bookmarks',K.bm.length+'/5'],['g','Gift',(K.gift?1:0)+'/1']];
  return '<div class="scrim-wrap scrim-ink"><div class="scrim-panel wide ok-pg"><button class="toolbtn scrim-back" data-scrim="own:back">\u2039 Kits</button><div class="scrim-title sm">Write your own kit</div>'
    +'<label class="ok-name"><span>Name</span><input id="okName" maxlength="24" autocomplete="off" spellcheck="false" value="'+K.name+'" aria-label="Kit name"></label>'
    +'<div class="ok-tabs">'+T.map(function(t){ return '<button type="button" class="'+(OKU.tab===t[0]?'on':'')+'" data-scrim="own:tab:'+t[0]+'" aria-pressed="'+(OKU.tab===t[0])+'">'+t[1]+' <small>'+t[2]+'</small></button>'; }).join('')+'<button type="button" class="ok-rnd" data-scrim="own:rnd">Surprise me</button></div>'
    +'<div class="ok-box">'+({ c:okPeople, q:okQuestions, b:okMarks, g:okGiftPage }[OKU.tab])(K)+'</div>'
    +'<div class="ok-bar">'+[0,1].map(function(i){ return D[i]?'<div class="ok-slot f">'+okImg(D[i])+'</div>':'<div class="ok-slot">'+(i+1)+'</div>'; }).join('')+'<div class="ok-sum" aria-live="polite">'+hp+' of '+OK_HP+' HP<div class="ok-hp"><i style="width:'+Math.min(100,hp/OK_HP*100)+'%"></i></div><span>'+(need?need[1]:'Ready. Your kit is saved.')+'</span></div><button type="button" class="ok-go" data-scrim="'+(need?'own:next':'kit:own')+'">'+(need?'Next':'Begin run')+'</button></div></div></div>'; }
function okDo(cmd){ const a=cmd.split(':'), op=a[1], K=okKit(), tog=function(L,v,m){ const i=L.indexOf(v); if(i>=0) L.splice(i,1); else if(L.length<m) L.push(v); }; let keep=true;
  if(op==='open'){ OKU.tab=(okNeed(K)||['c'])[0]; SCRIM.view='ownkit'; render(); window.scrollTo(0,0); metaSave(); return; }
  else if(op==='back'){ SCRIM.view='kit'; metaSave(); render(); const e=document.getElementById('okCard'); if(e) e.scrollIntoView({ block:'center' }); return; }
  else if(op==='tab'){ OKU.tab=a[2]; keep=false; }
  else if(op==='next'){ OKU.tab=(okNeed(K)||['c'])[0]; keep=false; }
  else if(op==='c'){ const r=a[2]+':'+a[3], on=K.ch.indexOf(r)>=0; if(okShelf().indexOf(r)<0||(!on&&(K.ch.length>=2||okHp(K)+okDef(r).hp>OK_HP))) return; tog(K.ch,r,2); K.hand=0; OKU.book=null; okFill(K); }
  else if(op==='ty') OKU.type=a[2]==='BLOCK'?'BLOCK':'ATTACK'; else if(op==='bk') OKU.book=a[2]; else if(op==='fill'){ K.hand=0; okFill(K); }
  else if(op==='q'){ const r=a[2]+':'+a[3], q=okQ(r), L=q&&K[q.type==='ATTACK'?'a':'b']; if(!L||(L.indexOf(r)<0&&okPw(L)+(q.power||1)>OK_PW)) return; tog(L,r,8); K.hand=1; }
  else if(op==='b') tog(K.bm,+a[2],5); else if(op==='g') K.gift=K.gift===a[2]?null:a[2];
  else if(op==='rnd'){ const P=okShelf(); let n=0; do{ K.ch=shuffle(P.slice()).slice(0,2); }while(okHp(K)>OK_HP&&n++<200); K.bm=shuffle(okBms()).slice(0,5); K.gift=Object.keys(OK_GIFTS)[rnd(5)]; K.hand=0; OKU.book=null; okFill(K); }
  okRender(keep); metaSave(); }
/* repaint without losing the reader's place */
function okRender(keep){ const y=window.scrollY, h=document.getElementById('game'); if(keep&&h) h.style.minHeight=h.offsetHeight+'px'; render(); if(keep){ window.scrollTo(0,y); if(h) h.style.minHeight=''; } else { const p=document.querySelector('.ok-tabs'); if(p&&y>200) p.scrollIntoView({ block:'start' }); else window.scrollTo(0,0); } }
function okStart(base,args){ const K=okKit(); if(okNeed(K)){ okDo('own:open'); toast(okNeed(okKit())[1]+' first.'); return; }
  const refs=K.ch.slice(), dk=okBook(refs[0]), out=base.apply(null,args); if(SCRIM.kit!=='own') return out;
  SCRIM.team.forEach(function(rec,i){ const old=(DATA.characters[dk]||[]).find(function(c){ return c.id===rec.id; }), plus=(rec.maxHp||0)-(old?old.hp:80), d=okDef(refs[i]); rec.deck=okBook(refs[i]); rec.id=d.id; rec.fe=false; rec.maxHp=d.hp+plus+(K.gift==='hp'?15:0); rec.curHp=rec.maxHp; });
  const ref=function(r){ const a=r.split(':'); return { d:a[0], i:+a[1] }; }; SCRIM.deck={ ab:K.a.concat(K.b).map(ref), bm:K.bm.slice(), cr:[] };
  if(K.gift!=='hp'){ let id=K.gift; if(SCRIM.artifacts.indexOf(id)>=0){ const p=scrimArtPool(['common']); id=p.length?p[rnd(p.length)]:null; } if(id){ SCRIM.artifacts.push(id); scrimArtOnGain(id); } }
  render(); scrimSave(); return out; }
/* a battle won: one of the characters just beaten comes home. Once per battle, however often the result is repainted. */
function okEarn(){ if(!S||!S.scrim||S.opp.team.some(function(c){ return c.hp>0; })) return ''; if(S._okGot===undefined){ S._okGot=null; const have=okShelf(), b=S.opp.setKey, L=S.opp.team.filter(function(c){ return !c.fe&&!c._boss&&okDef(b+':'+c.id)&&have.indexOf(b+':'+c.id)<0; });
    if(L.length){ S._okGot=b+':'+L[rnd(L.length)].id; META.shelf=(Array.isArray(META.shelf)?META.shelf:[]).concat(S._okGot); metaSave(); } }
  const d=S._okGot&&okDef(S._okGot); return d?'<div class="ok-won">'+okImg(d)+'<div><b>New on your shelf: '+d.name+'</b><span>Ready for your own kit. '+okShelf().length+' of '+okTotal()+' characters.</span></div></div>':''; }
{ const start=scrimStartKit, kits=scrimKitScreen, page=scrimScreen, cmd=handleScrim, over=scrimOverModal, you=scrimYouPlayer, load=metaLoad;
  metaLoad=function(){ okInit(); return load.apply(this,arguments); }; if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',okInit); else setTimeout(okInit,0);
  scrimStartKit=function(k){ return k==='own'?okStart(start,arguments):start.apply(this,arguments); };
  scrimKitScreen=function(){ const h=kits.apply(this,arguments); try{ const g='<div class="kit-grid">'; if(!okNeed(okKit())) return h.replace(g,okCard()+g);   /* a finished kit waits above the ready-made ones */ const i=h.lastIndexOf('</div>',h.lastIndexOf('</div>')-1); return h.slice(0,i)+okCard()+h.slice(i); }catch(e){ return h; } };
  scrimScreen=function(){ if(SCRIM.view==='ownkit') return okScreen(); return page.apply(this,arguments); };
  handleScrim=function(c){ if(String(c).indexOf('own:')===0) return okDo(String(c)); return cmd.apply(this,arguments); };
  scrimOverModal=function(){ const h=over.apply(this,arguments); try{ return h.replace('<div class="set-actions">',okEarn()+'<div class="set-actions">'); }catch(e){ return h; } };
  scrimYouPlayer=function(){ const p=you.apply(this,arguments); if(p.setKey==='own') p.setKey=SCRIM_KITS.own.deck; return p; };
  document.addEventListener('input',function(e){ if(e.target&&e.target.id==='okName'){ const K=okKit(); K.name=e.target.value.replace(/[<>&"]/g,''); metaSave(); } }); }
if(typeof window!=='undefined') window.ABC_OWN={ kit:okKit, shelf:okShelf, need:function(){ return okNeed(okKit()); }, HP:OK_HP, PW:OK_PW, power:okPw, earn:okEarn };'''
CSS=r'''/* fix_own_kit */
.ok-card,.ok-pg{--fell:'IM Fell English',Georgia,serif}.ok-card *,.ok-pg *{box-sizing:border-box}
.ok-card{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin-top:16px;border:11px solid transparent;border-image:var(--ik-cardon) 24 fill/15px stretch;padding:6px 8px;position:relative;z-index:2}.ok-cx{flex:1 1 220px;min-width:0}body[data-screen="scrim"] .ok-card .kit-ic{flex:none;margin:0}.ok-card .kit-ic .ik{width:34px;height:34px;margin:0}
body[data-screen="scrim"] .ok-card :is(.kit-bl,.kit-ch,.kit-kick),.ok-shelfn{font:400 16.5px/1.3 var(--fell);color:#5c4526;letter-spacing:0}.ok-shelfn{font-style:italic;color:#1f5a5a}.ok-pair{display:flex;gap:8px}.ok-pair :is(img,.ok-mono){width:62px;height:76px}
:is(.ok-pair,.ok-slot,.ok-c,.ok-won) :is(img,.ok-mono){object-fit:cover;border:2.5px solid #1d130c;border-radius:4px 8px 5px 9px/9px 5px 8px 4px;display:block}.ok-mono{display:grid!important;place-items:center;color:#fff;font:400 24px/1 'IM Fell English',Georgia,serif}
.ok-acts{display:flex;gap:4px;align-items:center}.ok-card button,.ok-pg button:not(.scrim-back){font-family:var(--fell);cursor:pointer;background:none;letter-spacing:0;touch-action:manipulation}.ok-card button:focus-visible,.ok-pg :is(button,input):focus-visible{outline:3px solid #b8892c;outline-offset:-1px}
.ok-go{border:12px solid transparent;border-image:var(--ik-btn) 22 fill/15px stretch;min-height:56px;padding:0 12px;font-size:21px;line-height:1.05;color:#fbeecb}.ok-sm{border:10px solid transparent;border-image:var(--ik-card) 24 fill/13px stretch;min-height:48px;padding:0 8px;font-size:18px;color:#2b1d12}
/* the page */
body[data-screen="scrim"] .ok-pg{width:min(940px,calc(100vw - 24px));max-width:100%;font:400 18px/1.35 var(--fell);color:#2b1d12;padding-bottom:0!important;text-align:left}.ok-pg>*{position:relative;z-index:2}.ok-name{display:flex;gap:10px;align-items:baseline;max-width:420px;margin:0 auto 12px}.ok-name span{font-style:italic;color:#5c4526}.ok-name input{flex:1;min-width:0;min-height:46px;border:0;border-radius:0;background:var(--ik-line) center bottom/300px 6px repeat-x;font:400 25px/1.2 var(--fell);color:#2b1d12;padding:4px 4px 8px}
.ok-tabs{display:flex;flex-wrap:wrap;scroll-margin-top:8px}.ok-tabs button{border:8px solid transparent;border-image:var(--ik-tabr) 18 fill/11px stretch;min-height:46px;padding:0 7px;font-size:19px;color:#fbeecb}.ok-tabs button.on{border-image:var(--ik-tabg) 18 fill/11px stretch;color:#241608}.ok-tabs .ok-rnd{border-image:var(--ik-tag) 15 fill/10px stretch;color:#2b1d12}.ok-tabs small{font-size:15px}
.ok-box{border:12px solid transparent;border-image:var(--ik-card) 24 fill/15px stretch;padding:4px 4px 8px;margin-top:-4px}.ok-box>p{margin:4px 4px 10px;font:italic 400 17.5px/1.35 var(--fell);color:#5c4526}
.ok-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(258px,1fr));gap:0 4px}.ok-c{position:relative;width:100%;display:grid;grid-template-columns:74px minmax(0,1fr);gap:10px;align-items:start;text-align:left;border:11px solid transparent;border-image:var(--ik-card) 24 fill/14px stretch;padding:2px 0 4px;color:#2b1d12}.ok-c.on{border-image-source:var(--ik-cardon)}.ok-c[disabled]{opacity:.55;cursor:not-allowed}
.ok-c :is(img,.ok-mono){width:74px;height:90px}.ok-c b{display:block;font-weight:400;font-size:21px;line-height:1.08}.ok-c i{display:block;font-size:16px;line-height:1.2;color:#5c4526}.ok-mv{display:block;font-size:16px;line-height:1.25}.ok-mv em{font-style:normal;color:#8e2a1c}.ok-mv.b em{color:#1f6a6a}.ok-im{position:relative;display:block}.ok-tk{position:absolute;left:0;right:0;bottom:0;padding:2px 0 3px;text-align:center;font-size:15px;line-height:1;font-style:italic;color:#fbeecb;background:#8e2a1c;border:2.5px solid #1d130c;border-radius:0 0 5px 9px/0 0 8px 4px}.ok-tk.new{background:#1f6a6a}.ok-tk.dim{background:#5c4526;font-size:13.5px}
.ok-row{display:flex;flex-wrap:wrap;align-items:center;margin-bottom:4px}.ok-chip{border:8px solid transparent;border-image:var(--ik-tag) 15 fill/10px stretch;min-height:44px;padding:0 6px;font-size:17px;color:#2b1d12}.ok-chip.on{border-image:var(--ik-dark) 22 fill/11px stretch;color:#ffd98a}.ok-pw{margin-left:10px;font-style:italic;color:#5c4526}
.ok-q{width:100%;display:flex;gap:10px;align-items:center;text-align:left;border:9px solid transparent;border-image:var(--ik-card) 24 fill/12px stretch;min-height:50px;padding:0 4px;font-size:17.5px;line-height:1.22;color:#2b1d12}.ok-q.on{border-image-source:var(--ik-cardon)}.ok-q[disabled]{opacity:.55;cursor:not-allowed}.ok-q .ik{width:26px;height:26px;margin:0;flex:none}.ok-q>span{flex:1;min-width:0}.ok-q b{font-weight:400;font-size:20px}.ok-q i{font-size:16px;color:#5c4526}.ok-q small{font-size:15px;color:#5c4526;white-space:nowrap}
.ok-bar{position:sticky!important;bottom:0;z-index:6!important;display:flex;gap:9px;align-items:center;margin:10px -8px 0;padding:8px 10px calc(8px + env(safe-area-inset-bottom));background:#211a13;color:#f0e2c0;border-top:3px solid #dba63f}.ok-slot{flex:none;width:46px;height:54px;border:2.5px dashed #a08a5c;border-radius:4px 8px 5px 9px/9px 5px 8px 4px;display:grid;place-items:center;color:#a08a5c;overflow:hidden}.ok-slot.f{border:2.5px solid #dba63f}.ok-slot.f :is(img,.ok-mono){width:100%;height:100%;border:0;border-radius:0}
.ok-sum{flex:1;min-width:0;font-size:16px;line-height:1.2}.ok-hp{height:15px;max-width:260px;margin:2px 0 4px;border:5px solid transparent;border-image:var(--ik-bar) 10 fill/6px stretch}.ok-hp i{display:block;height:100%;background:var(--ik-teal) 0 0/60px 100%}.ok-bar .ok-go{flex:none}
body:has(.ok-bar) #audioCtl{bottom:auto;top:10px;left:auto;right:10px}
/* a character comes home */
.ok-won{display:flex;gap:12px;align-items:center;text-align:left;margin:4px 0 8px;border:10px solid transparent;border-image:var(--ik-oath) 20 fill/13px stretch;padding:2px 4px}.ok-won :is(img,.ok-mono){flex:none;width:58px;height:70px}.ok-won b{display:block;font:400 21px/1.12 'IM Fell English',Georgia,serif;color:#1f6a6a}.ok-won span{font:italic 400 16.5px/1.25 'IM Fell English',Georgia,serif;color:#5c4526}
@media(max-width:560px){.ok-grid{grid-template-columns:minmax(0,1fr)}.ok-tabs button{font-size:17px;padding:0 3px}.ok-bar .ok-go{font-size:18px;padding:0 1px}.ok-sum{font-size:15px}.ok-card{justify-content:center}}
@media(max-width:360px){.ok-c{grid-template-columns:58px minmax(0,1fr);gap:7px}.ok-c :is(img,.ok-mono){width:58px;height:72px}.ok-c b{font-size:18.5px}.ok-c :is(i,.ok-mv){font-size:15px;overflow-wrap:anywhere}.ok-tk,.ok-tk.dim{font-size:12px}}
'''
TAG='[fix_own_kit]'; MARK='/* fix_own_kit */'; SRC=os.path.join('src','game.src.html'); HEAD='</style>\n</head>'; AT='function menuScreen(){\n'
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if MARK in s: die('Already applied -- nothing to do.')
if '/* fix_ink_tome */' not in s: die('ERROR: run fix_ink_tome.py first. Nothing written.')
for l,a in [('end of <head> styles',HEAD),('JS insertion point',AT)]:
    if s.count(a)!=1: die('ERROR: anchor "%s" found %d times (expected 1). Nothing written.'%(l,s.count(a)))
if s.index(AT)<s.index('window.ABC_INK={'): die('ERROR: fix_ink_tome sits after the insertion point. Nothing written.')
for fn in ('scrimStartKit', 'scrimKitScreen', 'scrimScreen', 'handleScrim', 'scrimOverModal', 'scrimYouPlayer', 'scrimArtOnGain', 'scrimArtPool', 'bmOwned', 'transcriptEncode', 'transcriptApply', 'scrimTriviaText', 'metaSave'):
    if len(re.findall(r'(?<![\w.])function %s\('%fn,s))!=1: die('ERROR: %s() not found exactly once. Nothing written.'%fn)
for a in ('const SCRIM_KITS = {','const TRANSCRIPT_V2_ORDER=[','const TRANSCRIPT_FIELDS=['):
    if s.count(a)!=1: die('ERROR: "%s" not found exactly once. Nothing written.'%a)
new=s.replace(HEAD,CSS+HEAD,1).replace(AT,JS+'\n'+AT,1)
if new.count(MARK)!=2: die('ERROR: post-check failed. Nothing written.')
bak=SRC+'.bak_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print(TAG+' Applied.'); print(TAG+' Backup: '+bak); print(TAG+' Next: python3 build.py')
