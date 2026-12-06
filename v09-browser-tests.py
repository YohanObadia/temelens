from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile,subprocess
root=Path(__file__).resolve().parent
shim=(root/'browser-tests.py').read_text().split('TEST_SHIM=r"""',1)[1].split('"""',1)[0]
with tempfile.TemporaryDirectory() as d:
 out=Path(d)/'app.html';subprocess.run(['python',str(root/'build.py'),str(out)],check=True);HTML=out.read_text().replace('<body>','<body>'+shim,1)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for w,h in [(780,360),(1366,768)]:
  ctx=b.new_context(viewport={'width':w,'height':h},has_touch=w<1000,is_mobile=w<1000,device_scale_factor=1);p=ctx.new_page();p.set_default_timeout(5000);err=[];p.on('pageerror',lambda e:err.append(str(e)));p.set_content(HTML,wait_until='load')
  p.locator('#localGame').click();p.locator('[data-mode=epopee]').click();p.locator('#epopeeHeight').select_option('60');assert p.evaluate('readRules().height')==60;assert p.evaluate('readRules().energy_v09 && readRules().victory==="score"');p.locator('#numPlayers').select_option('2');p.locator('#startGame').click();p.locator('.choice-option').filter(has_text='Garder tous').click();p.wait_for_function('!busy');assert p.evaluate('game.height===60&&game.config.energy_v09&&game.tiles.slice(1,31).join()===game.tiles.slice(31).join()');assert p.locator('#tower .floor').count()==31
  # Force a real state with LIGHT, then execute three steps through UI, conservation intact.
  p.evaluate('''()=>{let me=game.players[0];let pull=(c,col=false)=>{let dest=col?me.col:me.hand;if(dest.includes(c))return;let piles=[game.deck,...game.monsters,game.pd,game.md,...game.players.map(p=>p.hand)];for(let a of piles){let k=a.indexOf(c);if(k>=0){a.splice(k,1);dest.push(c);return}}throw Error('missing '+c)};for(let c of [16,17,18,19])pull(c,true);pull(LIGHT);me.pos=me.record=game.tiles.findIndex((e,i)=>e===4&&i>0)+30;game.newTurn();render();game.check()}''')
  p.locator('#hand [data-card="49"]').click();p.locator('#hand [data-card="49"]').click();p.locator('#actionPanel [data-act]').filter(has_text='3 pas de 1').click();p.wait_for_function('!busy');assert p.evaluate('game.flags.light')==2
  p.locator('#lightStepBtn').click();p.wait_for_function('!busy');p.locator('#lightStepBtn').click();p.wait_for_function('!busy');assert p.evaluate('game.flags.light===0&&game.check()');assert not p.locator('#lightStepBtn').is_visible();assert p.locator('#tower .floor.me .lap-indicator').inner_text()=='II'
  if w==780:p.screenshot(path='/mnt/data/Telemens_V09_Epopee_Mobile.png',animations='disabled')
  # Bot offers a trade; human rejects (only their own hand is exposed to them).
  p.evaluate('''()=>{clearTimeout(botTimer);game.active=1;game.round=2;game.turn=4;game.newTurn();paused=true;render();window.tradeTest=botNegotiation()}''');p.locator('.choice-option').filter(has_text='Refuser').click();p.wait_for_function('!busy');assert p.evaluate('game.flags.tradePartners.includes(0)&&game.check()');assert not err,err
  print('PASS UI, light steps, human trade refusal, physical tower',w,h,flush=True);ctx.close()
 b.close()
