"""V10.2 UI / protocol integration with an in-memory PeerJS test double.
No external signalling or WebRTC is exercised by this suite. Fixtures are injected
on the authoritative host; guests execute actual network commands / choices.
"""
from pathlib import Path
source=Path(__file__).with_name('browser-tests.py').read_text()
exec(compile(source[:source.index('with sync_playwright() as pw:')],str(Path(__file__).with_name('browser-tests.py')),'exec'))
import traceback
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    root=browser.new_page(viewport={'width':1800,'height':1000},color_scheme='dark')
    root.set_default_timeout(10000)
    errors=[];root.on('pageerror',lambda e: errors.append(e.stack));root.on('dialog',lambda d:d.accept())
    root.set_content('<div style="display:flex;flex-wrap:wrap">'+''.join(f'<iframe id="{i}" style="width:850px;height:460px"></iframe>' for i in ['host','guest1','guest2'])+'</div>')
    root.evaluate('''() => {window.__sendTestMessage=(from,m)=>{for(let f of document.querySelectorAll('iframe'))if(f.contentWindow!==from)setTimeout(()=>f.contentWindow.__receiveTestMessage?.(m),0)}}''')
    nethtml=HTML.replace('<body>','<body>'+TEST_SHIM+'<script>'+MOCK_PEER+'</script>',1)
    root.evaluate('html=>{for(let f of document.querySelectorAll("iframe"))f.srcdoc=html}',nethtml)
    frame=lambda id:root.locator('#'+id).element_handle().content_frame()
    host,g1,g2=map(frame,['host','guest1','guest2']); fs=[host,g1,g2]
    def wait(f,s,timeout=10000): f.wait_for_function(s,timeout=timeout)
    def click(f,sel): f.locator(sel).click(timeout=5000)
    def click_dom(f,sel): f.locator(sel).evaluate('(b)=>b.click()')
    def all_wait(s):
        for f in fs: wait(f,s)
    def sync():
        wait(host,'game && !busy && !game.failure')
        snap=host.evaluate('JSON.stringify({turn:game.turn,active:game.active,positions:game.players.map(p=>p.pos),sizes:game.players.map(p=>p.hand.length),duels:game.players.map(p=>p.stats.duels)})')
        for f in fs[1:]: f.wait_for_function('v=>game && !busy && JSON.stringify({turn:game.turn,active:game.active,positions:game.players.map(p=>p.pos),sizes:game.players.map(p=>p.hand.length),duels:game.players.map(p=>p.stats.duels)})===v',arg=snap,timeout=10000)
        for i,f in enumerate(fs[1:],1):
            check(f.evaluate('game.players[P2P.seat].hand.every(c=>c!==null) && game.players.filter((p,j)=>j!==P2P.seat).every(p=>p.hand.every(c=>c===null))'),'Main privée invité '+str(i))
    try:
        for f in fs:f.wait_for_selector('#createOnline')
        host.locator('#onlineName').fill('Alice');click(host,'#createOnline');host.wait_for_selector('.roomcode');code=host.locator('.roomcode').inner_text()
        for f,name in [(g1,'Bob'),(g2,'Claire')]:
            click(f,'#joinOnline');f.locator('#onlineName').fill(name);f.locator('#roomCode').fill(code);click(f,'#joinOnline');wait(f,'P2P.seat>0 && document.querySelector("#lobbyRoster")?.textContent.includes('+json.dumps(name)+')')
        all_wait('P2P.connected');check([f.evaluate('P2P.seat') for f in fs]==[0,1,2],'Création / connexion, 3 humains, 3 sièges distincts')
        click(host,'[data-mode=advanced]');all_wait('P2P.lobbyConfig.mode==="advanced"');check(True,'Mode Avancé synchronisé')
        click(host,'#startOnline')
        for f in fs:
            wait(f,'game && document.querySelector("#modal").open && !!document.querySelector(".keep-powers")')
            el=f.locator('.keep-powers').first
            print('Choix initial, visibilité:',f.evaluate('P2P.seat'),el.is_visible(),flush=True)
            if el.is_visible():
                wait(f,'P2P.connected');el.evaluate('(b)=>b.click()')
            else: raise AssertionError('Choix initial masqué au joueur '+str(f.evaluate('P2P.seat')))
        all_wait('game && !busy && !game.openingPending && P2P.connected');sync();check(host.evaluate('ALL_CARDS.reduce((s,d)=>s+game.copies(d.id),0)===137'),'Paquet 137, démarrage et choix initiaux')
        # Host ends its first turn, then guest acts through real network.js.
        host.evaluate('endTurn()');all_wait('game.active===1 && !busy');sync();check(g1.evaluate('P2P.canAct()') and not g2.evaluate('P2P.canAct()'),'Tour transmis à Bob, Claire ne peut pas jouer')
        g1.evaluate('''() => {const a=game.legal().find(a=>a.type==='recycle'&&a.arg===null);if(!a)throw Error('recyclage absent');execute(a)}''');all_wait('game.flags.v101Recycle===1 && !busy');sync();check(True,'Recyclage à distance synchronisé')
        # Configure a legal action by guest, resulting in a mandatory duel with two choices.
        host.evaluate('''() => {paused=true;clearTimeout(botTimer);window.testGive=(c,i,col=false)=>{let p=game.players[i],dest=col?p.col:p.hand;if(dest.includes(c))return;for(let a of [game.deck,...game.monsters,game.pd,game.md,...game.players.map(p=>p.hand)]){if(a===dest)continue;let k=a.indexOf(c);if(k>=0){a.splice(k,1);dest.push(c);return}}throw Error('Carte absente '+c)};window.testClearHands=()=>{for(let p of game.players)for(let k=p.hand.length-1;k>=0;k--){let c=p.hand[k];if(isMonster(c)){p.hand.splice(k,1);game.monsters[CARDS[c].e].push(c)}}};testClearHands();for(let [i,pos] of [[0,3],[1,2],[2,3]]){game.players[i].pos=pos;game.players[i].record=Math.max(game.players[i].record,pos)};game.flags.startPos=2;const e=game.tiles[3];testGive(ALL_CARDS.filter(d=>isMonster(d.id)&&d.e===e).sort((a,b)=>game.strength(b.id)-game.strength(a.id))[0].id,1);testGive(DASH,1);game.check();P2P.publish()}''')
        wait(g1,'game.players[1].pos===2 && game.players[0].pos===3 && !busy');g1.evaluate('''() => {let a=game.legal().find(a=>a.type==='power'&&a.c===DASH);if(!a)throw Error('DASH absent');execute(a)}''')
        wait(g1,'document.querySelector("#modal").open && document.querySelector("#modalContent").textContent.includes("choisis ton adversaire")');check(host.evaluate('busy') and not g2.evaluate('document.querySelector("#modal").open'),'Duel obligatoire : choix privé du joueur déplacé, deux adversaires')
        # Lose guest transport while a mandatory duel prompt is awaiting reply.
        g1.evaluate('window.__dropTransport()');wait(host,'!P2P.connected');wait(g1,'P2P.connected && document.querySelector("#modal").open',timeout=12000)
        check(g1.evaluate('P2P.seat===1') and 'choisis ton adversaire' in g1.locator('#modalContent').inner_text(),'Reconnexion en plein duel, choix restauré')
        g1.locator('[data-answer]').filter(has_text='Claire').evaluate('(b)=>b.click()');wait(g1,'document.querySelector("#modal").open && document.querySelector("#modalContent").textContent.includes("Victoire au duel")');g1.locator('[data-answer]').filter(has_text='Avancer').evaluate('(b)=>b.click()')
        all_wait('!busy && game.players[1].pos===4');sync();check(host.evaluate('game.players[1].stats.duels===1 && game.players[2].stats.duels===1 && game.players[0].stats.duels===0'),'Duel obligatoire : choix de Claire et résultat unique, synchronisé')
        # Now put host and Claire on consecutive floors to exercise a chain.
        host.evaluate('''() => {testClearHands();let k=Array.from({length:15},(_,i)=>i+2).find(n=>game.tiles[n]!==game.tiles[n+1]);for(let [i,pos] of [[0,k],[1,k-1],[2,k+1]]){game.players[i].pos=pos;game.players[i].record=Math.max(game.players[i].record,pos)};game.flags.startPos=k-1;window.testK=k;for(let e of [game.tiles[k],game.tiles[k+1]])testGive(ALL_CARDS.filter(d=>isMonster(d.id)&&d.e===e).sort((a,b)=>game.strength(b.id)-game.strength(a.id))[0].id,1);testGive(DASH,1);game.check();P2P.publish()}''')
        k=host.evaluate('testK');g1.wait_for_function('k=>game.players[1].pos===k-1 && !busy',arg=k);g1.evaluate('execute(game.legal().find(a=>a.type==="power"&&a.c===DASH))')
        for _ in range(2):
            wait(g1,'document.querySelector("#modal").open && document.querySelector("#modalContent").textContent.includes("Victoire au duel")');g1.locator('[data-answer]').filter(has_text='Avancer').evaluate('(b)=>b.click()')
        g1.wait_for_function('k=>!busy && game.players[1].pos===k+2',arg=k);sync();check(host.evaluate('game.players[1].stats.duels===3 && game.players[0].stats.duels===1 && game.players[2].stats.duels===2'),'Deux duels consécutifs, décisions distantes et positions finales cohérentes')
        # Refresh guest at idle, restoring session token and exact hand.
        hand=g1.evaluate('JSON.stringify(game.players[1].hand)');g1.evaluate('window.__dropTransport()');wait(host,'!P2P.connected');root.evaluate('html=>{document.querySelector("#guest1").srcdoc=html}',nethtml);g1=frame('guest1');fs[1]=g1;wait(g1,'P2P.connected && game && P2P.seat===1',15000);check(g1.evaluate('JSON.stringify(game.players[1].hand)')==hand,'Rechargement invité : siège et main retrouvés');sync()
        # Test a reaction by an inactive player, then a Leviak activation from a guest.
        host.evaluate('''() => {testClearHands();for(let p of game.players)for(let k=p.hand.length-1;k>=0;k--){if([WALL,FORT,SHIELD].includes(p.hand[k]))game.deck.push(p.hand.splice(k,1)[0])};for(let [i,pos] of [[0,1],[1,4],[2,7]]){game.players[i].pos=pos;game.players[i].record=Math.max(game.players[i].record,pos)};game.flags.startPos=4;testGive(FIRE,1);testGive(WALL,2);game.check();P2P.publish()}''')
        wait(g1,'game.players[2].pos===7 && game.players[1].pos===4 && !busy');g1.evaluate('execute(game.legal().find(a=>a.type==="power"&&a.c===FIRE&&a.arg===2))')
        wait(g2,'document.querySelector("#modal").open && !![...document.querySelectorAll("[data-answer]")].find(x=>x.textContent.includes("Rempart"))');check(host.evaluate('busy') and not g2.evaluate('P2P.canAct()'),'Réaction distante proposée hors de son tour')
        g2.locator('[data-answer]').filter(has_text='Rempart').evaluate('(b)=>b.click()');all_wait('!busy && game.players[2].v101ReactionOther');sync();check(host.evaluate('game.players[2].pos===7'),'Rempart bloque le recul, réaction consommée et état cohérent')
        host.evaluate('''() => {testClearHands();for(let [i,pos] of [[0,6],[1,4],[2,9]]){game.players[i].pos=pos;game.players[i].record=Math.max(game.players[i].record,pos)};for(let c of [4,5,6,7])testGive(c,1,true);game.check();P2P.publish()}''')
        wait(g1,'!busy && game.players[0].pos===6 && game.legal().some(a=>a.type==="attraction"&&a.arg===0)');g1.evaluate('execute(game.legal().find(a=>a.type==="attraction"&&a.arg===0))');all_wait('!busy && game.players[0].pos===5');sync();check(g1.evaluate('!game.legal().some(a=>a.type==="attraction")'),'Leviak commandé par invité : rapprochement et une activation par tour')
        # Host idle checkpoint is restored after dropping all data channels.
        before=host.evaluate('JSON.stringify({turn:game.turn,active:game.active,players:game.players.map(p=>({pos:p.pos,hand:p.hand,col:p.col})),deck:game.deck})');host.evaluate('window.__dropTransport()');wait(g1,'!P2P.connected');wait(g2,'!P2P.connected');root.evaluate('html=>{document.querySelector("#host").srcdoc=html}',nethtml);host=frame('host');fs[0]=host;all_wait('P2P.connected && game && !busy');check(host.evaluate('JSON.stringify({turn:game.turn,active:game.active,players:game.players.map(p=>({pos:p.pos,hand:p.hand,col:p.col})),deck:game.deck})')==before,'Rechargement hôte à l’arrêt : état complet et mains préservés');sync()
        check(not errors,'Aucune exception JavaScript : '+str(errors))
    except Exception:
        for n,f in zip(['host','g1','g2'],fs):
            try: print('DIAG',n,f.evaluate('''() => ({seat:P2P.seat,mode:P2P.mode,connected:P2P.connected,busy,game:!!game,modal:document.querySelector('#modal')?.open,modalText:document.querySelector('#modalContent')?.textContent?.slice(0,200),status:document.querySelector('#networkStatus')?.textContent,positions:game?.players?.map(p=>p.pos),turn:game?.turn,active:game?.active,failure:game?.failure})'''),flush=True)
            except Exception as e: print(e)
        print('ERRORS',errors);root.screenshot(path='/tmp/telp2p_failure.png');raise
    finally: browser.close()
