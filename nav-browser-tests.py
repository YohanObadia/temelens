from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile,subprocess
root=Path(__file__).resolve().parent
shim=(root/'browser-tests.py').read_text().split('TEST_SHIM=r"""',1)[1].split('"""',1)[0]
with tempfile.TemporaryDirectory() as d:
 out=Path(d)/'app.html';subprocess.run(['python',str(root/'build.py'),str(out)],check=True);HTML=out.read_text().replace('<body>','<body>'+shim,1)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for w,h in [(667,320),(780,360),(932,430),(1366,768)]:
  ctx=b.new_context(viewport={'width':w,'height':h},has_touch=w<1000,is_mobile=w<1000,device_scale_factor=1);p=ctx.new_page();p.set_default_timeout(5000);err=[];p.on('pageerror',lambda e:err.append(str(e)));p.set_content(HTML,wait_until='load')
  p.locator('#mobileMenu').click();assert p.locator('#topMenuPanel').is_visible();p.locator('#topMenuPanel [data-language=en]').click();assert p.locator('html').get_attribute('lang')=='en';p.locator('#topMenuPanel [data-language=fr]').click();p.keyboard.press('Escape');assert not p.locator('#topMenuPanel').is_visible()
  p.locator('#localGame').click();p.locator('#numPlayers').select_option('2');p.locator('#startGame').click();p.locator('.opening-floor').wait_for();p.locator('#inspectBoard').click();p.wait_for_timeout(200)
  def bounds(s):return p.locator(s).bounding_box()
  head=bounds('.top');tower=bounds('.tower-panel');btn=[bounds('#'+id) for id in ('rulesBtn','journalToggle','mobileMenu')]
  for x in btn:
   assert x['y']>=head['y'] and x['y']+x['height']<=head['y']+head['height']+0.1,(w,head,x)
   assert abs(x['height']-40)<.1,(w,x)
   if w<1000:assert abs(x['width']-44)<.1,(w,x)
  assert all(abs(x['y']-btn[0]['y'])<.1 for x in btn)
  p.locator('#mobileMenu').click();panel=bounds('#topMenuPanel');assert panel['x']>=0 and panel['x']+panel['width']<=tower['x']+1,(w,panel,tower);assert panel['y']+panel['height']<=h+1
  assert bounds('.top')==head and bounds('.tower-panel')==tower
  if w==780:p.screenshot(path='/mnt/data/Telemens_Navigation_Menu.png',animations='disabled')
  p.locator('#topMenuPanel [data-language=en]').click();assert p.locator('#rulesBtn').get_attribute('aria-label')=='Game guide',p.locator('#rulesBtn').get_attribute('aria-label');assert bounds('.top')==head
  p.locator('#topMenuPanel [data-language=fr]').click();p.mouse.click(w-12,100);assert not p.locator('#topMenuPanel').is_visible()
  if w==780:p.screenshot(path='/mnt/data/Telemens_Navigation_Mobile.png',animations='disabled')
  p.locator('#rulesBtn').click();assert p.locator('#guidePanel').is_visible();p.locator('#closeGuide').click();p.locator('#journalToggle').click();assert p.locator('#landDrawer').is_visible();p.locator('#closeDrawer').click();p.locator('#resumeDecision').click();p.locator('.choice-option').filter(has_text='Garder tous').click();p.wait_for_function('!busy');p.locator('#mobileMenu').click();p.locator('#catalogueBtn').click();assert not p.locator('#topMenuPanel').is_visible();p.locator('#closeCat').click();p.locator('#mobileMenu').click();p.locator('#saveBtn').click();assert not p.locator('#topMenuPanel').is_visible();p.locator('#closeSave').click();assert not err,err
  print('PASS',w,h,flush=True);ctx.close()
 b.close()
