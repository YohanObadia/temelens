from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess,tempfile
root=Path(__file__).resolve().parent
shim=(root/'browser-tests.py').read_text().split('TEST_SHIM=r"""',1)[1].split('"""',1)[0]
with tempfile.TemporaryDirectory() as d:
 out=Path(d)/'app.html';subprocess.run(['python',str(root/'build.py'),str(out)],check=True);HTML=out.read_text().replace('<body>','<body>'+shim,1)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for w,h in [(667,320),(780,360),(932,430),(1366,768)]:
  ctx=b.new_context(viewport={'width':w,'height':h},has_touch=w<1000,is_mobile=w<1000,device_scale_factor=1);p=ctx.new_page();p.set_default_timeout(5000);err=[];p.on('pageerror',lambda e:err.append(str(e)));p.set_content(HTML,wait_until='load')
  p.locator('#localGame').click();p.locator('[data-mode=advanced]').click();assert p.evaluate('readRules().pose')=='E2a';p.locator('[data-mode=epopee]').click();assert p.evaluate('readRules().pose')=='E2a';p.locator('#numPlayers').select_option('6');p.locator('#startGame').click();p.locator('.choice-option').filter(has_text='Garder tous').click();p.wait_for_function('!busy')
  p.evaluate('''()=>{let me=game.players[0];function pull(c,dest){for(let a of [game.deck,...game.monsters,game.pd,game.md,...game.players.map(p=>p.hand)]){let k=a.indexOf(c);if(k>=0){dest.push(a.splice(k,1)[0]);return}}throw Error('missing '+c)};for(let c of [...me.hand]){me.hand.splice(me.hand.indexOf(c),1);(isMonster(c)?game.md:game.pd).push(c)};pull(2,me.hand);for(let c of [0,1,3,100,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19])pull(c,game.players[1].col);for(let c of [20,21,25,28,33,38])pull(c,me.hand);render();game.check()}''')
  p.locator('#players [data-player-row]').nth(1).locator('.player-medal').click();p.wait_for_timeout(350)
  result=p.evaluate('''()=>{let r=e=>e.getBoundingClientRect(),a=r(document.querySelector('#collections')),s=[...document.querySelectorAll('#collections .slot')].map(r),hand=[...document.querySelectorAll('#handTrack .card')].map(r);return {slots:s.length,slotsBottom:Math.max(...s.map(x=>x.bottom)),containerBottom:a.bottom,handTop:Math.min(...hand.map(x=>x.top)),scroll:document.querySelector('#collections').scrollHeight-document.querySelector('#collections').clientHeight}}''');print(w,h,result,flush=True)
  assert result['slots']==20 and result['slotsBottom']<=result['containerBottom']+1 and result['slotsBottom']<=result['handTop']+1,result
  if w==780:p.screenshot(path='/mnt/data/Telemens_V09_Collections_Compactes.png',animations='disabled')
  p.evaluate('handState("browse")');p.wait_for_timeout(350);p.locator('#handTrack [data-card="2"]').click();p.wait_for_timeout(350);assert p.locator('.pose-essential').is_visible();assert 'indisponible' in p.locator('.pose-essential').inner_text();assert not p.evaluate('game.legal().some(a=>a.c===2&&a.type==="collect")')
  if w==780:p.screenshot(path='/mnt/data/Telemens_V09_Sacrifice_Bloque.png',animations='disabled')
  p.evaluate('''()=>{let m=game.players[0];let pile=game.monsters[1];m.hand.push(pile.splice(pile.indexOf(103),1)[0]);render();game.check()}''');p.wait_for_timeout(350);assert p.evaluate('game.legal().some(a=>a.c===2&&a.type==="collect"&&a.arg.sacrifice===103)');assert 'tout élément' in p.locator('.pose-essential').inner_text();p.locator('#actionPanel [data-act]').filter(has_text='sacrifie Corallin').first.click();p.wait_for_function('!busy');assert p.evaluate('game.players[0].col.includes(2)&&!game.players[0].hand.includes(103)&&game.check()');assert not err,err;print('PASS cross-element UI',w,h,flush=True);ctx.close()
 b.close()
