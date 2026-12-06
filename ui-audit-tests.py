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
  ctx=b.new_context(viewport={'width':w,'height':h},has_touch=w<1000,is_mobile=w<1000,device_scale_factor=1);p=ctx.new_page();p.set_default_timeout(4500);err=[];p.on('pageerror',lambda e:err.append(str(e)));p.set_content(HTML,wait_until='load');p.locator('#localGame').click();p.locator('#numPlayers').select_option('2');p.locator('#startGame').click();p.locator('.opening-floor').wait_for();p.wait_for_timeout(150)
  def bounds(selector): return p.locator(selector).bounding_box()
  def safe(selector):
   x=bounds(selector);t=bounds('.tower-panel');assert x and t,(selector,x,t);assert x['x']>=-1 and x['x']+x['width']<=t['x']+1,(w,selector,x,t);assert x['y']>=-1 and x['y']+x['height']<=h+1,(w,selector,x);return x
  def capture(name):
   if w==780:p.screenshot(path=f'/mnt/data/Telemens_UI_{name}.png',animations='disabled')
  safe('#modal');capture('Choix_initial');p.locator('#inspectBoard').click();p.wait_for_timeout(200);safe('#resumeDecision');safe('#pendingDecision');assert w>=1000 or abs(bounds('#towerTop')['y']-bounds('#towerBottom')['y'])<2; t=bounds('#tower');f=bounds('[data-floor="1"]');assert f['y']>=t['y']-1 and f['y']+f['height']<=t['y']+t['height']+1,(w,t,f);assert p.locator('#resumeDecision').evaluate('(e)=>e.getBoundingClientRect().height')>=40;capture('Inspection_plateau');p.evaluate('handState("browse")');p.wait_for_timeout(350);p.locator('#handTrack .card').last.click();p.wait_for_timeout(350);assert p.evaluate('landscapeHand')=='selected';p.locator('#resumeDecision').click();p.locator('#inspectBoard').click();p.locator('#rulesBtn').click();safe('#guidePanel');p.locator('#closeGuide').click();p.locator('#journalToggle').click();safe('#landDrawer');p.locator('#closeDrawer').click();p.locator('#resumeDecision').click();assert p.locator('#modal').is_visible();p.locator('.choice-option').filter(has_text='Garder tous').click();p.wait_for_function('!busy');p.wait_for_timeout(300)
  p.evaluate('()=>{window.testTrade=tradeCards(0,"Choisis les cartes à échanger")}');p.locator('#confirmTrade').wait_for();safe('#modal');sc=bounds('.decision-scroll');ft=bounds('.decision-footer');assert sc['y']+sc['height']<=ft['y']+1;p.locator('[data-index]').first.check();p.locator('#inspectBoard').click();safe('#resumeDecision');p.locator('#resumeDecision').click();assert p.locator('[data-index]').first.is_checked();capture('Echange');p.locator('#cancelTrade').click();
  p.evaluate('''()=>{window.testReaction=humanChoice(0,"Réagir à l’attaque ?",[{label:"Ne pas réagir",value:null},{label:"Protéger",value:1,card:1}],{type:"reaction",attacker:1,target:0,kind:"recoil",amount:2,initialAmount:3,sourceCard:0})}''');p.locator('#inspectBoard').wait_for();safe('#modal');p.locator('#inspectBoard').click();safe('#resumeDecision');p.locator('#resumeDecision').click();p.locator('[data-choice="0"]').click();
  p.evaluate('passScreen()');p.locator('#inspectBoard').click();assert p.locator('#handPanel').evaluate('(e)=>getComputedStyle(e).visibility')=='hidden';safe('#resumeDecision');p.locator('#resumeDecision').click();p.locator('#passReady').click();
  p.evaluate('handState("browse")');p.wait_for_timeout(350);p.locator('#handTrack .card').last.click();p.wait_for_timeout(350);assert p.evaluate('landscapeHand')=='selected';safe('#actionPanel');capture('Actions');p.mouse.click(w-10,80);p.wait_for_timeout(350);assert p.evaluate('landscapeHand')=='closed';assert not err,err
  print('PASS',w,h,flush=True);ctx.close()
 b.close()
