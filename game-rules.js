/* Migration V10.1 de la base V09.1. Catalogue Excel = source des quantités et seuils. */
const v101Norm=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[’']/g,"'");
const V101_MAP=new Map();
const v101Text=s=>s.replace(/\[POUVOIR\]/g,'POUVOIR').replace(/\[CRÉATURE\]/g,'CRÉATURE').replace(/\[HAUT\]/g,'MONTE').replace(/\[BAS\]/g,'RECULE').replace(/\[ÉNERGIE\]/g,'ÉNERGIE').replace(/\[REPRISE\]/g,'REPRENDS').replace(/\[ÉCHANGE\]/g,'ÉCHANGE').replace(/\[CIBLE\]/g,'JOUEUR AU CHOIX').replace(/\[PROTECTION\]/g,'PROTÈGE').replace(/\[DISTANCE\]/g,'DISTANCE MAX.').replace(/\[DUEL\]/g,'DUEL').replace(/\[FORCE\]/g,'FORCE');
for(const r of V101_ROWS){let d=ALL_CARDS.find(x=>v101Norm(x.name)===v101Norm(r.name==='LIANES'?'Coalition':r.name));if(!d)throw Error('Carte introuvable : '+r.name);V101_MAP.set(d.id,r);if(d.id===COAL)d.name='Lianes';if(isMonster(d.id)){d.strength=r.strength;d.description=v101Text(r.base);}else{d.threshold=r.threshold;d.min=r.min;d.base=v101Text(r.base);d.enhanced=v101Text(r.effect);delete d.hybrid;V09_MIN[d.id]=r.min;}}
PROGRESSION.splice(0,PROGRESSION.length,1,1,2,2);
const v101Mode=r=>r.mode==='discovery'?'discovery':'advanced';
const v101Min=(r,c)=>V101_MAP.get(c)?.min??0;
const v101Threshold=(r,c)=>V101_MAP.get(c)?.threshold??99;
const v101OldNormalize=normalizeRules;
normalizeRules=function(input={}){let mode=input.mode||'custom';let r=v101OldNormalize(input);return {...r,height:mode==='epopee'?60:r.height,mode,preset:mode,energy_v09:true,catalogue_size:6,architecture:mode==='discovery'?'K1':'K2',talents:mode==='discovery'?'C0':'C3',pose:mode==='discovery'?'E0':'E2a',skill_version:'v08',ascent:'D3',hybrid:false,resonance:false,collection_bonus:false,fire_reward:'off',rock_reward:'off',rock_ally_cards:'all',rock_ally:true,rock_ally_wide:false,rock_ally_host:14,rock_ally_threshold:3,rock_elan:'move',rock_rebuild:'off',rock_active:false,rock_intercept:false,native_rock:0,purify_ally:false,traps:false,combat:'free',silence:false,force:false,duels:true,trade:true,traque_force:true,traque_range:25,traque_fire_element:true,traque_defender_any:true,mode};};
const v101MakeSkills=makeSkills;
makeSkills=function(r){let s=v101MakeSkills(r);const ids={1:['draw','attack'],2:['traque','immediate'],3:['cendres','attack'],5:['courant','immediate'],6:['maree','immediate'],7:['attraction','immediate'],9:['semence','anchor'],10:['greffe','immediate'],11:['symbiose','immediate'],13:['guard','guard'],14:['ally_guard','ally_guard'],15:['recover_sacrifice','sacrifice'],17:['draw','always'],18:['impulsion','immediate'],19:['surcharge','always'],100:['ferveur','immediate'],102:['escale','immediate'],104:['compost','immediate'],106:['fortification','immediate'],108:['relais','always']};return Object.entries(ids).map(([m,[effect,trigger]])=>{m=Number(m);let old=s.find(x=>x.monster===m)||{};let id=m===13?'rocobec_elan':old.id||'v101_'+m;SKILL_NAMES[id]??=CARDS[m].name;if(m===7)SKILL_NAMES[id]='Attraction';return {...old,id,monster:m,element:CARDS[m].e,threshold:V101_MAP.get(m).threshold,effect,trigger,maxActivations:1,silenceEligible:false}})};
const v101OldSkillText=skillText;skillText=function(s,r){return V101_MAP.has(s.monster)?v101Text(V101_MAP.get(s.monster).effect):v101OldSkillText(s,r)};
const V101_BASE={};for(const k of ['initExperimental','beginExperimentalTurn','check','move','poseCosts','restoreAnchor','inertiaCandidates','duel','steal','rewardElement','payPose','refreshSkills','skillStatus'])V101_BASE[k]=Temelens.prototype[k];
Object.assign(Temelens.prototype,{
 initExperimental(config,profiles){V101_BASE.initExperimental.call(this,config,profiles);for(let p of this.players){p.v101Lianes=[];p.v101ReactionOwn=false;p.v101ReactionOther=false;p.v101Attacked=false;p.v101RocoReady=false;}}
 ,copies(c){return V101_MAP.get(c)?.advanced||0}
 ,strength(c){return V101_MAP.get(c)?.strength||0}
 ,collectionCap(){return 4}
 ,isSpecial(c){return V101_MAP.get(c)?.type==='SPÉCIALE'}
 ,aff(i,e){let p=this.players[i];return this.activeCount(i,e)+Number(this.tile(i)===e)+(i===this.active?(this.flags?.energyBonus?.[e]||0)+(this.hasSkill(i,'symbiose')&&this.flags?.sylvarColor===e?1:0):0)}
 ,enhanced(i,c){return isPower(c)&&this.aff(i,CARDS[c].e)>=v101Threshold(this.config,c)}
 ,canRelay(){return false},symbioseElement(){return null},useSymbiose(){},consumeNormal(){},canResonate(){return false},async fireBonus(){return false},async defenseBonus(){return false}
 ,beginExperimentalTurn(){V101_BASE.beginExperimentalTurn.call(this);let p=this.players[this.active],f=this.flags;f.energyBonus=[0,0,0,0,0];f.sylvarColor=null;f.v101Moves=0;f.v101Recycle=0;f.v101RocoAdvance=!!(p.v101RocoReady&&!p.v101Attacked&&this.hasSkill(this.active,'guard'));p.v101Attacked=false;p.guardUsed=false;p.v101ReactionOwn=false;p.v101ReactionOther=false;for(let x of p.v101Lianes||[]){this.pending?.push(COAL);}p.v101Lianes=[];}
 ,rechargeElan(i){let p=this.players[i];p.v101RocoReady=!!this.hasSkill(i,'guard');p.v101ReactionOther=false;}
 ,async restoreAnchor(i){await V101_BASE.restoreAnchor.call(this,i);if(this.flags.v101RocoAdvance&&this.winner===null){this.flags.v101RocoAdvance=false;await this.move(i,2,i,'Rocobec');this.checkWin();}}
 ,flushPending(){for(let c of this.pending.splice(0)){if(isMonster(c))this.monsters[CARDS[c].e].unshift(c);else this.pd.push(c)}}
 ,check(){let n=this.pending.length;for(let p of this.players)for(let x of p.v101Lianes||[])this.pending.push(COAL);try{return V101_BASE.check.call(this)}finally{this.pending.length=n}}
 ,markPower(i,c){if(i===this.active&&isPower(c)){this.flags.powerSequence.push(c);if(!this.flags.usedElements.includes(CARDS[c].e))this.flags.usedElements.push(CARDS[c].e)}}
 ,v101CanReaction(i){let p=this.players[i];return i===this.active?!p.v101ReactionOwn:!p.v101ReactionOther}
 ,v101UseReaction(i){if(!this.v101CanReaction(i))throw Error('Quota réaction épuisé');this.players[i][i===this.active?'v101ReactionOwn':'v101ReactionOther']=true}
 ,async react(target,kind,amount,attacker,allowThird=true,context={}){if(amount<=0)return 0;let q=this.players[target];if(target!==attacker)q.v101Attacked=true;amount=await this.passiveGuard(target,kind,amount,attacker);if(!amount)return 0;let order=[target,...this.players.map((_,j)=>j).filter(j=>j!==target&&j!==attacker)];for(let i of order){if(!this.v101CanReaction(i))continue;let p=this.players[i],opts=[{label:'Ne pas réagir',value:null}];for(let c of new Set(p.hand)){if(c===SHIELD||c===WALL&&kind==='recoil'||c===FORT&&kind==='destruction')opts.push({label:CARDS[c].name+' · '+(this.enhanced(i,c)?'renforcé':'normal'),card:c,value:c})}if(opts.length===1)continue;let c=await this.choose(i,'Protection de '+q.name,opts,{type:'reaction',kind,amount,target,attacker,sourceCard:this.flags.currentPower,...context});if(c===null)continue;let en=this.enhanced(i,c);this.v101UseReaction(i);this.markPower(i,c);this.remove(i,c);let left=c===SHIELD?0:Math.max(0,amount-(en?2:1));this.note(`${p.name} protège ${q.name} : ${amount} → ${left}.`);if(en&&left<amount)this.draw(i,c===SHIELD?2:1,CARDS[c].name);return allowThird?this.thirdParty(target,kind,left,attacker,context):left;}return allowThird?this.thirdParty(target,kind,amount,attacker,context):amount}
 ,inertiaCandidates(i=this.active){return V101_BASE.inertiaCandidates.call(this,i).filter(j=>this.v101CanReaction(j))}
 ,v101LianePenalty(i){return this.players.reduce((n,p,j)=>n+(j===i?0:(p.v101Lianes||[]).filter(x=>!x.exempt.includes(i)).reduce((a,x)=>a+x.amount,0)),0)}
 ,async move(i,delta,actor,source,depth=0,protect=true){
  let p=this.players[i],f=this.flags;let power=isPower(f.currentPower)&&source===CARDS[f.currentPower].name;let forcedDuel=f.currentPower===DUEL&&source==='duel'&&!this._arrivalDuelDepth;let byPower=power||forcedDuel;
  if(delta>0&&i!==actor&&protect&&(byPower||source==='Leviak')&&!(await this.react(i,'forced_up',delta,actor,true,{source})))return 0;if(delta>0&&byPower){delta=Math.max(0,delta-this.v101LianePenalty(i));if(delta>0&&p.pos<this.height&&i===this.active&&i===actor&&f.v101Moves===1&&this.hasSkill(i,'impulsion'))delta++;}
  if(delta<0&&protect&&p.pos>0&&i!==actor)delta=-(await this.react(i,'recoil',Math.min(-delta,p.pos),actor,true,{source}));else if(delta<0&&i!==actor)p.v101Attacked=true;
  let old=p.pos,dst=Math.max(0,Math.min(this.height,old+delta)),n=dst-old;
  if(!n){if(delta)this.note(`${p.name} reste à l’étage ${old} (${source} : limite du plateau).`);return 0;}
  p.pos=dst;this.displacement(i,old,dst,actor,source);this.note(`${p.name} : ${old} → ${dst} (${source}).`);
  if(n>0&&byPower&&i===this.active&&i===actor)f.v101Moves++;
  if(n<0&&i!==actor&&actor===this.active&&!f.traqueTargets.includes(i))f.traqueTargets.push(i);
  await this.arrive(i,actor,depth);return n;
 }
 ,async arrive(i,actor,depth=0){
  let p=this.players[i],at=p.pos;if(at>p.record){p.record=at;if(i===this.active&&actor===i&&at<this.height)this.flags.explore=this.tile(i);}
  let others=this.players.map((q,j)=>({q,j})).filter(({q,j})=>j!==i&&q.pos===at);if(!others.length)return;
  // The departure has no elemental colour: both players have zero eligible force.
  let root=!this._arrivalDuelDepth;this._arrivalDuelDepth=(this._arrivalDuelDepth||0)+1;
  try{if(this._arrivalDuelDepth>128){this.fail('Enchaînement de duels non résolu.');throw Error(this.failure);}
   let j=await this.choose(i,'Duel obligatoire : choisis ton adversaire',others.map(({q,j})=>({label:q.name,value:j})),{type:'arrival_duel',element:this.tile(i)});
   let old=this.flags.inTraque;this.flags.inTraque=false;try{await this.duel(i,j,this.tile(i),false,false)}finally{this.flags.inTraque=old}
  }finally{this._arrivalDuelDepth--;if(root)delete this._arrivalDuelDepth;}
 }
 ,async v09Swap(i,j,source){
  let p=this.players[i],q=this.players[j],old=p.pos,dst=q.pos;if(old===dst)return false;
  if(!await this.react(j,'swap',Math.abs(dst-old),i))return false;
  p.pos=dst;q.pos=old;this.displacement(i,old,dst,i,CARDS[SWAP].name);this.displacement(j,dst,old,i,CARDS[SWAP].name);
  this.note(`${p.name} échange sa position avec ${q.name} (${old} → ${dst} ; ${dst} → ${old}).`);
  // Both positions change simultaneously; resolve arrivals in turn order, only if still there.
  for(let k of [i,j].sort((a,b)=>(a-this.active+this.players.length)%this.players.length-(b-this.active+this.players.length)%this.players.length))if(this.players[k].pos===(k===i?dst:old))await this.arrive(k,i);
  return true;
 }
 ,async steal(i,j,k=1,protect=true,context={}){if(i!==j)this.players[j].v101Attacked=true;let n=await V101_BASE.steal.call(this,i,j,k,protect,context);if(n&&i===this.active&&!this.flags.traqueTargets.includes(j))this.flags.traqueTargets.push(j);return n}
 ,async duel(i,j,e,forced=false,en=false){if(i!==j)this.players[j].v101Attacked=true;return V101_BASE.duel.call(this,i,j,e,forced,en)}
 ,poseCosts(i,c){let out=V101_BASE.poseCosts.call(this,i,c);if(this.isSpecial(c)&&this.config.talents==='C3'&&this.hasSkill(i,'greffe')){let p=this.players[i],own=p.col.filter(x=>CARDS[x].e===CARDS[c].e);if(p.col.includes(c))return [];let repl=own.length<4?[null]:[];if(this.config.architecture==='K2')repl.push(...own);for(let replace of repl)for(let sacrifice of new Set(p.hand.filter(isPower)))out.push({replace,sacrifice,greffe:false})}return out}
 ,async rewardElement(i,reward){let e=reward.element,opts=[e];if(this.hasSkill(i,'courant'))opts.push(this.tiles[this.flags.startPos]);if(this.hasSkill(i,'escale'))opts.push(this.tiles[this.players[i].pos-1],this.tiles[this.players[i].pos+1]);opts=[...new Set(opts.filter(x=>Number.isInteger(x)&&x>=0&&x<5))];return opts.length>1?this.choose(i,'Couleur de la récompense D3',opts.map(x=>({label:ELEMENTS[x],value:x})),{type:'courant'}):e}
 ,async settleSkills(i){let f=this.flags,p=this.players[i];if(f.skillsSettled)return;f.skillsSettled=true;await this.refreshSkills(i);let has=e=>this.hasSkill(i,e);if(has('relais')&&f.v101Moves>0)await this.move(i,1,i,'Arcly');if(has('surcharge')&&f.powerSequence.length>=3&&new Set(f.powerSequence.map(c=>CARDS[c].e)).size>=2)await this.move(i,2,i,'Tonnerox');if(has('draw')&&p.col.includes(1)&&this.skills(i).some(s=>s.monster===1)&&f.effectiveAttacks)this.draw(i,1,'Brazy');if(this.skills(i).some(s=>s.monster===17)&&this.tile(i)===4)this.draw(i,1,'Voltino');if(has('cendres')&&f.effectiveAttacks)await this.extraEndSkill(i,has('cendres'));if(has('semence')&&f.anchored)await this.hunt(i,2,'Floriko',true);if(has('recover_sacrifice')){let old=f.posePaid;f.posePaid=old.filter(isMonster);await this.recoverSacrifice(i,'Titanroc');f.posePaid=old;}f.skillSnapshot=this.skills(i).map(s=>s.id);this.checkWin();}
 ,async routeMove(i,c,n){let p=this.players[i];if(this.usableSkill(i,'maree')&&[PASS,DASH,SUPER,SHORT,ANCH,ARCH,LIGHT,BOUNCE].includes(c)){let opts=[{label:'Étage '+Math.min(this.height,p.pos+n),value:n}];for(let x of [n-1,n+1])if(x>=0&&p.pos+x<=this.height&&this.tiles[p.pos+x]===1)opts.push({label:'Marée · étage '+(p.pos+x),value:x});if(opts.length>1){let v=await this.choose(i,'Destination du pouvoir',opts,{type:'route'});if(v!==n)this.useSkill(i,'maree');n=v}}return this.move(i,n,i,CARDS[c].name)}
 ,legal(i=this.active){if(this.winner!==null||this.summitClosesTurn()||i!==this.active||this.openingPending||this.failure||this.players[i].pos===this.height)return [];let p=this.players[i],f=this.flags,A=[],add=(type,c,label,arg=null)=>A.push({type,c,label,arg}),power=(c,label,arg=null)=>add('power',c,label,arg),others=this.players.map((q,j)=>({q,j})).filter(x=>x.j!==i),es=[0,1,2,3,4];
 for(let c of new Set(p.hand)){let d=CARDS[c];if(!d||!this.copies(c))continue;let e=d.e;if(isMonster(c)){if(!p.col.includes(c)){let n=p.col.filter(x=>CARDS[x].e===e).length;for(let cost of this.poseCosts(i,c)){let replace=cost?.replace!=null;if(n>=4&&!replace)continue;add('collect',c,(replace?'Remplacement sans gain':'Ascension +'+PROGRESSION[n])+this.poseLabel(i,c,cost),cost);if(!replace)add('anchor',c,'Ancrage +'+PROGRESSION[n]+this.poseLabel(i,c,cost),cost)}}}else if(d.timing==='action'&&this.aff(i,e)>=v101Min(this.config,c)){let en=this.enhanced(i,c);if(c===BURN){for(let {q,j} of others)for(let k=0;k<q.col.length;k++){let m=q.col[k];power(c,'Détruire '+CARDS[m].name+' · '+q.name,[j,m]);if(en)for(let l=k+1;l<q.col.length;l++)power(c,'Détruire '+CARDS[m].name+' + '+CARDS[q.col[l]].name+' · '+q.name,[j,m,q.col[l]])}}
 else if(c===INVERT)for(let x of es)power(c,'Confluence +'+(en?2:1)+' '+ELEMENTS[x],x);
 else if(c===RECOVER){if(this.pd.length)power(c,'Reprendre '+Math.min(this.pd.length,en?2:1)+' pouvoir(s) au choix')}
 else if(c===COAL)power(c,'Lianes : ralentir les adversaires');
 else if(c===FIRE||c===WAVE){for(let j=0;j<this.players.length;j++){let q=this.players[j];if(q.pos>0)power(c,'Reculer '+q.name+' de '+(en?2:1),c===WAVE?[j,-1]:j);if(c===WAVE&&q.pos<this.height)power(c,'Avancer '+q.name+' de '+(en?2:1),[j,1])}}
 else if([STEAL,ERUP,CAT].includes(c)){for(let {q,j} of others)if(c===CAT?q.pos>0:q.hand.length||c===ERUP&&en&&q.pos>0)power(c,d.name+' · '+q.name,j)}
 else if(c===SWAP||c===TSU){for(let {q,j} of others){let gap=Math.abs(q.pos-p.pos);if(gap>0&&gap<=(c===SWAP?en?4:2:en?10:4)){power(c,'Échanger avec '+q.name,j);}}}
 else if(c===BLOOM){for(let x of es)if(this.monsters[x].length)power(c,'Floraison · '+ELEMENTS[x],x);}
 else if(c===MARKET){for(let m of new Set(p.hand.filter(isMonster)))for(let x of es)if(this.monsters[x].length)power(c,CARDS[m].name+' → '+ELEMENTS[x],[m,x])}
 else if(c===REN){let xs=this.v09SpeciesElements(i);for(let x of xs){if(!en||xs.length===1)power(c,'Renaissance · '+ELEMENTS[x],[x]);else for(let y of xs)if(y>x)power(c,'Renaissance · '+ELEMENTS[x]+' + '+ELEMENTS[y],[x,y])}}
 else if(c===ARCH){let xs=p.hand.filter(x=>isPower(x)&&CARDS[x].e===3&&x!==c);for(let a of new Set(xs)){power(c,'Sacrifier '+CARDS[a].name,[a]);if(en)for(let b of new Set(xs))if(b>=a&&(a!==b||xs.filter(x=>x===a).length>=2))power(c,'Sacrifier '+CARDS[a].name+' + '+CARDS[b].name,[a,b])}}
 else if(c===DUEL){for(let x of new Set(p.hand.filter(isMonster).map(m=>CARDS[m].e)))for(let {q,j} of others)if(Math.abs(q.pos-p.pos)<=(en?3:2))power(c,'Défier '+q.name+' · '+ELEMENTS[x],[j,x])}
 else if([PASS,DRAW,DASH,SUPER,SHORT,ANCH,LIGHT,BOUNCE].includes(c))power(c,d.name);}
 if(f.v101Recycle<(this.hasSkill(i,'compost')?2:1)){if(this.deck.length||this.pd.length)add('recycle',c,'Recycler · 1 pouvoir');if(this.monsters[e].length)add('recycle',c,'Recycler · 1 créature '+ELEMENTS[e],e)}
 if(isPower(c)&&d.e===3&&this.hasSkill(i,'fortification'))add('fortify',c,'Silexo · avancer de 1',1);
 }
 if(this.hasSkill(i,'symbiose')&&f.sylvarColor===null)for(let e of es)add('sylvar',null,'Sylvar · +1 '+ELEMENTS[e],e);
 if(this.usableSkill(i,'traque')&&p.hand.some(m=>isMonster(m)&&CARDS[m].e===0))for(let j of new Set(f.traqueTargets))if(j!==i)add('traque',null,'Pyrocorne · duel Feu contre '+this.players[j].name,j);
 if(this.usableSkill(i,'attraction'))for(let {q,j} of others)if(q.pos!==p.pos)add('attraction',null,'Leviak · rapprocher '+q.name+' de 1 étage',j);return A}
 ,async extraAction(i,a){let p=this.players[i],f=this.flags,c=a.c;if(a.type==='sylvar'){f.sylvarColor=a.arg;return true}if(a.type==='recycle'){this.remove(i,c);f.v101Recycle++;if(a.arg===null)this.draw(i,1,'recyclage');else await this.hunt(i,a.arg,'recyclage');return true}if(a.type==='fortify'){this.remove(i,c);await this.move(i,1,i,'Silexo');return true}if(a.type==='traque'){this.useSkill(i,'traque');f.inTraque=true;try{await this.duel(i,a.arg,0)}finally{f.inTraque=false}return true}if(a.type==='attraction'){this.useSkill(i,'attraction');await this.move(a.arg,Math.sign(p.pos-this.players[a.arg].pos),i,'Leviak');return true}return false}
 ,async power(i,c,arg){let p=this.players[i],f=this.flags,d=CARDS[c],en=this.enhanced(i,c);if(this.aff(i,d.e)<v101Min(this.config,c))throw Error('Énergie insuffisante');f.currentPower=c;this.auditEvent('power',{player:i,card:c,arg,enhanced:en,affinity:this.aff(i,d.e)});this.markPower(i,c);this.remove(i,c);this.note(`${p.name} joue ${d.name}${en?' ★':''}.`);
 if(c===BURN){let [j,...ms]=arg,q=this.players[j];let left=await this.react(j,'destruction',ms.length,i,true,{monsters:ms});if(left>0){let selected=ms.slice();while(selected.length>left){let save=await this.choose(j,'Créature protégée',selected.map(m=>({label:CARDS[m].name,value:m,card:m})),{type:'protect_creature'});selected.splice(selected.indexOf(save),1)}for(let m of selected){q.col.splice(q.col.indexOf(m),1);this.discard(m)}f.effectiveAttacks++;if(!f.traqueTargets.includes(j))f.traqueTargets.push(j);await this.refreshSkills(j)}}
 else if(c===INVERT){f.energyBonus[arg]+=en?2:1;this.note(`Confluence : +${en?2:1} énergie ${ELEMENTS[arg]} ce tour.`)}
 else if(c===RECOVER){for(let n=0;n<(en?2:1)&&this.pd.length;n++){let x=await this.choose(i,'Récupération · choisir un pouvoir',[...new Set(this.pd)].map(x=>({label:CARDS[x].name,card:x,value:x})),{type:'recover_power'});this.pd.splice(this.pd.indexOf(x),1);p.hand.push(x)}}
 else if(c===COAL){this.pending.splice(this.pending.lastIndexOf(c),1);let x={amount:en?2:1,exempt:[]};p.v101Lianes.push(x);for(let j=0;j<this.players.length;j++)if(j!==i&&!await this.react(j,'lianes',1,i,true,{sourceCard:COAL}))x.exempt.push(j)}
 else if(c===FIRE)await this.move(arg,en?-2:-1,i,d.name);
 else if(c===WAVE){let [j,sign]=arg,before=this.players[j].pos,own=p.pos;let moved=await this.move(j,sign*(en?2:1),i,d.name);if(en&&j!==i&&moved&&before+moved===own)await this.steal(i,j)}
 else if(c===STEAL||c===ERUP){await this.steal(i,arg,c===STEAL&&en?2:1);if(c===ERUP&&en)await this.move(arg,-3,i,d.name)}
 else if(c===CAT){await this.move(arg,en?-3:-2,i,d.name);if(en)for(let j=0;j<this.players.length;j++)if(j!==i&&j!==arg)await this.move(j,-1,i,d.name)}
 else if(c===PASS){let n=1;if(en)for(let k=1;k<=3;k++)if(this.tiles[p.pos+k]===1){n=k;break}await this.routeMove(i,c,n)}
 else if(c===SWAP||c===TSU){let old=p.pos,dst=this.players[arg].pos;if(await this.v09Swap(i,arg,d.name)){f.effectiveAttacks++;if(!f.traqueTargets.includes(arg))f.traqueTargets.push(arg);if(dst>old&&++f.v101Moves===2&&this.hasSkill(i,'impulsion'))await this.move(i,1,i,'Fulgar');}}
 else if(c===DRAW)this.draw(i,en?3:2,d.name);
 else if(c===BLOOM){let pile=this.monsters[arg],seen=[];for(let n=0;n<(en?4:3)&&pile.length;n++)seen.push(pile.pop());for(let n=0;n<(en?2:1)&&seen.length;n++){let x=await this.choose(i,'Floraison · garder une créature',[...new Set(seen)].map(x=>({label:CARDS[x].name,card:x,value:x})),{type:'hunt',element:arg});seen.splice(seen.indexOf(x),1);p.hand.push(x);p.stats.hunts++;}for(let x of seen)pile.unshift(x)}
 else if(c===MARKET){this.remove(i,arg[0]);for(let k=0;k<(en?2:1);k++)await this.hunt(i,arg[1],d.name)}
 else if(c===REN){for(let e of arg){let ids=this.v09Species(i,e);if(!ids.length)continue;let x=await this.choose(i,'Renaissance · choisir une espèce',ids.map(x=>({label:CARDS[x].name,card:x,value:x})),{type:'hunt',element:e});this.monsters[e].splice(this.monsters[e].indexOf(x),1);p.hand.push(x);p.stats.hunts++}}
 else if(c===DUEL)await this.duel(i,arg[0],arg[1],true,en);
 else if(c===ARCH){for(let x of arg)this.remove(i,x);await this.routeMove(i,c,2*arg.length)}
 else if(c===ANCH){await this.routeMove(i,c,2);if(en)p.v09Anchor=p.pos}
 else if(c===BOUNCE)await this.routeMove(i,c,en?this.v09Rebound(i):2);
 else if(c===LIGHT)await this.routeMove(i,c,en?3:2);
 else if([DASH,SUPER,SHORT].includes(c)){await this.routeMove(i,c,c===DASH&&en?2:c===SUPER&&en?3:1);if(c===SHORT&&en&&this.tile(i)===4)this.draw(i,1,d.name)}
 else throw Error('Pouvoir non traité : '+d.name);
 }
});
// Les heuristiques V09 ne connaissent pas les nouveaux arguments. Conserver un agent
// simple, explicite et sans accès à l'ordre de la pioche ; pas de prétention à la parité Python.
const v101OldScore=botScore;
botScore=function(g,a){let i=g.active,p=g.players[i],c=a.c,en=isPower(c)&&g.enhanced(i,c),j=Array.isArray(a.arg)?a.arg[0]:a.arg;
 if(a.type==='sylvar')return 2+p.hand.filter(x=>isPower(x)&&CARDS[x].e===a.arg).length;
 if(a.type==='recycle')return p.hand.length>1?(a.arg!==null&&isMonster(c)&&p.col.includes(c)?2:.45):-.5;
 if(a.type==='fortify')return p.pos+1>=g.height?100:.65;
 if(a.type==='traque')return 1.6;if(a.type==='attraction'){let q=g.players[a.arg];return q.pos>p.pos?1.8:Math.abs(q.pos-p.pos)===1?1.1:0.15;}
 if(a.type==='collect'||a.type==='anchor'){let n=PROGRESSION[g.activeCount(i,CARDS[c].e)]||0;if(a.arg?.replace!=null)return -.5;return a.type==='collect'?(p.pos+n>=g.height?100:2+n):1+n*(p.hand.filter(isPower).length<3?1.2:.25)}
 if(c===BURN&&a.type==='power')return .9+(a.arg.length-1)*.8+g.players[j].pos/g.height;
 if(c===INVERT&&a.type==='power'){let b=en?2:1;return p.hand.some(x=>x!==c&&isPower(x)&&CARDS[x].e===a.arg&&((g.aff(i,a.arg)<v101Threshold(g.config,x)&&g.aff(i,a.arg)+b>=v101Threshold(g.config,x))||(g.aff(i,a.arg)<v101Min(g.config,x)&&g.aff(i,a.arg)+b>=v101Min(g.config,x))))?3:-2}
 if(c===RECOVER&&a.type==='power')return g.pd.length>0?(en?2.4:1.2):0;
 if(c===COAL&&a.type==='power')return .75+g.players.length*.1;
 if(c===BLOOM&&a.type==='power')return g.activeCount(i,a.arg)<4?2:0;
 if(c===DRAW&&a.type==='power')return en?3:2;
 if(c===FIRE&&j===i||c===WAVE&&j===i&&a.arg[1]<0)return -3;
 if(c===WAVE&&j===i&&a.arg[1]>0)return p.pos+(en?2:1)>=g.height?100:2;
 try{let v=v101OldScore(g,a);return Number.isFinite(v)?v:-2}catch{return -2}}
chooseBotAction=function(g){let a=g.legal().map(a=>({a,v:botScore(g,a)})).sort((x,y)=>y.v-x.v);return a[0]?.v>=.55?a[0]:null};

const v101OldDecision=agentDecision;agentDecision=function(g,i,title,options,meta){if(meta.type==='reaction'){if(meta.target!==i)return null;return options.find(o=>o.value===SHIELD)?.value??options.find(o=>o.value!==null)?.value??null;}try{let v=v101OldDecision(g,i,title,options,meta);if(options.some(o=>JSON.stringify(o.value)===JSON.stringify(v)))return v;}catch(e){}return options[0]?.value??null;};
