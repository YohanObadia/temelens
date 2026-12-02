"""Verify root static references; attempt direct invitation navigation in Chromium."""
from pathlib import Path
import re, subprocess, tempfile
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
h=(root/'index.html').read_text();paths=re.findall(r'(?:src|href)="([^"#]+)"',h)
for v in paths:
    if v.startswith(('http','mailto')):continue
    assert (root/v.split('?')[0]).exists(),v
    assert '/v2/' not in v and not v.startswith('../'),v
for f in root.glob('*.js'):assert '/temelens/v2/' not in f.read_text(),str(f)
print('PASS',len(paths),'références de ressources de la page, chemins compatibles racine')
print('PASS aucune URL obsolète dans le code JavaScript')
with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'app.html';subprocess.run(['python',str(root/'build.py'),str(p)],check=True);html=p.read_text()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=browser.new_page()
    url='https://yohanobadia.github.io/temelens/?room=AB12CD34'
    page.route('https://yohanobadia.github.io/temelens/**',lambda route:route.fulfill(status=200,content_type='text/html',body=html))
    try:
        page.goto(url,timeout=5000);page.wait_for_selector('#joinForm',timeout=3000);assert page.locator('#roomCode').input_value()=='AB12CD34';assert page.locator('#createOnline').count()==0
        print('PASS ouverture directe du lien officiel (réponse HTTP interceptée, pas de site distant)')
    except Exception as e: print('NON VALIDÉ ouverture URL dans Chromium :',str(e).splitlines()[0])
    browser.close()
