/* Mobile navigation only: no game rules or authority changes. */
const MOBILE_QUERY='(max-width: 600px), (max-width: 1000px) and (max-height: 500px) and (pointer: coarse)';
const mobileMedia=matchMedia(MOBILE_QUERY);
function isMobileBoard(){return mobileMedia.matches}
let mobileTab='play',mobileKey='',mobileTurn='',mobilePromptKey='',mobileAlertTimer=null;
function mobileView(tab,{scroll=true}={}){
 if(!['play','tower','players','journal'].includes(tab))return;
 mobileTab=tab;document.body.dataset.mobileView=tab;
 $('mobileNav').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mobileView===tab)));
 if(isMobileBoard()&&scroll)window.scrollTo({top:0,behavior:'auto'});
 if(isMobileBoard()&&['play','tower'].includes(tab)){let t=$('tower');let f=t.querySelector('.floor.me');if(f)t.scrollTop=f.offsetTop-(t.clientHeight-f.clientHeight)/2;}
}
function mobileShowActions(){if(!isMobileBoard())return;requestAnimationFrame(()=>{let a=$('actionPanel'),r=a.getBoundingClientRect(),nav=$('mobileNav').getBoundingClientRect(),top=document.querySelector('.statusbar').getBoundingClientRect().bottom;if(r.top<top||r.top+Math.min(r.height,140)>nav.top)a.scrollIntoView({block:'start',behavior:'smooth'})});}
function mobileVibrate(){try{if(P2P.pref('vibrate')==='1'&&!document.hidden&&typeof navigator.vibrate==='function')navigator.vibrate([85,55,85])}catch{}}
function mobileNotice(text){if(!isMobileBoard())return;let n=$('mobileNotice');n.textContent=text;n.hidden=false;clearTimeout(mobileAlertTimer);mobileAlertTimer=setTimeout(()=>{n.hidden=true},3500);mobileVibrate()}
function mobileAfterRender(){if(!game)return;let key=String(game.startedAt)+':'+P2P.match;if(key!==mobileKey){mobileKey=key;mobileTurn='';mobilePromptKey='';mobileView('play',{scroll:false})}let own=ownSeat(),turn=key+':'+game.turn+':'+game.active;if(turn!==mobileTurn){let had=!!mobileTurn;mobileTurn=turn;if(had&&game.active===own&&!game.players[own].bot&&!game.openingPending&&game.winner===null)mobileNotice('À toi de jouer')}
 document.body.classList.toggle('mobile-my-turn',game.active===own&&!game.players[own].bot&&game.winner===null);
 let nav=$('mobileNav');nav.querySelector('[data-mobile-view=play]').setAttribute('aria-label','Main : '+game.players[own].hand.length+' cartes');
}
function mobileDecisionNotice(title){if(!isMobileBoard()||!game)return;let k=game.turn+':'+title;if(k!==mobilePromptKey){mobilePromptKey=k;mobileVibrate()}}
function mobileBoardOpened(){mobileView('play',{scroll:false});document.body.classList.remove('mobile-menu-open');$('mobileMenu').setAttribute('aria-expanded','false');}
function installMobile(){
$('mobileNav').addEventListener('click',e=>{let b=e.target.closest('[data-mobile-view]');if(b){mobileView(b.dataset.mobileView);if(b.dataset.mobileView==='play'&&isMobileBoard())requestAnimationFrame(()=>document.querySelector('.hand-panel').scrollIntoView({block:'start',behavior:'auto'}))}});
$('mobileMenu').onclick=()=>{let on=document.body.classList.toggle('mobile-menu-open');$('mobileMenu').setAttribute('aria-expanded',String(on))};
// Optional haptic feedback; Safari may not expose the vibration API.
const vb=document.createElement('button');vb.type='button';vb.id='vibrationBtn';vb.className='quiet';vb.textContent='Vibration : non';$('mobileMenu').after(vb);
function vibrationLabel(){vb.textContent='Vibration : '+(P2P.pref('vibrate')==='1'?'oui':'non');vb.hidden=typeof navigator.vibrate!=='function';vb.setAttribute('aria-pressed',String(P2P.pref('vibrate')==='1'))}vibrationLabel();vb.onclick=()=>{P2P.pref('vibrate',P2P.pref('vibrate')==='1'?'0':'1');vibrationLabel();mobileVibrate()};
function mobileResize(){if(typeof game!=='undefined'&&game){$('tower').dataset.focusKey='';render();if(isMobileBoard())mobileView(mobileTab,{scroll:false})}}
if(mobileMedia.addEventListener)mobileMedia.addEventListener('change',mobileResize);else mobileMedia.addListener(mobileResize);
// Initial navigation state without accessing the engine before app.js initializes it.
document.body.dataset.mobileView='play';
}
