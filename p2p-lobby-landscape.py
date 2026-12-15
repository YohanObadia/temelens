"""Additional lobby lifecycle checks. Mock signalling/transport, real Chromium DOM."""
from pathlib import Path
# Reuse the exact assembled page, test transport and storage adapters from browser-tests.py.
source=Path(__file__).with_name('browser-tests.py').read_text()
exec(compile(source[:source.index('with sync_playwright() as pw:')],str(Path(__file__).with_name('browser-tests.py')),'exec'))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    root=browser.new_page(viewport={'width':1800,'height':1000},color_scheme='dark')
    errors=[];root.on('pageerror',lambda e: errors.append(e.stack));root.on('dialog',lambda d:d.accept())
    root.set_content('<div style="display:flex;flex-wrap:wrap">'+''.join(f'<iframe id="{i}" style="width:850px;height:460px"></iframe>' for i in ['host','guest1','guest2','extra'])+'</div>')
    root.evaluate('''() => {window.__sendTestMessage=(from,m)=>{for(let f of document.querySelectorAll('iframe'))if(f.contentWindow!==from)setTimeout(()=>f.contentWindow.__receiveTestMessage?.(m),0)}}''')
    nethtml=HTML.replace('<body>','<body>'+TEST_SHIM+'<script>'+MOCK_PEER+'</script>',1)
    root.evaluate('html=>{for(let f of document.querySelectorAll("iframe"))f.srcdoc=html}',nethtml)
    frame=lambda id:root.locator('#'+id).element_handle().content_frame()
    host,g1,g2,extra=map(frame,['host','guest1','guest2','extra'])
    for f in [host,g1,g2,extra]:f.wait_for_selector('#createOnline')
    host.locator('#onlineName').fill('Alice');host.locator('#createOnline').click();host.wait_for_selector('.roomcode');code=host.locator('.roomcode').inner_text()
    check(host.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),'Salon mobile : aucun débordement horizontal à 850 px')
    # Test name persistence and explicit slot conversion/removal. Guest arrives while host changes rules.
    host.locator('#hostName').fill('Alice test');host.locator('#hostName').press('Tab')
    def join(f,name):
        f.locator('#joinOnline').click();f.locator('#onlineName').fill(name);f.locator('#roomCode').fill(code);f.locator('#joinOnline').click()
    join(g1,'Bob');host.wait_for_function('document.querySelector("#lobbyRoster").textContent.includes("Bob")')
    join(g2,'Claire');host.wait_for_function('document.querySelector("#lobbyRoster").textContent.includes("Claire")')
    check(host.locator('.lobby-row').count()==3 and g1.locator('.lobby-row').count()==3 and g2.locator('.lobby-row').count()==3,'Salon : deux invités, ajout automatique d’une place humaine')
    check('Alice test' in g1.locator('#lobbyRoster').inner_text(),'Salon : pseudo de l’hôte synchronisé')
    host.locator('#addBot').click();host.locator('#addBot').click();host.locator('#addBot').click()
    check(host.locator('#addBot').is_disabled() and host.locator('.lobby-row').count()==6,'Salon : capacité maximum de six participants')
    join(extra,'David');extra.wait_for_function('document.querySelector("#networkStatus").textContent.includes("complète")')
    check(host.locator('.lobby-row').count()==6,'Salon : septième participant refusé sans duplication')
    # Disconnect guest in lobby and restore seat automatically.
    g2.evaluate('window.__dropTransport()');host.wait_for_function('document.querySelector("#lobbyRoster").textContent.includes("Déconnecté")')
    check(host.locator('#startOnline').is_disabled(),'Salon : déconnexion bloque le lancement')
    g2.wait_for_function('P2P.connected',timeout=12000);host.wait_for_function('!document.querySelector("#startOnline").disabled')
    check(host.locator('.lobby-row').count()==6 and g2.evaluate('P2P.seat')==2,'Salon : reconnexion même siège, pas de doublon')
    # Explicit leave of a lobby guest removes their seat and allows another to join.
    g2.locator('#leaveRoom').click();host.wait_for_function('document.querySelectorAll("#lobbyRoster .lobby-row").length===5')
    check(g2.locator('#createOnline').is_visible(),'Salon : départ volontaire et retour accueil')
    # retry from rejected full-room screen; no new setup or second popup
    extra.locator('#retryRoom').click();host.wait_for_function('document.querySelector("#lobbyRoster").textContent.includes("David")',timeout=12000)
    check(host.locator('.lobby-row').count()==6 and extra.locator('#lobbyRoster').is_visible(),'Salon : réessai après libération d’une place')
    # remove a connected guest, verify slot identity shift is broadcast
    host.locator('[data-remove="1"]').click();host.wait_for_function('document.querySelectorAll("#lobbyRoster .lobby-row").length===5');g1.wait_for_function('!P2P.connected')
    check(extra.evaluate('P2P.seat')==4,'Salon : retrait d’un participant et réindexation synchronisée')
    # Remove bots, launch with two humans, then reject late joins.
    for i in [3,2,1]:host.locator(f'[data-remove="{i}"]').click()
    host.wait_for_function('document.querySelectorAll("#lobbyRoster .lobby-row").length===2')
    host.locator('#startOnline').click();host.wait_for_selector('.choice-option');host.locator('.choice-option').filter(has_text='Garder tous').click();extra.wait_for_selector('.choice-option');extra.locator('.choice-option').filter(has_text='Garder tous').click();host.wait_for_function('!busy && game && !game.openingPending');extra.wait_for_function('!busy && game && !game.openingPending')
    check(host.evaluate('game.players.length===2 && game.players.every(p=>!p.bot)') and extra.evaluate('P2P.seat===1'),'P2P : partie à deux humains démarrée et sièges corrects')
    g1.locator('#retryRoom').click();g1.wait_for_function('document.querySelector("#networkStatus")?.textContent.includes("déjà lancée")')
    check(host.evaluate('game.players.length===2'),'P2P : nouvel invité refusé pendant une partie')
    # host leaves, guests do not claim authority
    host.locator('#mobileMenu').click();host.locator('#leaveOnlineBtn').click();extra.wait_for_function('!P2P.connected');check(host.locator('#createOnline').is_visible() and extra.evaluate("P2P.mode==='guest'"),'Salon : fermeture hôte explicite, pas de migration silencieuse')
    host.locator('#createOnline').click();host.wait_for_selector('.roomcode');host.locator('[data-toggle="1"]').click();host.locator('#startOnline').click();host.wait_for_selector('.choice-option');host.locator('.choice-option').filter(has_text='Garder tous').click();host.wait_for_function('!busy && game && !game.openingPending');check(host.evaluate('game.players.length===2 && game.players[1].bot'),'P2P : partie avec un humain et un robot')
    check(not errors,'Aucune exception navigateur : '+str(errors))
    browser.close()
