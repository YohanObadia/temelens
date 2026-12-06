from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
import subprocess, tempfile
source=(root/'browser-tests.py').read_text();shim=source.split('TEST_SHIM=r"""',1)[1].split('"""',1)[0]
with tempfile.TemporaryDirectory() as d:
 out=Path(d)/'app.html';subprocess.run(['python',str(root/'build.py'),str(out)],check=True);HTML=out.read_text().replace('<body>','<body>'+shim,1)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);
 for w,h in [(1366,768),(780,360),(932,430)]:
  ctx=b.new_context(viewport={'width':w,'height':h},has_touch=w<1000,is_mobile=w<1000,device_scale_factor=1);p=ctx.new_page();p.set_default_timeout(3500);err=[];p.on('pageerror',lambda e:err.append(str(e)));p.set_content(HTML,wait_until='load');p.locator('#localGame').click();p.locator('#numPlayers').select_option('2');p.locator('#startGame').click();p.locator('.choice-option').filter(has_text='Garder tous').click();p.wait_for_function('!busy');p.wait_for_timeout(300)
  p.evaluate('''() => {let p=game.players[0];for(let c of [0,4]){if(p.hand.includes(c))continue;for(let a of [game.deck,...game.monsters]){let k=a.indexOf(c);if(k>=0){p.hand.push(a.splice(k,1)[0]);break}}}render()}''');p.wait_for_timeout(350)
  print('START',w,h,p.evaluate('game.players[0].hand'),err,flush=True)

  last=p.locator('#handTrack .card').last; p.evaluate('window.testNode=document.querySelector("#handTrack .card:last-child")');
  # tap on exposed upper edge, even if card extends below screen
  def click_at(el,x,y):
   box=el.bounding_box(); (p.touchscreen.tap if w<1000 else p.mouse.click)(box['x']+x,box['y']+y)
  click_at(last,25,17);p.wait_for_timeout(350);assert p.evaluate('landscapeHand')=='browse';assert p.evaluate('window.testNode===document.querySelector("#handTrack .card:last-child")');p.mouse.move(w-10,85);p.evaluate('hideTip()');
  # Pick an exposed card in the row, via visible portion.
  first=p.locator('#handTrack [data-card="0"]');click_at(first,20,30);p.wait_for_timeout(350);assert p.evaluate('landscapeHand')=='selected';assert p.locator('#actionPanel').is_visible();assert p.evaluate('window.testNode===document.querySelector("#handTrack .card:last-child")');p.mouse.move(w-10,85);p.evaluate('hideTip()');print('SELECT',p.locator('#actionPanel').inner_text()[:100],flush=True)
  p.mouse.click(w-12,80);p.wait_for_timeout(350);assert p.evaluate('landscapeHand')=='closed';assert not p.locator('#actionPanel').is_visible();
  # Ensure collapsed faces remain private while passing device.
  p.evaluate('passScreen()');assert p.locator('#handPanel').evaluate("el=>getComputedStyle(el).visibility")=='hidden';p.locator('#passReady').click();p.wait_for_timeout(100)
  # Reopen using a card, select same creature and execute legal collect action.
  click_at(last,25,17);p.wait_for_timeout(350);click_at(first,20,30);p.wait_for_timeout(350);assert p.evaluate('landscapeHand')=='selected';a=p.locator('#actionPanel [data-act]:not(:disabled)').first
  if a.count():
   a.click();p.wait_for_timeout(450);assert p.evaluate('landscapeHand')=='closed';print('EXEC',p.evaluate('game.players[0].col'),p.evaluate('busy'),flush=True)
  assert not err,err;print('PASS',w,h,flush=True);ctx.close()
 b.close()
