#!/usr/bin/env python3
"""fix_expansion_cards.py -- expansion cards do what they say, use their base deck's HP, and carry flavor text.

Run from the repo root:   python3 fix_expansion_cards.py
                          python3 build.py
Undo:                     restore src/game.src.html from the .bak_expcards file this writes.
Needs fix_1e_passives.py and fix_pack_types.py. Works with or without fix_ink_board.py.

  * All four Elsinore Bookmarks work. Five blocks that stopped nothing now stop damage.
  * Takamori, Fuyuka, Muneshige, Genba, the Nameless Suppa and the Sengekokujo Mirror follow their text.
  * Expansion characters take their base card's HP. Commanders keep theirs.
  * New card wording and a flavor line on all 129 expansion cards. No pictures are added.
  * Five short edits to existing lines; everything else is added.
"""
import os, sys, re, shutil, datetime
JS=r"""/* fix_expansion_cards */ /* ---- expansion cards: they do what they say, take their base deck's HP, and carry flavor text ----
   EX_TX  c: character or commander id -> [flavor line, attack text, block text]; b: Bookmark id and v: vocab word -> [flavor line, who says it].
   EX_ATK and EX_BLK replace a whole move's rules (its name stays). EX_BM gives Elsinore's Bookmarks effects the game knows.
   HP is read from the base card when the game loads, so a later change to a base deck reaches its reskin too. Commanders keep their own HP. */
const EX_TX={
 modern_hamlet:{c:{
   hamlet:["I cut forty minutes of lobby footage. He only has to watch three.","Screens a damning video montage before anyone can react. Strikes first. Deals +20 while you have The Ghost King in play.","Feigns a breakdown on camera; the blow finds no one home. Negate the attack entirely."],
   claudius:["My brother's name is still on the parking space. Have it repainted by Monday.","The stolen corner office, brought down in full force.","Lawyered up at false confession. Negate the attack entirely."],
   gertrude:["Two rings, one elevator. I stopped counting floors.","Torn between two logos. Deals 2\u00d7 damage while you have Claudius and The Ghost King in play.","A boardroom guard. Negates the attack entirely while you have Claudius in play. This block fails and the damage doubles while you have The Ghost King in play."],
   ghost_king:["Camera nine. Look up, son.","Bleeds through any firewall from the security feed. Gains \ud83d\udde1\ufe0f Pierce.","The recorded oath binds and turns a blow aside. Negates the attack entirely while you have Hamlet in play."],
   laertes:["I flew home with one bag and a fencing foil.","A poisoned foil that keeps burning. Inflict \ud83d\udd25 Burn. Deals 2\u00d7 damage, gains \ud83d\udde1\ufe0f Pierce once Polonius has fallen.","A grim contract with the CEO wards off the blow. Negates the attack entirely while you have Claudius in play."],
   ophelia:["They taped the wire on and told me to act natural.","A hidden mic freezes the target where they stand. Inflict \ud83e\ude79 Glue. Deals 2\u00d7 damage against Hamlet.","Throws everything into one selfless block. Negate the attack entirely."],
   polonius:["Per my last memo, and the four memos it refers to.","Buries the target in doubt-inducing paperwork. Inflict \ud83e\udec6 Smudge.","A clumsy surveillance nook. Caps incoming damage at 10."],
   horatio:["I kept every email. Somebody has to tell this straight.","Strikes only to protect \u2014 and keeps the receipts.","Shields his friend; the attack finds no one. Negate the attack entirely."],
   fortinbras:["We never raised our bid. We waited for the lobby to empty.","Buys up the shares over the bodies. Deals 2\u00d7 damage once Hamlet has fallen.","Offshore assets stand apart from the blow."],
   elsinore:["The building never sleeps. It logs.","Draws on the building's mainframe. +10 \u2694 for every Attack ABC charged.","Badge readers and turnstiles turn the attack aside."],
   rosencrantz_guildenstern:["We only asked how he was feeling. Then we billed the hours.","Old college friends hit hardest. Deals 40 instead while either side has Hamlet in play.","A warning that wards off a blow. This block fails completely while either side has Hamlet in play."],
   osric:["The heat is awful. The cold is awful. Whatever you said, sir.","Gains the spotlight as the hit lands. Grant \u2728 Highlight.","Scrubs the bad press. Clear \ud83e\udec6 Smudge."],
   voltemand_cornelius:["Norway sends its regards and a redlined contract.","Return from the rival firm with actionable intel.","Negotiated terms shield the blow. Grant \ud83d\udee1\ufe0f Laminate. Blocks 40 instead while you have Fortinbras in play."],
   yorick:["Archive box 23. Still the funniest man in the building.","A skull pulled from the archives; the reminder of mortality unsettles. Inflict \ud83e\udec6 Smudge.","A grim joke takes the sting out. Negate one incoming status effect."],
   reynaldo:["I told them he gambles. They told me the rest.","Snaps a compromising shot. Draw 1.","A tidy alibi. Clear \ud83e\ude79 Glue. Clear \ud83e\ude79 Glue from an ally."],
   claudius_mh_1e:["All in favor? I see no reason to count.","Casts doubt across the table. Inflict \ud83e\udec6 Smudge.","Lawyers and severance turn the blow aside. Negate the attack entirely."],
   ghost_mh_1e:["Every screen in the building, one frame at a time.","Loops the damning footage. Gains \ud83d\udde1\ufe0f Pierce. Inflict \ud83d\udd25 Burn.","The recorded oath turns a blow aside. Negates the attack entirely while you have Hamlet in play."],
   ophelia_mh_1e:["Is this thing still on?","The live wire pins the target in place. Inflict \ud83e\ude79 Glue.","Throws everything into one selfless block. Negate the attack entirely."],
   polonius_mh_1e:["I have eleven hundred feeds and no idea what I am looking at.","Plants a bug mid-sentence. Inflict \ud83e\udec6 Smudge.","A surveillance nook. Caps incoming damage at 10."]},
  b:{
   polaroid_mh:["Shake it all you like. The picture already knows.","Reynaldo"],
   bug_mh:["If the plant starts humming, keep talking.","Polonius"],
   answermachine_mh:["You have one saved message, from an extension we disconnected.","Elsinore"],
   restructure_mh:["Good news first: your desk is bigger. There is one desk.","Claudius"]},
  v:{
   pernicious:["The merger looks harmless. That is the pernicious part.","Horatio"],
   scourge:["HR calls me a scourge. I prefer consultant.","Hamlet"],
   malicious:["The file was marked malicious. He opened it anyway.","Osric"],
   afflict:["Do not afflict the board with details.","Polonius"],
   contagion:["One rumor on nine, and by noon the contagion had the whole tower.","Reynaldo"],
   imminent:["Layoffs are not imminent. Please ignore the boxes.","Claudius"],
   prodigal:["Your flight, your foils, your Paris rent. Prodigal does not cover it.","Polonius"],
   knavish:["They used my college login. That is a knavish trick, even for friends.","Hamlet"],
   carnal:["Bread, sleep, a good laugh. I miss the carnal things.","Yorick"],
   portentous:["Every clock in the lobby stopped at midnight. Portentous, or a bad fuse.","Horatio"],
   invulnerable:["The firewall is invulnerable. The intern is not.","Polonius"],
   sinews:["Strip the marble and you find the sinews: cable, pipe, badge reader.","Elsinore"],
   aloof:["He rode nineteen floors beside me, perfectly aloof.","Ophelia"],
   vow:["I made him one vow on a loading dock at midnight. I meant it.","Hamlet"],
   discretion:["This office runs on discretion. So does the shredder.","Gertrude"],
   abatements:["We asked for tax abatements. Norway asked for the building.","Voltemand & Cornelius"],
   ambiguous:["He told us to sleep well. With him that is ambiguous.","Rosencrantz & Guildenstern"],
   contrive:["Give me one evening and I can contrive a reason to search his desk.","Polonius"],
   beseech:["I beseech you, visit him. Bring something that isn't a contract.","Gertrude"],
   commingled:["The two estates were commingled before the flowers wilted.","Fortinbras"]}},
 frankenstein_2077:{c:{
   creature:["You gave me a serial number and left the lights off.","A brutal strike from salvaged instincts. Inflict \u2702\ufe0f Rip (System Lock).","Dissolves into the data-sprawl. Negate the attack entirely. Clear his own negative statuses."],
   walton:["Past the last relay there is only ice, and whatever is still transmitting.","The relentless pursuit of discovery empowers his next strike. Grant \u2728 Highlight.","The ship locks in Arctic ice. Grant \ud83d\udcd5 Hardcover."],
   felix:["Four names on the lease. No signal in or out.","A fierce assault. Deals 2\u00d7 damage while you have Old De Lacey in play.","Resilience from banishment. Halves the blow while you have Safiye in play."],
   victor:["It opened its eyes and I closed the terminal.","The ignition of synthetic life; his creation obeys. Inflict \u2702\ufe0f Rip (System Lock). Discard a charged Block ABC to resolve.","He locks himself away. Takes 10 recoil damage. Leaves this character \ud83e\udedf Spill."],
   clerval:["I came to the city for the poetry. They put me in sales.","Inspired by poetry, he prepares a fallback. Grant \ud83d\udcdd Margin Notes.","Shields his friends, absorbing their suffering."],
   waldman:["The old masters promised gold. We ship on Thursdays.","Volatile bio-digital reagents. Inflict \ud83d\udd25 Burn (Corruption). Ignores the target's defensive buffs.","Mentors his students. Draw 1."],
   elizabeth:["This message will decrypt once. Read it before the wedding.","A heartfelt appeal. The target's next attack deals 20 less.","A planted exploit bleeds the attacker. Inflict \ud83e\udedf Spill on the attacker. This block fails completely while either side has UNIT-0 in play."],
   caroline:["I saved a copy of my voice so the house would still say goodnight.","A final act of care passes on a lingering fever. Inflict \ud83d\udd25 Burn (Corruption).","Supreme protection for her children. Blocks 2\u00d7 while you have Dr. Victor Frank or Eliza Lavenza in play."],
   safie:["I learned your language from a stolen dictionary file. Now I write in it.","Ramping intrusion. Inflict \ud83e\udec6 Smudge (Glitch). +10 \u2694 for every character in your KO pile.","Escapes the grid entirely. Negate the attack entirely. Leaves this character Exposed."],
   justine:["That is my face in the video. It was never me.","Fabricated evidence scrambles the target. Inflict \ud83e\udec6 Smudge (Glitch). Discard a charged Attack ABC to resolve.","She accepts her martyrdom. Grant \ud83d\udee1\ufe0f Laminate."],
   delacey:["My eyes went offline years ago. Sit down. You sound tired.","Judges by inner nature. Gains \ud83d\udde1\ufe0f Pierce against villains.","Blind to monstrous form, he listens with an open heart. Blocks 60 instead against UNIT-0."],
   william:["My brother builds people. What do you do?","A naive provocation. Costs 10 of your own HP.","Holds up his mother's miniature. Discard a random card from hand to resolve."],
   victor_f77_1e:["They run on my clearance. They always have.","The ignition of synthetic life; his creation obeys. Inflict \u2702\ufe0f Rip (System Lock).","Retreats behind blast doors and dead-man switches. Negate the attack entirely."],
   delacey_f77_1e:["There is nothing here to hack. I only listen.","Sees the truth beneath the synthetic, and strikes at it.","Judges without prejudice; the attack finds no purchase. Negate the attack entirely."]},
  b:{
   overclock:["The manual says never. The manual has not met my deadline.","Dr. Victor Frank"],
   hardening:["They build the doors thin here. So I learned to be the door.","UNIT-0"],
   logicbomb:["It sits quietly until you need your hands.","Safiye"],
   memleak:["First it forgets your name. Then it forgets to stop.","Dr. Waldman"]},
  v:{
   ardent:["My signal is weak. My curiosity is ardent.","Cass Walton"],
   inexorable:["You may close the door. I am inexorable, and I do not need to charge.","UNIT-0"],
   paroxysm:["It woke laughing, a paroxysm that blew every fuse in the lab.","Dr. Victor Frank"],
   indefatigable:["The courier drones are indefatigable. I am on my third coffee.","Henry Cleaver"],
   sagacity:["Eyes are cheap. Sagacity you cannot bolt on.","Old De Lacey"],
   salubrious:["The brochure called the lower levels salubrious. It was printed uptown.","Felix"],
   cull:["They cull the old models every spring. I hid in April.","Safiye"],
   filial:["I ran the filial subroutine. It asks for a father and times out.","UNIT-0"],
   repine:["Why repine? Cut the wire and walk.","Safiye"],
   chimera:["A mind with no maker was a chimera, they told me. Then it said good morning.","Dr. Victor Frank"],
   assuage:["No patch will assuage it. It wants an answer.","Dr. Waldman"],
   ignominy:["They looped my face on every screen. Ignominy in forty languages.","Justine"],
   apathy:["The whole city scrolls past a fire. That is apathy at full brightness.","Eliza Lavenza"],
   vacillate:["I vacillate between the wedding and the evidence.","Eliza Lavenza"],
   odious:["He saw an odious thing in the doorway. I was holding firewood.","UNIT-0"],
   precipitous:["The ice is precipitous on both sides, and the map ends here.","Cass Walton"],
   languid:["Systems go languid before they fail. People do, too.","Caroline"],
   aver:["I aver it under oath and under scan: I was asleep.","Justine"],
   progeny:["You signed the patent. Now sign for your progeny.","UNIT-0"],
   amiable:["The stranger was amiable. Then my son turned on the lights.","Old De Lacey"],
   flagrant:["A flagrant breach, logged at noon by someone wearing my badge.","Dr. Waldman"],
   sanguinary:["The arena feeds are sanguinary, and the ads are for soap.","Henry Cleaver"]}},
 sengekokujo:{c:{
   macbeth:["Three old women bowed to me. I have not slept since.","Ambition made blade. If this attack knocks a character out, it inflicts \ud83d\udd25 Burn on itself.","Slips the blow, eyes on the throne. Clear \ud83e\udea2 Tear."],
   lady_macbeth:["Snow melts from the sleeve. This does not.","A spotless hand that will never come clean. Inflict \ud83e\udec6 Smudge.","Winter composure turns the strike aside. Clear \ud83d\udd25 Burn and \ud83e\udedf Spill."],
   banquo:["You set a place for me, my lord. I came.","The Onry\u014d returns to the feast, a bleeding, vengeful haunt. Inflict \ud83e\udedf Spill.","Spectral plate turns steel to mist. Negate one incoming status effect."],
   duncan:["Leave the lanterns low. I am among friends.","The old lord's authority, soft but sovereign. Gain \u2728 Highlight.","Even at rest, the daimy\u014d's guard holds firm. Grant \ud83d\udee1\ufe0f Laminate until your next turn."],
   witches:["We only spin. You pull the thread.","Three crones spin the thread of a stolen crown. Inflict \ud83e\ude79 Glue and \ud83e\udedf Spill \u2014 your choice.","Vanish into the whispering forest. Negate one incoming status effect."],
   malcolm:["I rode south with nine men and my father's seal.","The true heir gathers a borrowed army. Clear \ud83e\udec6 Smudge from an ally.","Guards against the assassin's reach. Clear \ud83e\udea2 Tear."],
   macduff:["The wolf dug me out of the snow. I owe her one tyrant.","Not born of woman; the beast-born wolf cannot be stopped. Ignores \ud83d\udee1\ufe0f Laminate.","Stands his ground through the tyrant's fury. Clear \ud83d\udd25 Burn."],
   ross:["The letter is old by the time I arrive. The blood is not.","A messenger who navigates shifting tides. Draw 1.","Deflects without losing his head. Clear \ud83e\ude79 Glue."],
   hecate:["He asked the crones. He should have asked the forest.","The ancient forest spirit mocks mortal arrogance. Inflict \u2702\ufe0f Rip.","Wrapped in old-god protection. Grant \ud83d\udee1\ufe0f Laminate until your next turn."],
   fleance:["Father told me to run. He did not say how far.","The boy who escapes to carry on the line. Gain \u2728 Highlight.","Slips the ambush into darkness. Clear \u2702\ufe0f Rip."],
   donalbain:["Two heirs on one road make one grave.","The younger son flees to divide the danger. Clear \ud83e\ude79 Glue from an ally.","Vanishes to a distant province. Blocks an extra 20 if the attacker has \ud83d\udd25 Burn."],
   murderers:["No crest, no names. Half now.","Low-born shinobi hired for a shameful kill. Inflict \ud83e\udea2 Tear.","Gone before the answer comes. Negate the next negative status effect."],
   apparitions:["Ask quickly. The fox-fire burns only three times.","Fox-fire visions scramble the mind. Inflict \ud83e\udec6 Smudge. Remove the target's \u2728 Highlight.","Ghost-light turns aside the strike. Negate one incoming status effect."],
   siward:["Was the wound in front? Then I have no more questions.","A battle-hardened warlord leads the charge. Deals +20 while this character has \u2728 Highlight.","Decades of battle harden his defense. Clear \ud83e\udea2 Tear."],
   porter:["Knock all you like. This gate has opened for worse.","The drunken porter opens the gate to the underworld. Inflict \ud83e\ude79 Glue.","Bars the way with a comedic grumble. Clear \ud83d\udd25 Burn and \ud83e\udec6 Smudge."],
   takamori_1e:["The price keeps falling. My hands stay red.","The blade finds the tired first. Inflict \ud83e\ude79 Glue. If the defender already has a negative status, deals +20 damage.","The throne calls him from the field. Avoids the attack entirely, but Takamori must retreat to Backstage."],
   fuyuka_1e:["The screen is silk. You should have whispered.","She reads the silk before the hand moves. Guess the type on top of your opponent's deck. If correct, +20 damage and inflict \ud83e\udea2 Tear.","Winter behind a painted smile. Grants Fuyuka \ud83d\udcdd Margin Notes. If Fuyuka's HP is below 40, negate the incoming attack instead."],
   muneshige_1e:["All my men are dead. So am I. Come closer.","The dead man takes his seat. Gains \ud83d\udde1\ufe0f Pierce and ignores the target's defensive buffs. Muneshige then takes 20 recoil damage.","Spectral plate takes the blow for him."],
   genba_1e:["I was not born. I was taken.","Each lesson is a notch in the hilt. Deals +10 damage for every Bookmark in your discard pile, to +30.","The wolf gives no more ground. Caps incoming damage at 20 for this Battle Phase. Discard 1 attached Block ABC after use."]},
  b:{
   tatami:["We changed the mats twice. The stain knows the way back.","Rokur\u014d the Gatekeeper"],
   cauldron:["Stir it left to see what was. We never stir it left.","The Three Yama-uba"],
   gekokujo:["The low rise. The high never hear the stairs.","The Nameless Suppa"],
   onryo:["He is not at the door. He is at the table.","Lady Fuyuka"],
   sakaki:["Count the trees tonight. Count them again at dawn.","General Shimazu"],
   muramasa:["It never asks whose blood. I should have.","Kajiwara Takamori"],
   mirror:["Look long enough and it shows the man you stepped over.","The Pale Matriarch"]},
  v:{
   chastise:["Chastise the guard if you like. He opened the gate for a friend.","Rokur\u014d the Gatekeeper"],
   prophetic:["All weather is prophetic once you have killed your lord.","The Three Yama-uba"],
   palpable:["The silence after the toast was palpable. One cushion was empty.","Oribe"],
   dauntless:["Dauntless men ride first. I count them when they ride back.","General Shimazu"],
   laudable:["A laudable death, they wrote. Nobody asked him.","Sakai Munesuke"],
   dwindle:["Each night his candles dwindle. Each night he asks for more.","Lady Fuyuka"],
   surmise:["I surmise the lord is ill. The lord surmises I am watching.","Oribe"],
   dire:["The owl has called three nights running. Dire news likes an owl.","The Pale Matriarch"],
   malice:["There was no malice in it. There was silver.","The Nameless Suppa"],
   pernicious:["A crown is a pernicious seed. Plant it and stand back.","The Three Yama-uba"],
   lavish:["He gave lavish gifts the week he planned to take it all back.","Lord Kunimasa"],
   allegiance:["My allegiance is to the house. Tell me which house.","Oribe"],
   tyrant:["Say tyrant out loud once, and the whole valley breathes out.","Ogami Genba"],
   desolate:["Three villages on the map. Three desolate wells.","Lord Yoshiteru"],
   pristine:["The robe is pristine. Smell the sleeve.","Lady Fuyuka"],
   trifle:["A trifle, he said, and handed me a dead man's seal.","Kajiwara Takamori"],
   sacrilegious:["He drew steel inside the shrine. Even the foxes thought it sacrilegious.","The Three Apparitions"],
   predominant:["Night is predominant now. It came early and will not leave.","Lord Kunimasa"],
   avaricious:["The avaricious hand closes first and opens last.","Sakai Muneshige"],
   upbraid:["Upbraid me in the morning. Tonight I am porter to the underworld.","Rokur\u014d the Gatekeeper"]}}};
const EX_ATK={"takamori_1e":{"cost":2,"dmg":50,"label":"50/2","inflict":"glue","cond":[{"test":"defenderHasStatus","then":{"dmgAdd":20}}]},"fuyuka_1e":{"cost":2,"dmg":40,"label":"40/2","guessTopFoe":{"bonus":20,"inflict":"tear"}},"muneshige_1e":{"cost":4,"dmg":70,"label":"70/4","flags":["pierce"],"ignoreDefBuffs":true,"sacrifice":20},"genba_1e":{"cost":2,"dmg":40,"label":"40+/2","bmDiscardBonus":10,"bmDiscardCap":30}};
const EX_BLK={"creature":{"cost":3,"label":"X/3","blockType":"negate","blkCleanse":["tear","rip","glue","spill","burn","smudge"]},"elizabeth":{"cost":2,"label":"50/2","block":50,"cond":[{"test":"inPlay","scope":"either","ids":["creature"],"then":{"blockSet":0},"log":"Fatal Backdoor fails \u2014 UNIT-0 is in play."}],"inflictAtt":"spill"},"murderers":{"cost":1,"label":"30/1","block":30,"immuneNext":["tear","rip","glue","spill","burn","smudge"]},"delacey_f77_1e":{"cost":3,"label":"X/3","blockType":"negate"},"takamori_1e":{"cost":1,"label":"X/1","blockType":"negate","forceSwitchSelf":"bench"},"fuyuka_1e":{"cost":1,"block":30,"label":"30/1","grant":"marginNotes","cond":[{"test":"selfHpBelow","n":40,"then":{"negate":true}}]},"muneshige_1e":{"cost":2,"block":50,"label":"50/2"},"genba_1e":{"cost":2,"label":"20/2","blockType":"capto","cap":20,"postDiscardBlk":1}};
const EX_BM={ polaroid_mh:'mh_polaroid', bug_mh:'smudge', answermachine_mh:'mh_answermachine', restructure_mh:'mh_restructure' };
const EX_FL={};
(function(){ const E=window.EXPANSIONS||{};
  Object.keys(EX_TX).forEach(function(k){ const e=E[k], X=EX_TX[k]; if(!e||!e.battle) return; const p=e.boosterPool||{}, base=DATA.characters[e.base]||[];
    const move=function(c,q,fix,was){ const m=c[q]; if(fix[c.id]) c[q]=Object.assign({n:m.n},JSON.parse(JSON.stringify(fix[c.id]))); (c[q].cond||[]).forEach(function(r){ if(r.log&&was&&was[q]) r.log=r.log.replace(was[q].n,m.n); }); };
    (e.battle.chars||[]).concat(e.battle.commanders||[],p.commanders||[]).forEach(function(c){ const x=X.c[c.id]; if(!x) return; const b=base.find(function(z){ return z.id===(c.baseChar||c.id); });
      if(!c.fe&&b) c.hp=b.hp; if(c.fe&&b&&!c.archetype) c.archetype=b.archetype;
      move(c,'atk',EX_ATK,b); move(c,'blk',EX_BLK,b); c.atk.t=x[1]; c.blk.t=x[2]; EX_FL[c.name+'|'+c.atk.n]=[x[0]]; });
    (e.battle.bookmarks||[]).concat(p.bookmarks||[]).forEach(function(b){ if(EX_BM[b.id]) b.effect=EX_BM[b.id]; if(!b.rarity) b.rarity='C'; if(X.b[b.id]) EX_FL[b.id+'|'+b.name]=X.b[b.id];
      if(b.id==='hardening') b.text='Choose a backstage ally: it gains Hardcover (each hit deals 10 less until your next turn). Reinforce the reserves.'; });
    (e.battle.abcs||[]).forEach(function(a){ if(X.v[a.word]) EX_FL[a.q]=X.v[a.word]; }); }); })();
function exFlavor(c){ if(!c) return ''; const f=c.atk?EX_FL[c.name+'|'+c.atk.n]:c.q?EX_FL[c.q]:EX_FL[c.id+'|'+c.name]; return f?'<div class="xfl"><q>'+f[0]+'</q>'+(f[1]?'<i>\u2014 '+f[1].replace('&','&amp;')+'</i>':'')+'</div>':''; }
/* the line sits at the foot of the enlarged card. A vocab line uses its word, so it never shows in your hand, only where the answer is already marked */
{ const add=function(h,c){ const f=h&&exFlavor(c); return f?h.replace(/<\/div>\s*$/,f+'</div>'):h; };
  const ch=buildCharPreview, fe=buildFePreview, ab=buildAbcPreview, bm=buildBmPreview, hv=handViewModal;
  buildCharPreview=function(c){ return add(ch.apply(this,arguments),c); }; buildFePreview=function(f){ return add(fe.apply(this,arguments),f); };
  buildAbcPreview=function(a){ return add(ab.apply(this,arguments),a); }; buildBmPreview=function(b){ return add(bm.apply(this,arguments),b); };
  handViewModal=function(){ const h=hv.apply(this,arguments), c=h&&S&&S.you.hand[S._handView], f=c&&c.cat==='bookmark'?exFlavor(c):''; return f?h.replace('</div><div class="hv2-acts">',f+'</div><div class="hv2-acts">'):h; }; }
if(typeof ABC_BM_OWN!=='undefined') ABC_BM_OWN.push('mh_answermachine');
/* Sengekokuj\u014d Mirror: +20 and Pierce while its holder is below 40 HP and the enemy Active is above 80 */
function exMirror(att,def){ return !!(att&&def&&att._sengekokujo&&att.hp<40&&def.hp>80); }
{ const at=fpAtk; fpAtk=function(A,att,ab,def){ let n=at.apply(this,arguments); if(att) att._mirror=exMirror(att,def); if(att&&att._mirror){ n+=20; pushLog('Sengekokuj\u014d Mirror: '+att.name+' strikes up \u2014 +20 and Pierce.'); } return n; }; }
function exMirrorKO(side,att){ if(!att||!att._mirror) return; att._mirror=false; drawN(side,2); pushLog('Sengekokuj\u014d Mirror: the high fall \u2014 draw 2.'); }
/* Elsinore's Bookmarks */
function exBm(side,P,card,act,remove,commit){ const you=side==='you', F=foeOf(side), who2=who(P), end=function(){ commit(); render(); };
  const nm=function(c){ return String(c.name||(c.cat==='abc'?(c.type==='BLOCK'?'Block':'Attack')+' ABC, power '+c.power:'Card')).replace(/</g,'&lt;'); };
  if(card.effect==='mh_polaroid'){ const seen=F.hand.map(nm); remove(); drawN(side,1); pushLog(who2+' snaps The Polaroid \u2014 a look at '+(you?'the opponent\u2019s':'your')+' hand, and 1 card drawn.'); commit();
    if(you) askPick('The Polaroid \u2014 their hand<br><small class="xpk">'+(seen.join('<br>')||'Empty')+'</small>',[{label:'Done',val:0}],function(){}); else render(); return; }
  if(card.effect==='mh_restructure'){ remove(); drawN(side,2); const shed=function(i){ const c=P.hand.splice(i,1)[0]; if(c) P.discard.push(c); pushLog(who2+' restructures \u2014 drew 2'+(c?', discarded 1.':'.')); end(); };
    if(you&&P.hand.length>1) askPick('Corporate Restructuring \u2014 discard 1',P.hand.map(function(c,i){ return {label:nm(c),val:i}; }),function(i){ shed(+i); }); else shed(0); return; }
  const live=P.team.filter(function(c){ return c.hp>0; }), bad=function(c){ return STATUS_NEG.filter(function(k){ return c.status[k]&&!c.status['_'+k+'Lock']; }); };
  const go=function(t){ const k=bad(t)[0]; if(k){ delete t.status[k]; if(k==='spill') delete t.status.spillAmt; if(k==='smudge') delete t.status._smudgeHalf; } const up=grant(t,'highlight'); pushLog(who2+' replays the message \u2014 '+t.name+(k?' sheds '+statusName(k):'')+(k&&up?' and':'')+(up?' is Highlighted (+20 next attack)':'')+(k||up?'.':' is unmoved.')); remove(); end(); };
  if(you&&live.length>1) askPick('The Answering Machine \u2014 which character?',live.map(function(c){ return {label:c.name+'  '+c.hp+'/'+c.maxHp,val:c.uid}; }),function(u){ go(live.find(function(c){ return c.uid===u; })||act); });
  else go(live.slice().sort(function(a,b){ return bad(b).length-bad(a).length; })[0]||act); }
"""
CSS=r"""/* fix_expansion_cards */
.xfl{margin-top:10px;padding-top:8px;border-top:1px solid currentColor;border-color:color-mix(in srgb,currentColor 28%,transparent);font:italic .86rem/1.4 Georgia,'Times New Roman',serif;text-align:center;text-wrap:balance}
.xfl q{quotes:'\201C' '\201D'}.xfl i{display:block;font-size:.76rem;opacity:.8;margin-top:2px}
.hv2-col>.xfl{max-width:300px;margin:8px auto 0;padding:8px 12px;color:#f4ecd6;border:0;border-radius:8px;background:rgba(24,15,10,.92)}
.xpk{display:block;max-height:46vh;overflow:auto;font-size:.8em;font-weight:400;line-height:1.5;margin-top:6px}"""
TAG='[fix_expansion_cards]'; MK='/* fix_expansion_cards */ /* ----'; SRC=os.path.join('src','game.src.html'); AT='function menuScreen(){\n'; CAT='</style>\n</head>'
EDITS=[  # (what, old, new)
 ('Bookmark effects',"    case 'f77_boost_bench':{\n","    case 'mh_polaroid': case 'mh_answermachine': case 'mh_restructure': exBm(side,P,card,act,remove,commit); return;   /* fix_expansion_cards */\n    case 'f77_boost_bench':{\n"),
 ('Mirror effect',"if(pk){ grant(pk,'highlight'); pk._sengekokujo=true;","if(pk){ pk._sengekokujo=true;"),
 ('Mirror Pierce',"let pierce=(ab.flags||[]).includes('pierce') || condPierce;","let pierce=(ab.flags||[]).includes('pierce') || condPierce || !!att._mirror;"),
 ('Mirror knockout',"  const koed = def.hp<=0;\n","  const koed = def.hp<=0; if(koed) exMirrorKO(side,att);\n"),
 ('Hardening log',"'s chassis \u2014 next attack blocked.","'s chassis \u2014 hits deal 10 less.")]
