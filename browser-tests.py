"""Chromium smoke tests, including two-browser transport through an in-memory PeerJS test double.
Run from v2: python browser-tests.py (requires playwright and chromium).
This is not a test of the public PeerJS signalling/ICE infrastructure.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile, subprocess
ROOT=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
    out=Path(d)/'page.html'
    subprocess.run(['python',str(ROOT/'build.py'),str(out)],check=True)
    HTML=out.read_text()
# The container browser has URL and native clipboard access disabled by administrator.
# Mount the in-memory HTML directly; replace clipboard/storage/history in this test only.
TEST_SHIM=r"""<script>
window.__copied='';Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.__copied=text},readText:async()=>window.__copied}});
const store=window.frameElement?(parent.__testStores??=new Map()).get(window.frameElement.id)||(()=>{let m=new Map();parent.__testStores.set(window.frameElement.id,m);return m})():new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,String(v)),removeItem:k=>store.delete(k)}});
Object.defineProperty(window,'sessionStorage',{value:{getItem:k=>store.get('s'+k)??null,setItem:(k,v)=>store.set('s'+k,String(v)),removeItem:k=>store.delete('s'+k)}});
history.replaceState=()=>{};
</script>"""
def load(page,peer=False):
    page.set_content(HTML.replace('<body>','<body>'+TEST_SHIM+('<script>'+MOCK_PEER+'</script>' if peer else ''),1),wait_until='load')
# Cross-tab transport uses a test broker instead of PeerJS signalling/RTC.
MOCK_PEER=r'''(() => {
const bus = {postMessage:m=>parent.__sendTestMessage(window,m),onmessage:null};window.__receiveTestMessage=m=>bus.onmessage?.({data:m});
const peers = new Map(), conns = new Map();
function id(){return Math.random().toString(36).slice(2)+Date.now()}
class Emitter { constructor(){this.handlers={}} on(k,fn){(this.handlers[k]??=[]).push(fn);return this} emit(k,...a){for(let fn of this.handlers[k]||[])fn(...a)} }
class Conn extends Emitter {constructor(key,local,remote){super();this.key=key;this.local=local;this.remote=remote;this.open=false;conns.set(key,this)} send(m){if(!this.open)throw Error('Closed');bus.postMessage({kind:'data',key:this.key,from:this.local,to:this.remote,m})} close(){if(!this.open)return;this.open=false;bus.postMessage({kind:'close',key:this.key,from:this.local,to:this.remote});this.emit('close')}}
class Peer extends Emitter {constructor(name){super();this.id=name||id();this.open=false;peers.set(this.id,this);setTimeout(()=>{this.open=true;this.emit('open',this.id)},10)} connect(remote){let key=id(),c=new Conn(key,this.id,remote);bus.postMessage({kind:'connect',key,from:this.id,to:remote});return c} destroy(){this.open=false;for(let c of conns.values())if(c.local===this.id)c.close();peers.delete(this.id);this.emit('close')} reconnect(){this.open=true;this.emit('open',this.id)} }
bus.onmessage=({data:m})=>{let p=peers.get(m.to);if(!p)return;if(m.kind==='connect'){let c=new Conn(m.key,p.id,m.from);c.open=true;p.emit('connection',c);bus.postMessage({kind:'ack',key:m.key,from:p.id,to:m.from});c.emit('open');return}let c=conns.get(m.key);if(!c)return;if(m.kind==='ack'){c.open=true;c.emit('open')}if(m.kind==='data')c.emit('data',m.m);if(m.kind==='close'){c.open=false;c.emit('close')}};window.Peer=Peer;window.__dropTransport=()=>{for(const c of conns.values())if(c.open)c.close()};
})();'''

def check(cond, msg):
    assert cond, msg
    print('PASS', msg, flush=True)

def pause(page):
    page.evaluate('paused=true;clearTimeout(botTimer)')

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':1366,'height':900},color_scheme='dark',permissions=['clipboard-read','clipboard-write'])
    errors=[]
    def track(p):p.on('pageerror',lambda e: errors.append(str(e)));return p
    page=track(ctx.new_page());load(page);check(page.locator('#createOnline').is_visible() and page.locator('#joinOnline').is_visible() and page.locator('#localGame').is_visible(),'Accueil : trois points d’entrée');page.locator('#localGame').click();page.wait_for_selector('[data-mode=discovery]')
    check(page.locator('[data-mode=discovery]').get_attribute('aria-pressed')=='true' and not page.locator('#customRules').is_visible(),'Découverte par défaut, options techniques masquées')
    check('compétences individuelles et coûts spéciaux sont désactivés' in page.locator('#setupGuideBody').text_content(),'UX : guide express Découverte avant partie')
    page.locator('#numPlayers').select_option('2');page.locator('#startGame').click();page.wait_for_selector('.choice-option');page.locator('.choice-option').filter(has_text='Garder tous').click();page.wait_for_function('!busy');pause(page)
    check(page.evaluate("game.config.mode==='discovery' && game.config.talents==='C0'") and page.locator('#tower .floor').count()==16,'Découverte : partie jouée à 15 étages')
    check('Résonance' not in page.locator('#flags').inner_text() and page.locator('.skill-line').count()==0,'Découverte : compétences et indicateur Résonance masqués')
    check(page.evaluate("!threshold(CARDS.find(c=>c.hybrid)).includes(' ou ')") and page.evaluate("!visiblePowerText(FIRE,true,true).includes('Résonance')"),'Découverte : descriptions hybrides et Résonance masquées')
    check(page.locator('#tower .named-token').filter(has_text='Robot 1').count()==1,'UX : pion Robot 1 identifié par son nom')
    own_hand=page.evaluate('JSON.stringify(game.players[0].hand)')
    page.locator('#players [data-inspect="1"]').click()
    check('Robot 1' in page.locator('#collectionsHeading').inner_text() and page.evaluate('JSON.stringify(game.players[0].hand)')==own_hand and page.evaluate('game.active')==0,'UX : inspection adversaire sans changer la main ni le tour')
    page.locator('#backToMe').click();check('Joueur 1' in page.locator('#collectionsHeading').inner_text(),'UX : retour à mes collections')
    page.locator('#tower [data-inspect="1"]').click();check('Robot 1' in page.locator('#collectionsHeading').inner_text(),'UX : inspection par pion')
    page.locator('#backToMe').click();page.locator('#rulesBtn').click()
    check(page.locator('#guidePanel').is_visible() and 'Compétences, coûts et combinaisons' not in page.locator('#guideBody').inner_text(),'UX : guide latéral Découverte sans compétences avancées')
    page.locator('#helpPreference').click();check(page.evaluate("document.body.classList.contains('help-minimal')"),'UX : aide discrète activable')
    page.locator('#helpPreference').click();page.locator('#closeGuide').click()
    page.locator('#flags .flag').filter(has_text='Invocation').hover();check('Une invocation normale par tour' in page.locator('#uxTooltip').inner_text(),'UX : tooltip au survol')
    page.locator('#newBtn').click();page.locator('#localGame').click()
    page.locator('[data-mode=advanced]').click();check(page.locator('#modeSummary').inner_text()=='Avancé · 25 étages' and page.evaluate('readRules().rock_ally_threshold')==3,'Avancé R8-wide à 25 étages')
    page.locator('#showActiveRules').click();check('Résonance oui' in page.locator('#activeRulesSummary').inner_text(),'consultation des règles actives')
    page.locator('#customizeMode').click();check(page.locator('#customRules').is_visible() and page.evaluate('readRules().mode')=='custom' and page.evaluate('readRules().height')==25,'personnaliser conserve les réglages Avancé')
    check(page.evaluate("getComputedStyle(document.documentElement).colorScheme") in ('only light','light only'),'thème clair forcé sous OS sombre')
    page.locator('#rulePreset').select_option('d2');page.locator('[data-config=height]').select_option('20');page.locator('#numPlayers').select_option('2');page.locator('#type1').select_option('human');page.locator('#startGame').click();page.wait_for_selector('#passReady');page.locator('#passReady').click();pause(page)
    check(page.locator('#tower .floor').count()==21,'tour de 20 étages réelle')
    check(page.evaluate('game.config.ascent')=='D2','configuration personnalisée appliquée')
    # Controlled real hunt choice, original popup in browser. Arrange exactly two options, one already in hand.
    page.evaluate('''() => {let p=game.players[0];function take(c){for(let a of [game.deck,...game.monsters,...game.players.map(p=>p.hand)]){let k=a.indexOf(c);if(k>=0){a.splice(k,1);p.hand.push(c);return}}}take(0);let floor=game.tiles.indexOf(0);p.pos=p.record=floor;game.flags.startPos=floor;let pile=game.monsters[0];for(let c of [0,1]){let k=pile.indexOf(c);if(k>=0)pile.splice(k,1);else throw Error('missing');}pile.push(1,0);if(!p.hand.includes(FIRE))take(FIRE);render()}''')
    page.evaluate('''() => {let a=game.legal().find(a=>a.type==='convert'&&a.c===FIRE&&a.arg===0);execute(a)}''');page.wait_for_selector('.choice-option.duplicate-choice')
    check(page.locator('.choice-option.duplicate-choice').inner_text().find('Déjà en main')>=0,'choix chasse : doublon présent en main identifié')
    check(page.locator('.choice-option.new-choice').inner_text().find('Nouvelle espèce')>=0,'choix chasse : espèce nouvelle identifiée')
    check(page.locator('.choice-context').is_visible(),'main et collections consultables dans la décision')
    choices=page.locator('.choice-option').all_text_contents();turn=page.evaluate('game.turn')
    page.locator('#inspectBoard').click();page.wait_for_selector('#pendingDecision')
    check(not page.locator('#modal').is_visible() and page.locator('#resumeDecision').is_visible() and page.evaluate('busy && game.turn=== '+str(turn)),'UX : chasse suspendue sans annulation ni avancement')
    page.locator('#players [data-inspect="1"]').click();check(page.evaluate('inspectionSeat===1') and page.evaluate('game.players[1].name') in page.locator('#collectionsHeading').inner_text(),'UX : consultation du plateau pendant choix')
    page.locator('#rulesBtn').click();check(page.locator('#guidePanel').is_visible(),'UX : guide consultable pendant une décision suspendue')
    page.locator('#resumeDecision').click();check(page.locator('.choice-option').all_text_contents()==choices,'UX : mêmes options à la reprise de chasse')
    page.locator('.choice-option.new-choice').click();page.wait_for_function('!busy');check(page.evaluate('game.players[0].hand.includes(1)'),'créature sélectionnée effectivement reçue')
    page.locator('#exportReplayBtn').click();page.wait_for_function("document.querySelector('#toast').textContent.includes('copiée')")
    replay=json.loads(page.evaluate('navigator.clipboard.readText()'))
    check(replay['config']['height']==20 and len(replay['publicLog'])==page.evaluate('game.log.length'),'payload JSON exhaustif transmis au presse-papier simulé')
    # Test new opening and skill display, single human / robot.
    page.locator('#newBtn').click();page.locator('#localGame').click();page.locator('[data-mode=advanced]').click();page.locator('#numPlayers').select_option('2');page.locator('#startGame').click();page.wait_for_selector('.choice-option');page.locator('.choice-option').filter(has_text='Convertir').first.click();page.wait_for_function('!busy');pause(page)
    check(page.locator('#tower .floor').count()==26 and page.locator('#towerNav').is_visible(),'25 étages réels et navigation visible')
    check(page.evaluate('game.players[0].hand.some(c=>isMonster(c))'),'conversion initiale facultative dans vraie interface')
    check(page.evaluate('game.config.rock_ally_threshold')==3,'Gardien seuil 3 du mode Avancé')
    # E2b option, loss preview, correct visible skill states.
    page.evaluate('''() => {let p=game.players[0];function pull(c,col=false){for(let a of [game.deck,...game.monsters,...game.players.map(p=>p.hand)]){let k=a.indexOf(c);if(k>=0){a.splice(k,1);(col?p.col:p.hand).push(c);return}}}pull(12,true);pull(13,true);pull(14);pull(15);render()}''')
    page.locator('#hand [data-card="14"]').click()
    check('sacrifie Titanroc' in page.locator('#actionPanel').inner_text(),'coût E2b visible avant validation')
    check('Élan' in page.locator('#collections').inner_text(),'compétence Roche visible dans collection')
    # Mobile layout on real Chromium with dark preference.
    page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(150)
    check(page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),'mobile : aucun débordement horizontal du plateau')
    page.locator('#towerTop').click();check(page.locator('#tower').evaluate('(e)=>e.scrollTop')==0,'tour mobile : accès sommet')
    page.locator('#towerMe').click();check(page.locator('#tower .floor.me').evaluate('(e)=>{let r=e.getBoundingClientRect(),t=e.parentElement.getBoundingClientRect();return r.top>=t.top-1&&r.bottom<=t.bottom+1}'),'tour mobile : retour à ma position')
    page.locator('#rulesBtn').click();check('Compétences, coûts et combinaisons' in page.locator('#guideBody').inner_text(),'UX : guide Avancé adapté')
    page.locator('#closeGuide').click();page.locator('#flags .flag').filter(has_text='Invocation').click();check(page.locator('#uxTooltip').is_visible(),'UX : aide accessible au toucher mobile')
    page.screenshot(path='/tmp/telemens-mobile-v08-ux.png',full_page=True)
    page.set_viewport_size({'width':1366,'height':900})
    # Preserve a multi-selection and its callbacks across suspension.
    page.evaluate("() => {window.__tradeChoice=null;tradeCards(0,'Test choix de cartes').then(x=>window.__tradeChoice=x)}")
    page.locator('#modal input[data-index]').first.check();page.locator('#inspectBoard').click();page.locator('#resumeDecision').click()
    check(page.locator('#modal input[data-index]').first.is_checked(),'UX : sélection multiple conservée')
    page.locator('#confirmTrade').click();page.wait_for_function('Array.isArray(window.__tradeChoice)');check(page.evaluate('window.__tradeChoice.length')==1,'UX : reprise de sélection résolue une seule fois')
    # Hotseat privacy handoff, before and after the private decision is revealed.
    page.evaluate('''() => {game=new Temelens({names:['Alice','Bob'],bots:[false,false],seed:129,decide,config:{...RULES_DISCOVERY,opening:false}});paused=true;render();window.__hotChoice=null;humanChoice(1,'Choix privé test',[{label:'Oui',value:true},{label:'Non',value:false}],{type:'trade'}).then(x=>window.__hotChoice=x)}''')
    page.locator('#inspectBoard').click();check(page.locator('#hand').evaluate("el=>getComputedStyle(el).visibility")=="hidden",'UX : hotseat, plateau consultable mais main masquée avant révélation')
    page.locator('#resumeDecision').click();page.locator('#revealChoice').click();page.locator('#inspectBoard').click()
    check('Bob' in page.locator('#handTitle').inner_text() and page.locator('#hand').evaluate("el=>getComputedStyle(el).visibility")=="visible",'UX : hotseat, seule la main du décideur révélé est consultable')
    page.locator('#resumeDecision').click();page.locator('.choice-option').filter(has_text='Oui').click();page.wait_for_function('window.__hotChoice===true')
    # A real out-of-turn reaction against a third player. Keep all card counts legal.
    page.evaluate('''() => {closeModal();paused=true;game=new Temelens({names:['Alice','Robot 1','Robot 2'],bots:[false,true,true],seed:812,decide,config:{...RULES_ADVANCED,opening:false}});function pull(c,j,col=false){let p=game.players[j];for(let a of [p.hand,game.deck,...game.monsters,...game.players.filter(x=>x!==p).map(x=>x.hand)]){let k=a.indexOf(c);if(k>=0){a.splice(k,1);(col?p.col:p.hand).push(c);return}}throw Error('missing '+c)}for(let c of [0,1])pull(c,1,true);pull(FIRE,1);for(let c of [12,13])pull(c,0,true);pull(WALL,0);let q=game.players[2];for(let c of q.hand.filter(c=>[WALL,FORT,SHIELD].includes(c))){q.hand.splice(q.hand.indexOf(c),1);game.deck.push(c)}game.active=1;game.newTurn();game.players[0].pos=2;game.players[1].pos=4;q.pos=7;for(let p of game.players)p.record=p.pos;game.flags.startPos=4;game.check();render();let a=game.legal().find(a=>a.type==='power'&&a.c===FIRE&&a.arg===2);if(!a)throw Error('attaque absente');execute(a)}''')
    page.wait_for_selector('.choice-option');context=page.locator('.decision-context').inner_text()
    check('Robot 1' in context and 'Robot 2' in context and 'Combustion' in context and '7 → 5' in context,'UX : réaction hors tour, attaque/cible/étages/effet exacts')
    wall=page.locator('.choice-option').filter(has_text='Rempart');check('2 pouvoirs' in wall.inner_text() and 'recul 2 → 0' in wall.inner_text(),'UX : aperçu du résultat et bonus renforcé')
    before=page.evaluate('game.players[0].hand.length');page.locator('#inspectBoard').click()
    check(page.evaluate('game.players[2].pos===7 && game.active===1 && busy') and 'Alice' in page.locator('#handTitle').inner_text(),'UX : réaction suspendue et main du défenseur consultable')
    page.locator('#resumeDecision').click();wall.click();page.wait_for_function('!busy')
    check(page.evaluate('game.players[2].pos===7 && game.players[0].hand.length=== '+str(before+1)+' && game.flags.defenseRewards.includes(0)'),'UX : réaction réellement appliquée une seule fois avec bonus')
    # New P2P context (two pages, mock transport).
    net=browser.new_context(viewport={'width':1400,'height':900});root=track(net.new_page())
    root.set_content('<div style="display:flex;gap:6px"><iframe id="host" style="width:650px;height:800px"></iframe><iframe id="guest" style="width:650px;height:800px"></iframe></div>')
    root.evaluate("""() => {window.__sendTestMessage=(from,m)=>{for(let f of document.querySelectorAll('iframe'))if(f.contentWindow!==from)setTimeout(()=>f.contentWindow.__receiveTestMessage?.(m),0)}}""")
    nethtml=HTML.replace('<body>','<body>'+TEST_SHIM+'<script>'+MOCK_PEER+'</script>',1)
    root.evaluate("html=>{document.querySelector('#host').srcdoc=html;document.querySelector('#guest').srcdoc=html}",nethtml)
    root.wait_for_function("document.querySelector('#host').contentDocument.querySelector('#createOnline') && document.querySelector('#guest').contentDocument.querySelector('#joinOnline')")
    host=root.locator('#host').element_handle().content_frame();guest=root.locator('#guest').element_handle().content_frame()
    root.set_default_timeout(10000)
    host.locator('#onlineName').fill('Hôte');host.locator('#createOnline').click();host.wait_for_selector('.roomcode');host.wait_for_function("document.querySelector('#networkStatus').textContent.includes('établie')")
    code=host.locator('.roomcode').inner_text()
    check(len(code)==8 and host.locator('#startOnline').is_disabled() and 'En attente' in host.locator('#launchHint').inner_text(),'Salon : code opérationnel, lancement bloqué pour place vacante')
    host.locator('#copyCode').click();check(host.evaluate('window.__copied')==code,'Salon : copie du code (presse-papier simulé)')
    host.locator('#copyLink').click();check(host.evaluate('window.__copied')=='https://yohanobadia.github.io/temelens/?room='+code,'Salon : lien officiel à la racine')
    check(host.evaluate("P2P.inviteCode(window.__copied)")==code,'Salon : détection du code dans le lien')
    host.locator('#addHuman').click();check(host.locator('#lobbyRoster .lobby-row').count()==3,'Salon : ajouter place humaine')
    host.locator('[data-toggle="2"]').click();check('Robot 1' in host.locator('#lobbyRoster').inner_text(),'Salon : convertir place humaine en robot')
    host.locator('[data-toggle="2"]').click();check('Place disponible' in host.locator('#lobbyRoster .lobby-row').nth(2).inner_text(),'Salon : convertir robot en place humaine')
    host.locator('[data-remove="2"]').click();check(host.locator('#lobbyRoster .lobby-row').count()==2,'Salon : supprimer place')
    guest.locator('#joinOnline').click();guest.locator('#onlineName').fill('Invité');guest.locator('#roomCode').fill('NOPE');guest.locator('#joinOnline').click();check('8 caractères' in guest.locator('#networkStatus').inner_text(),'Salon : code invalide refusé');guest.locator('#roomCode').fill(code);guest.locator('#joinOnline').click();guest.wait_for_function("document.querySelector('#lobbyRoster')?.textContent.includes('Invité')")
    host.locator('[data-mode=advanced]').click();host.locator('#addBot').click();host.locator('#botDetails summary').click();host.locator('#onlineProfile').select_option('builder')
    guest.wait_for_function("document.querySelector('.active-rules-summary')?.textContent.includes('25 étages')")
    check('Robot 1' in guest.locator('#lobbyRoster').inner_text(),'P2P : configuration et robot visibles avant lancement');check(guest.locator('[data-mode]').count()==0 and guest.locator('#startOnline').count()==0,'Salon : invité en lecture seule')
    host.locator('#startOnline').click();host.wait_for_selector('.choice-option');host.locator('.choice-option').filter(has_text='Garder tous').click();guest.wait_for_selector('.choice-option');guest.locator('.choice-option').filter(has_text='Convertir').first.click()
    host.wait_for_function('game && !busy && !game.openingPending');guest.wait_for_function('game && !busy && !game.openingPending')
    check(guest.evaluate('game.config.height')==25 and guest.evaluate('game.config.mode')=='advanced' and guest.evaluate('game.config.rock_ally_threshold')==3 and guest.evaluate('game.players[2].profile')=='builder','P2P : paramètres et profil synchronisés')
    check(guest.evaluate('game.players[1].hand.some(c=>isMonster(c))'),'P2P : choix initial invité transféré à l’hôte')
    host.locator('#endBtn').click();guest.wait_for_function('game.active===1 && !busy && P2P.connected && !document.getElementById("endBtn").disabled');check(guest.locator('#endBtn').is_enabled(),'P2P : transition vers tour invité')
    # guest legally converts a power, host authority validates; replay via guest clipboard
    guest.evaluate('''() => {let a=game.legal().find(a=>a.type==='convert');if(!a)throw Error('no convert');execute(a)}''');host.wait_for_function('game.flags.converted && !busy');guest.wait_for_function('game.flags.converted && !busy')
    check(guest.evaluate('game.flags.converted') and host.evaluate('game.flags.converted'),'P2P : action invitée appliquée une seule fois')
    check(guest.locator('#exportReplayBtn').is_disabled() and guest.evaluate('game.seed===null'),'P2P : diagnostic privé non transmis avant la fin')
    # Host triggers a legal attack on the robot; remote human can defend it.
    host.evaluate('''() => {paused=true;clearTimeout(botTimer);function pull(c,j,col=false){let p=game.players[j];if(col&&p.col.includes(c))return;for(let a of [p.hand,game.deck,...game.monsters,...game.players.filter(x=>x!==p).map(x=>x.hand)]){let k=a.indexOf(c);if(k>=0){a.splice(k,1);(col?p.col:p.hand).push(c);return}}throw Error('missing '+c)}for(let c of [0,1])pull(c,0,true);pull(FIRE,0);for(let c of [12,13])pull(c,1,true);pull(WALL,1);let q=game.players[2];for(let c of q.hand.filter(c=>[WALL,FORT,SHIELD].includes(c))){q.hand.splice(q.hand.indexOf(c),1);game.deck.push(c)}game.active=0;game.newTurn();game.players[0].pos=4;game.players[1].pos=2;q.pos=7;for(let p of game.players)p.record=Math.max(p.record,p.pos);game.flags.startPos=4;game.check();P2P.publish();let a=game.legal().find(a=>a.type==='power'&&a.c===FIRE&&a.arg===2);if(!a)throw Error('attaque absente');execute(a)}''')
    guest.wait_for_selector('.choice-option');check('Combustion' in guest.locator('.decision-context').inner_text() and 'Hôte' in guest.locator('.decision-context').inner_text(),'UX P2P : métadonnées publiques de réaction synchronisées')
    guest.locator('#inspectBoard').click();guest.wait_for_selector('#pendingDecision');host.evaluate('P2P.publish()');guest.wait_for_timeout(300)
    check(guest.locator('#resumeDecision').is_visible() and not guest.locator('#modal').is_visible() and host.evaluate('busy && game.players[2].pos===7'),'UX P2P : republier un état ne rouvre pas une décision masquée')
    guest.locator('#players [data-inspect="0"]').click();check('Hôte' in guest.locator('#collectionsHeading').inner_text() and guest.evaluate('game.players[0].hand.every(c=>c===null)'),'UX P2P : inspection publique sans dévoiler la main adverse')
    guest.evaluate('window.__dropTransport()');host.wait_for_function('!P2P.connected');guest.wait_for_function('P2P.connected && document.querySelector("#modal").open',timeout=12000)
    check(guest.evaluate('P2P.seat===1') and 'Combustion' in guest.locator('.decision-context').inner_text(),'Reconnexion : même siège et décision distante restaurée')
    guest.locator('.choice-option').filter(has_text='Rempart').click();host.wait_for_function('!busy');guest.wait_for_function('!busy')
    check(host.evaluate('game.players[2].pos===7 && game.flags.defenseRewards.includes(1)') and guest.evaluate('game.players[2].pos===7'),'UX P2P : reprise et réponse unique, état synchronisé')
    # simulate page refresh by reloading same iframe and preserving browser storage test double
    before_hand=guest.evaluate('JSON.stringify(game.players[1].hand)')
    guest.evaluate('window.__dropTransport()');host.wait_for_function('!P2P.connected')
    root.evaluate('html=>{document.querySelector("#guest").srcdoc=html}',nethtml)
    guest=root.locator('#guest').element_handle().content_frame();guest.wait_for_function('P2P.connected && game && P2P.seat===1',timeout=15000)
    check(guest.evaluate('JSON.stringify(game.players[1].hand)')==before_hand and host.evaluate('game.players.length===3'),'Reconnexion : rechargement simulé, main et siège restaurés')
    # force a valid terminal state for lifecycle testing, not a played match
    host.evaluate('''() => {paused=true;game.players[0].pos=game.height;game.checkWin();P2P.publish();victory()}''');guest.wait_for_selector('#victoryExport')
    guest.locator('#victoryExport').click();guest.wait_for_function('window.__copied.startsWith("{")')
    netreplay=json.loads(guest.evaluate('window.__copied'))
    check(len(netreplay['publicLog'])==host.evaluate('game.log.length') and netreplay['finalState']['players'][0]['hand'][0] is not None,'P2P : replay diagnostic intégral après partie, sans obfuscation')
    old_seed=host.evaluate('game.seed');host.locator('#again').click();guest.wait_for_selector('#guestReady')
    check(host.locator('#startOnline').is_disabled() and host.locator('.roomcode').inner_text()==code,'Revanche : même code, attente de disponibilité')
    guest.locator('#copyPrevious').click();guest.wait_for_function('window.__copied.startsWith("{")');check(guest.locator('#copyPrevious').is_visible(),'Revanche : replay précédent disponible au salon')
    guest.locator('#guestReady').click();host.wait_for_selector('.choice-option');host.locator('.choice-option').filter(has_text='Garder tous').click();guest.wait_for_selector('.choice-option');guest.locator('.choice-option').filter(has_text='Garder tous').click();host.wait_for_function('!busy && P2P.match===2');guest.wait_for_function('!busy && P2P.match===2')
    check(host.evaluate('game.seed')!=old_seed and host.evaluate('game.round===1 && game.turn===1') and guest.evaluate('game.players.length===3 && game.config.height===25'),'Revanche : nouvelle graine, état neuf, paramètres et participants conservés')
    host.evaluate('''() => {paused=true;game.players[0].pos=game.height;game.checkWin();P2P.publish();victory()}''');guest.wait_for_selector('#victoryExport');host.locator('#modifyAgain').click();guest.wait_for_selector('#guestReady');host.locator('[data-mode=discovery]').click();guest.wait_for_function('document.querySelector("#guestRules")?.textContent.includes("15 étages")');guest.locator('#guestReady').click();host.wait_for_function('!document.querySelector("#startOnline").disabled');host.locator('#startOnline').click();host.wait_for_selector('.choice-option');host.locator('.choice-option').filter(has_text='Garder tous').click();guest.wait_for_selector('.choice-option');guest.locator('.choice-option').filter(has_text='Garder tous').click();host.wait_for_function('!busy && P2P.match===3');guest.wait_for_function('!busy && P2P.match===3')
    check(host.evaluate('game.config.height===15 && game.turn===1') and guest.evaluate('game.config.height===15'),'Revanche : deuxième partie suivante avec règles modifiées et mêmes connexions')
    check(not errors,'aucune exception JavaScript navigateur : '+str(errors))
    browser.close()
