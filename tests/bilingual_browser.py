"""Check language switching, explicit card controls and bilingual multiplayer."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import os
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'standalone.html').read_text().replace('const invite=new URL(location.href)', 'window.__fixture={get engine(){return engine},publish};const invite=new URL(location.href)')
MOCK=(ROOT/'tests/browser_smoke.py').read_text().split("MOCK=r'''",1)[1].split("'''",1)[0]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1400,'height':1000});errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(HTML)
    page.locator('#language').select_option('en');expect(page.locator('#create')).to_have_text('Create online room');expect(page.locator('#local')).to_have_text('Local play (2–6 players)')
    page.locator('#rulesBtn').click();expect(page.locator('#modalBody .card')).to_have_count(43);expect(page.locator('#modalBody .card-name').filter(has_text='Shortcut')).to_have_count(1);expect(page.locator('#modalBody .card-desc').filter(has_text='Move up 3 floors.')).to_have_count(1);page.locator('#modalClose').click()
    page.locator('#local').click();page.locator('#localCount').select_option('2');page.locator('#seedInput').fill('123');page.locator('#start').click();page.locator('#privacyShow').click();page.locator('#resolutionMode').select_option('instant');page.get_by_role('button',name='Draw (109 cards)').click()
    cards=page.evaluate('''()=>{const {engine:g,publish}=window.__fixture,p=g.p(g.s.active),ids=['A01','A20','FE-01','FE-02','FE-03'];const out={};for(const id of ids){let c=p.hand.find(c=>c.startsWith(id+'#'));if(!c){let pool=[g.s.deck,...g.s.players.filter(q=>q!==p).map(q=>q.hand)].find(a=>a.some(c=>c.startsWith(id+'#')));c=pool.splice(pool.findIndex(c=>c.startsWith(id+'#')),1)[0];p.hand.push(c)}out[id]=c}g.invariants();publish();return out}''')
    def click(id):page.locator(f'#hand [data-card="{cards[id]}"]').click()
    click('A20');expect(page.get_by_role('button',name='Play power',exact=True)).to_be_disabled();expect(page.locator('.play-blocked')).to_contain_text('Insufficient affinity: 0/3')
    page.locator('#clearSelection').click();click('A01');expect(page.get_by_role('button',name='Play power · Shortcut',exact=True)).to_be_enabled();page.get_by_role('button',name='Play power · Shortcut',exact=True).click();expect(page.locator('#log details').first).to_contain_text('Move up 1 floor');expect(page.locator('#tower [data-floor="1"] .token')).to_have_count(1)
    click('FE-01');click('FE-02');expect(page.locator('.play-preview')).to_contain_text('+2 floor(s)');page.get_by_role('button',name='Collect (+2 floors)',exact=True).click();expect(page.locator('#tower [data-floor="3"] .token')).to_have_count(1)
    click('FE-03');expect(page.get_by_role('button',name='Collect (+2 floors)',exact=True)).to_be_enabled();page.locator('#language').select_option('fr');expect(page.get_by_role('button',name='Collectionner (+2 cases)',exact=True)).to_be_enabled();expect(page.locator('#log details').first).to_contain_text('collectionne');page.get_by_role('button',name='Collectionner (+2 cases)',exact=True).click();expect(page.locator('#tower [data-floor="5"] .token')).to_have_count(1)
    expect(page.locator('#controlArea .end-turn button')).to_have_text('Terminer le tour')
    print('PASS: language switching, English catalogue, blocked power, legal power, grouped creature collection and progression preview, French history')
    page.set_content('<iframe id="host" style="width:620px;height:950px"></iframe><iframe id="guest" style="width:620px;height:950px"></iframe>');page.evaluate('()=>{'+MOCK+'}');page.evaluate('html=>{for(const f of document.querySelectorAll("iframe"))f.srcdoc=html}',HTML.replace('<script type="module">','<script>window.Peer=parent.FakePeer;</script><script type="module">'))
    h=page.frame_locator('#host');g=page.frame_locator('#guest');h.locator('#language').select_option('fr');g.locator('#language').select_option('en');h.locator('#name').fill('Alice');g.locator('#name').fill('Bob');h.locator('#create').click();g.locator('#roomInput').fill(h.locator('#roomCode').inner_text());g.locator('#join').click();h.locator('#seedInput').fill('123');expect(h.locator('#start')).to_be_enabled();h.locator('#start').click();g.locator('#game').wait_for(state='visible');h.locator('#resolutionMode').select_option('instant');g.locator('#resolutionMode').select_option('instant');
    hp=h.get_by_role('button',name='Piocher (109 cartes)');gp=g.get_by_role('button',name='Draw (109 cards)');(hp if hp.count() else gp).click();expect(h.locator('#log details').first).to_contain_text('pioche 1 carte');expect(g.locator('#log details').first).to_contain_text('draws 1 card');expect(h.locator('#language')).to_have_value('fr');expect(g.locator('#language')).to_have_value('en');assert not errors,errors
    print('PASS: FR host / EN guest share game state and independently translated event streams (mock transport)')
    browser.close()
