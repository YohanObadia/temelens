/* Landscape UI only. Canonical engine, replay, and network authority are unchanged. */
const mobileMedia=matchMedia('(pointer: coarse), (max-width: 1000px)');
function isMobileBoard(){return mobileMedia.matches}
let mobileTab='play',mobileKey='',mobileTurn='',mobilePromptKey='',mobileAlertTimer=null;
let landscapeHand='closed',lastSeat=null,lastEventKey='',focusCollection=null,focusOwner=null;
function handState(state){
 if(state!=='selected')selected=null;
 landscapeHand=state;document.body.dataset.handState=state;
 $('handToggle').setAttribute('aria-expanded',String(state!=='closed'));
 $('handPanel').inert=false;
 if(state!=='closed')drawerState(false);
 if(state!=='browse')$('hand').scrollLeft=0;
 layoutHand();
}
function drawerState(open){$('landDrawer').hidden=!open;$('journalToggle').setAttribute('aria-expanded',String(open));if(open)handState('closed')}
function collectionFocus(){const panel=$('collections');if(!panel)return;panel.classList.toggle('collection-focus',focusCollection!==null);panel.querySelectorAll('[data-element]').forEach(row=>{let on=Number(row.dataset.element)===focusCollection;row.classList.toggle('focused-collection',on);let b=row.querySelector('[data-element-view]');b.setAttribute('aria-expanded',String(on));b.title=on?'Afficher toutes les collections':'Agrandir cette collection'})}
function mobileView(tab,{scroll=true}={}){
 if(!['play','tower','players','journal'].includes(tab))return;
 mobileTab=tab;
 if(tab==='players'){handState('closed');drawerState(false);focusCollection=null;collectionFocus();$('collections').scrollTop=0;}
 else if(tab==='journal')drawerState(true);
 else if(tab==='tower'){handState('closed');drawerState(false);$('towerMe').click()}
 else if(tab==='play'&&scroll){handState('browse')}
}
function mobileShowActions(){hideTip();if(selected!==null){handState('selected');$('actionPanel').scrollTop=0;}}
function mobileVibrate(){try{if(P2P.pref('vibrate')==='1'&&!document.hidden&&typeof navigator.vibrate==='function')navigator.vibrate([85,55,85])}catch{}}
function mobileNotice(text){if(!isMobileBoard())return;let n=$('mobileNotice');n.textContent=text;n.hidden=false;clearTimeout(mobileAlertTimer);mobileAlertTimer=setTimeout(()=>{n.hidden=true},2600);mobileVibrate()}
function mobileAfterRender(){
 if(!game)return;let key=String(game.startedAt)+':'+P2P.match,own=ownSeat(),p=game.players[own],turn=key+':'+game.turn+':'+game.active;
 if(key!==mobileKey){mobileKey=key;mobileTurn='';mobilePromptKey='';lastSeat=null;lastEventKey='';focusCollection=null;focusOwner=null;handState('closed');drawerState(false)}
 if(turn!==mobileTurn){let had=!!mobileTurn;mobileTurn=turn;handState('closed');if(had&&game.active===own&&!p.bot&&!game.openingPending&&game.winner===null)mobileNotice('À toi de jouer')}
 if(lastSeat!==own){lastSeat=own;handState('closed')}
 const owner=inspectionIndex(own);if(owner!==focusOwner){focusOwner=owner;focusCollection=null}collectionFocus();
 document.body.classList.toggle('mobile-my-turn',game.active===own&&!p.bot&&game.winner===null);
 $('dockCount').textContent=p.bot?'Main cachée':p.hand.length===0?'Main vide':p.hand.length+' cartes';
 $('handToggle').setAttribute('aria-label',p.bot?'Main cachée':'Ta main · '+p.hand.length+' cartes');
 if(landscapeHand==='selected'&&(selected===null||!p.hand.includes(selected)))handState('closed');
 layoutHand();
 // A miniature full-height overview remains visible while the detailed tower is scrollable.
 $('towerMap').innerHTML=Array.from({length:physicalHeight(game)+1},(_,k)=>physicalHeight(game)-k).map(n=>{
  let e=game.tiles[n],here=game.players.map((q,j)=>({q,j})).filter(({q})=>physicalFloor(game,q.pos)===n);
  return `<div class="map-floor${n===physicalFloor(game,p.pos)?' map-me':''}" data-map-floor="${n}" style="--map-color:${e>=0?COLORS[e]:'#83929a'}" title="Étage ${n}">${here.map(({j})=>`<i style="--pawn:${PLAYER_COLORS[j]}" title="${esc(game.players[j].name)}"></i>`).join('')}</div>`;
 }).join('');
 $('players').querySelectorAll('[data-player-row]').forEach((row,j)=>row.classList.toggle('turn-player',j===game.active));
 const events=P2P.publicLog(game),last=events.at(-1),eventKey=last?events.length+':'+last.text:'';
 if(eventKey!==lastEventKey){lastEventKey=eventKey;$('arenaEvent').textContent=last?.text||'L’expédition commence.';$('arenaHistory').replaceChildren(...events.slice(-4,-1).reverse().map(ev=>{let line=document.createElement('div');line.textContent=ev.text;return line}));let box=$('arenaEvent');box.classList.remove('event-new');void box.offsetWidth;box.classList.add('event-new')}
}
function mobileDecisionNotice(title){if(!isMobileBoard()||!game)return;let k=game.turn+':'+title;if(k!==mobilePromptKey){mobilePromptKey=k;mobileVibrate()}}
function setTopMenu(open){$('topMenuPanel').hidden=!open;$('mobileMenu').setAttribute('aria-expanded',String(open));document.body.classList.toggle('mobile-menu-open',open)}
function mobileBoardOpened(){handState('closed');drawerState(false);setTopMenu(false);}
function installMobile(){
 handState('closed');
 $('handToggle').onclick=()=>{if(!game||$('modal').open)return;hideTip();if(landscapeHand!=='closed'){handState('closed');return}handState('browse')};
 $('closeHand').onclick=()=>handState('closed');
 $('backHand').onclick=()=>handState('browse');
 // A click outside dismisses only the hand, not a pending game decision.
 document.addEventListener('click',e=>{
  if(landscapeHand==='closed'||$('modal').open||document.body.classList.contains('front-screen'))return;
  if(e.target.closest('#handToggle,#handTrack .card,#actionPanel,#confluenceInfo,#modal,#pendingDecision,#uxTooltip'))return;
  hideTip();handState('closed');
 },true);
 new ResizeObserver(()=>layoutHand()).observe($('board'));
 new ResizeObserver(()=>layoutHand()).observe($('handToggle'));
 $('hand').addEventListener('wheel',e=>{if(landscapeHand==='browse'&&$('hand').classList.contains('hand-overflow')&&Math.abs(e.deltaY)>Math.abs(e.deltaX)){e.preventDefault();$('hand').scrollLeft+=e.deltaY}},{passive:false});
 $('collections').addEventListener('click',e=>{let b=e.target.closest('[data-element-view]');if(!b)return;focusCollection=focusCollection===Number(b.dataset.elementView)?null:Number(b.dataset.elementView);collectionFocus();$('collections').scrollTop=0});
 $('journalToggle').onclick=()=>drawerState($('landDrawer').hidden);$('closeDrawer').onclick=()=>drawerState(false);
 $('towerMap').onclick=e=>{let f=e.target.closest('[data-map-floor]');if(!f)return;let t=$('tower'),row=t.querySelector(`[data-floor="${f.dataset.mapFloor}"]`);if(row)t.scrollTop=row.offsetTop-(t.clientHeight-row.clientHeight)/2};
 $('mobileMenu').onclick=()=>setTopMenu($('topMenuPanel').hidden);
 document.addEventListener('click',e=>{
  if($('topMenuPanel').hidden)return;
  if(e.target.closest('#mobileMenu'))return;
  if(e.target.closest('#topMenuPanel')){
   if(e.target.closest('.menu-commands button:not(#vibrationBtn)'))setTopMenu(false);
   return;
  }
  setTopMenu(false);
 });
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('topMenuPanel').hidden){e.preventDefault();e.stopImmediatePropagation();setTopMenu(false);$('mobileMenu').focus()}},true);
 const fs=$('fullScreenBtn');fs.hidden=!document.documentElement.requestFullscreen;fs.onclick=async()=>{try{if(document.fullscreenElement){await document.exitFullscreen()}else{await document.documentElement.requestFullscreen();try{await screen.orientation?.lock?.('landscape')}catch{}}}catch{toast('Plein écran indisponible sur ce navigateur.')} };document.addEventListener('fullscreenchange',()=>{fs.textContent=document.fullscreenElement?'Quitter le plein écran':'Plein écran'});
 const vb=document.createElement('button');vb.type='button';vb.id='vibrationBtn';vb.className='quiet';$('fullScreenBtn').after(vb);
 function vibrationLabel(){vb.textContent='Vibration : '+(P2P.pref('vibrate')==='1'?'oui':'non');vb.hidden=typeof navigator.vibrate!=='function';vb.setAttribute('aria-pressed',String(P2P.pref('vibrate')==='1'))}vibrationLabel();vb.onclick=()=>{P2P.pref('vibrate',P2P.pref('vibrate')==='1'?'0':'1');vibrationLabel();mobileVibrate()};
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('modal').open&&!modalSuspended){if(!$('landDrawer').hidden)drawerState(false);else if(landscapeHand!=='closed')handState('closed')}});
 // Rotation is a CSS-only presentation gate: don't re-render or cancel a live decision.
 const orientation=matchMedia('(orientation: portrait)');const rotate=()=>{if(!orientation.matches&&game&&!document.body.classList.contains('front-screen'))requestAnimationFrame(()=>$('towerMe').click())};if(orientation.addEventListener)orientation.addEventListener('change',rotate);else orientation.addListener(rotate);
 document.body.dataset.mobileView='play';
}