def die(m): sys.exit(TAG+' '+m)
if not os.path.exists(SRC): die('ERROR: run from the repo root (src/game.src.html not found).')
with open(SRC,encoding='utf-8',newline='') as f: s=f.read()
if MK in s: die('Already applied -- nothing to do.')
for t in ('/* fix_1e_passives */ /* ----','function ptPack('):
    if t not in s: die('ERROR: an earlier patch is missing (%s). Nothing written.'%t)
for l,a in [('JS insertion point',AT),('CSS insertion point',CAT)]+[(w,o) for w,o,_ in EDITS]:
    if s.count(a)!=1: die('ERROR: %s found %d times (expected 1). Nothing written.'%(l,s.count(a)))
for fn in ('fpAtk','buildCharPreview','buildFePreview','buildAbcPreview','buildBmPreview','askPick','drawN','grant','statusName'):
    if len(re.findall(r'(?<![\w.])function %s\('%fn,s))!=1: die('ERROR: %s() not found exactly once. Nothing written.'%fn)
for k in ('modern_hamlet','frankenstein_2077','sengekokujo'):
    if 'window.EXPANSIONS.%s='%k not in s: die('ERROR: expansion %s not found. Nothing written.'%k)
if s.index('/* fix_1e_passives */ /* ----')>s.index(AT): die('ERROR: unexpected order of patches. Nothing written.')
calls=s.count('The Mousetrap calls'); new=s.replace('The Mousetrap calls','${ab.n} calls'); want=len(new)
for w,o,n in EDITS: new=new.replace(o,n,1); want+=len(n)-len(o)
new=new.replace(AT,JS+AT,1).replace(CAT,CSS+'\n'+CAT,1); want+=len(JS)+len(CSS)+1
if new.count(MK)!=1 or len(new)!=want: die('ERROR: post-check failed. Nothing written.')
bak=SRC+'.bak_expcards_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); shutil.copyfile(SRC,bak)
with open(SRC+'.tmp','w',encoding='utf-8',newline='') as f: f.write(new)
os.replace(SRC+'.tmp',SRC)
print(TAG+' Applied: expansion card fixes, base-deck HP, new wording and flavor lines. Backup: '+bak); print(TAG+' Next: python3 build.py')
