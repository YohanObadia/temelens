"""Chromium, 390x844. Clipboard refusal and download payload tested independently of OS clipboard.
Downloads intercepted at the real blob anchor; byte-for-byte JSON verification.
"""
from pathlib import Path
source=Path(__file__).with_name('browser-tests.py').read_text()
exec(compile(source[:source.index('with sync_playwright() as pw:')],str(Path(__file__).with_name('browser-tests.py')),'exec'))
import hashlib
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,accept_downloads=True)
    page=ctx.new_page();page.set_default_timeout(7000);errors=[];page.on('pageerror',lambda e: errors.append(str(e)));load(page)
    page.locator('#localGame').click();page.locator('#numPlayers').select_option('2');page.locator('#startGame').click();page.wait_for_selector('.choice-option');page.locator('.choice-option').filter(has_text='Garder tous').click();page.wait_for_function('!busy');pause(page)
    page.evaluate('''() => {window.__fixture=game.replay();window.__fixture.testPayload='éclair ⚡'.repeat(350000);game.replay=()=>window.__fixture;window.__ref=JSON.stringify(window.__fixture);window.__deny=false;navigator.clipboard.writeText=async t=>{if(window.__deny)throw new DOMException('Denied','NotAllowedError');window.__copied=t};document.execCommand=()=>false;}''')
    page.locator('[data-mobile-view=journal]').click();page.locator('#exportReplayBtn').click();page.wait_for_function('window.__copied===window.__ref')
    check(page.locator('.replay-export-result').inner_text().find('copiée')>=0,'Copie simulée réussie, confirmation visible')
    page.evaluate('window.__deny=true;window.__copied=""');page.locator('#exportReplayBtn').click();page.wait_for_function("document.querySelector('.replay-export-result')?.textContent.includes('Copie impossible')")
    check(page.locator('.replay-file-link').is_visible(),'Refus clipboard : lien fichier visible')
    result=page.evaluate('''async () => {const a=document.querySelector('.replay-file-link'),r=await fetch(a.href),t=await r.text();return {ok:t===window.__ref,name:a.download,size:new Blob([t]).size,format:JSON.parse(t).format}}''')
    check(result['ok'] and result['name'].endswith('.json') and result['size']>3000000 and result['format']=='temelens-replay-v2','Blob JSON >3 Mo strictement identique au replay : '+str(result['size'])+' octets')
    page.evaluate('window.__deny=false');page.locator('.replay-export-result button').click();page.wait_for_function('window.__copied===window.__ref');check(True,'Nouvelle tentative de copie à partir du même fichier')
    page.evaluate('''() => {window.__downloads=[];document.addEventListener('click',e=>{const a=e.target.closest('a[download]');if(a){e.preventDefault();window.__downloads.push(a.download)}},true)}''')
    page.locator('#downloadReplayBtn').click();check(page.evaluate('window.__downloads.length===1'),'Téléchargement direct déclenché depuis le journal (interception du clic)')
    page.evaluate('''() => {game.players[0].pos=game.height;game.checkWin();render();victory();window.__deny=true}''');page.locator('#victoryExport').click();page.wait_for_function("document.querySelector('.replay-export-result')?.textContent.includes('Copie impossible')")
    check(page.locator('#modal .replay-file-link').is_visible(),'Erreur et lien accessibles DANS la fenêtre de victoire')
    page.locator('#victoryDownload').click();check(page.evaluate('window.__downloads.length===2'),'Téléchargement depuis la victoire (interception du clic)')
    page.locator('#seeBoard').click();page.evaluate('''() => {const b=document.getElementById('downloadReplayBtn');runReplayExport(b,()=>new Promise(r=>setTimeout(()=>r(window.__fixture),60)),'download',true)}''');page.wait_for_selector('.replay-file-link');check(page.evaluate('window.__downloads.length===2'),'Source asynchrone : attend un nouveau geste')
    page.locator('.replay-file-link').click();check(page.evaluate('window.__downloads.length===3'),'Source asynchrone : clic direct sur le lien')
    page.evaluate('P2P.board()');check(page.locator('.replay-export-result').count()==0,'Nettoyage lors du changement de partie')
    check(not errors,'Aucune erreur JavaScript : '+str(errors))
    browser.close()
