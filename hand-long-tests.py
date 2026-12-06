from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
import subprocess, tempfile
source=(root/'browser-tests.py').read_text();shim=source.split('TEST_SHIM=r"""',1)[1].split('"""',1)[0]
with tempfile.TemporaryDirectory() as d:
 out=Path(d)/'app.html';subprocess.run(['python',str(root/'build.py'),str(out)],check=True);HTML=out.read_text().replace('<body>','<body>'+shim,1)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);ctx=b.new_context(viewport={'width':780,'height':360},has_touch=True,is_mobile=True);p=ctx.new_page();p.set_default_timeout(3500);p.set_content(HTML,wait_until='load');p.locator('#localGame').tap();p.locator('[data-mode=advanced]').tap();p.locator('#numPlayers').select_option('6');p.locator('#startGame').tap();p.locator('.choice-option').filter(has_text='Garder tous').tap();p.wait_for_function('!busy');p.wait_for_timeout(300)
 p.evaluate('''() => {let p=game.players[0];for(let c of [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23]){if(p.hand.includes(c))continue;for(let a of [game.deck,...game.monsters]){let k=a.indexOf(c);if(k>=0){p.hand.push(a.splice(k,1)[0]);break}}}render()}''');p.wait_for_timeout(350)
 p.evaluate('handState("browse")');p.wait_for_timeout(350);d=p.locator('#hand').evaluate('e=>[e.scrollWidth,e.clientWidth]');assert d[0]>d[1],d
 # Actual touch swipe through CDP.
 cdp=ctx.new_cdp_session(p);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':540,'y':195}]});
 for x in range(510,95,-30):
  cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':195}]});p.wait_for_timeout(12)
 cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});p.wait_for_timeout(350);scroll=p.locator('#hand').evaluate('e=>e.scrollLeft');print('long hand swipe',d,scroll,flush=True);assert scroll>50
 p.evaluate('render()');p.wait_for_timeout(200);assert abs(p.locator('#hand').evaluate('e=>e.scrollLeft')-scroll)<15
 p.evaluate('''()=>{$('hand').scrollLeft=$('hand').scrollWidth}''');p.wait_for_timeout(200);p.locator('#handTrack .card').last.tap();p.wait_for_timeout(350);assert p.evaluate('landscapeHand')=='selected';p.locator('#towerDistance').tap();assert p.evaluate('landscapeHand')=='closed';print('PASS long hand, 6 players, 25 floors',flush=True)
 b.close()