// Persistent card nodes: only their contents change when the game state changes.
function renderHandCards(i,counts,visible){
 const track=$('handTrack'),ids=visible?Object.keys(counts).map(Number).sort((a,b)=>CARDS[a].e-CARDS[b].e||a-b):[];
 const old=new Map([...track.querySelectorAll('.card[data-card]')].map(el=>[+el.dataset.card,el]));
 for(const [id,el] of old)if(!ids.includes(id))el.remove();
 for(const id of ids){
  const html=cardHTML(id,{count:counts[id],i,click:true});
  let el=old.get(id);
  if(!el||el._cardSource!==html){
   const template=document.createElement('template');template.innerHTML=html;const next=template.content.firstElementChild;
   if(!el){el=next;track.append(el)}else{el.innerHTML=next.innerHTML;el.className=next.className;for(const attr of ['data-tip','aria-label']){if(next.hasAttribute(attr))el.setAttribute(attr,next.getAttribute(attr));else el.removeAttribute(attr)}}
   el._cardSource=html;
  }
  el.onclick=()=>{
   if(!game||$('modal').open)return;
   hideTip();
   if(landscapeHand==='closed'){handState('browse');return}
   if(landscapeHand==='selected'&&selected===id){handState('closed');return}
   if(busy&&!modalSuspended)return;
   selected=id;mobileShowActions();render();
  };
 }
 // Layout uses sorted keys, without reparenting or recreating a selected card.
 track._order=ids;layoutHand();
}
function organizeHandActions(){
 const panel=$('actionPanel'),list=panel.querySelector('.actionlist');if(!list)return;
 const heading=panel.querySelector('h3'),reasons=panel.querySelector('.action-reasons');
 const details=document.createElement('details');details.className='hand-action-details';
 const summary=document.createElement('summary');summary.textContent='Détails de la carte';details.append(summary);
 for(const child of [...panel.children])if(child!==heading&&child!==list&&child!==reasons&&!child.classList.contains('pose-essential'))details.append(child);
 if(reasons&&list.querySelector('button:not(:disabled)'))details.append(reasons);
 if(details.children.length>1)panel.append(details);
 if(!list.querySelector('button')&&reasons)reasons.before(list);
}
function layoutHand(){
 const panel=$('handPanel'),track=$('handTrack'),hand=$('hand'),dock=$('handToggle');
 if(!panel||!track||!dock||!panel.clientWidth||!panel.clientHeight)return;
 const cards=new Map([...track.querySelectorAll('.card[data-card]')].map(el=>[+el.dataset.card,el]));
 const ids=(track._order||[]).filter(id=>cards.has(id));
 const W=panel.clientWidth,H=panel.clientHeight,short=innerHeight<=530;
 const dockW=Math.max(80,dock.getBoundingClientRect().right-panel.getBoundingClientRect().left-10);
 const peek=short?38:62,closedW=short?73:108;
 const selectedId=landscapeHand==='selected'?selected:null;
 const picked=cards.get(selectedId),browsing=landscapeHand==='browse';
 const rest=ids.filter(id=>id!==selectedId);
 const closedStart=short?8:24;
 const place=(el,x,y,w,r,z,expanded)=>{
  el.style.setProperty('--hand-x',`${Math.round(x)}px`);el.style.setProperty('--hand-y',`${Math.round(y)}px`);el.style.setProperty('--hand-w',`${Math.round(w)}px`);el.style.setProperty('--hand-r',`${r}deg`);el.style.zIndex=z;el.style.setProperty('--hand-z',z);
  el.classList.toggle('hand-raised',expanded);el.classList.toggle('hand-picked',el===picked);el.classList.toggle('selected',el===picked);
  el.setAttribute('aria-pressed',String(el===picked));
 };
 let trackW=W;
 if(browsing){
  const n=rest.length, ideal=Math.min(short?128:190,Math.max(76,(H-peek-25)/1.4));
  const w=n<=9?Math.min(ideal,Math.max(short?88:120,(W-28)/(1+.66*Math.max(0,n-1)))):ideal;
  const desired=Math.max(short?54:78,w*.66),step=n>1?Math.min(w+8,Math.max(desired,(W-w-24)/(n-1))):0;
  trackW=Math.max(W,w+step*Math.max(0,n-1)+24);
  const x0=Math.max(12,(trackW-w-step*Math.max(0,n-1))/2),y=Math.max(5,H-peek-w*1.4-12);
  rest.forEach((id,j)=>place(cards.get(id),x0+j*step,y+Math.min(7,Math.abs(j-(n-1)/2)*1.3),w,Math.max(-2.8,Math.min(2.8,(j-(n-1)/2)*.7)),j+1,true));
 }else{
  const n=rest.length, avail=Math.max(closedW+8,dockW-closedStart-8),w=Math.min(closedW,avail-8);
  const step=n>1?Math.max(3,Math.min(w*.81,(avail-w)/(n-1))):0,x0=closedStart+Math.max(0,(avail-w-step*Math.max(0,n-1))/2);
  rest.forEach((id,j)=>{const off=j-(n-1)/2;place(cards.get(id),x0+j*step,H-peek+Math.min(12,Math.abs(off)*2.1),w,Math.max(-9,Math.min(9,off*3)),j+1,false)});
  if(picked){
   const w=Math.min(short?136:205,Math.max(80,(H-peek-20)/1.4),W*.36),gap=short?8:15;
   const actionW=Math.min(short?285:360,Math.max(120,W-w-gap-24));
   const total=w+gap+actionW,x=Math.max(10,(W-total)/2),y=Math.max(4,H-peek-w*1.4-8);
   place(picked,x,y,w,0,100,true);
   const actions=$('actionPanel');actions.style.setProperty('--actions-x',`${Math.round(x+w+gap)}px`);actions.style.setProperty('--actions-y',`${Math.round(y)}px`);actions.style.setProperty('--actions-w',`${Math.round(actionW)}px`);actions.style.setProperty('--actions-max',`${Math.max(65,Math.round(H-peek-y-4))}px`);
  }
 }
 track.style.width=`${Math.ceil(trackW)}px`;hand.classList.toggle('hand-overflow',browsing&&trackW>W+1);
 panel.classList.toggle('has-cards',ids.length>0);
}
