"""Exercise animated and manual presentation independently of rules/transport."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import os,json
ROOT=Path(__file__).resolve().parents[1]
# Test-only fixture access. No debug hooks are shipped in the game.
HTML=(ROOT/'standalone.html').read_text().replace('const invite=new URL(location.href)', 'window.__fixture={get engine(){return engine},publish};const invite=new URL(location.href)')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':900},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(HTML)
    page.locator('#local').click();page.locator('#localCount').select_option('2');page.locator('#seedInput').fill('123');page.locator('#start').click();page.locator('#privacyShow').click()
    expect(page.locator('#resolutionMode')).to_have_value('animated')
    page.locator('#resolutionMode').select_option('instant');page.get_by_role('button',name='Piocher (109 cartes)').click()
    # Supply a known movement power, conserving physical cards. Turn and game unchanged.
    card=page.evaluate('''()=>{const {engine:g,publish}=window.__fixture;const p=g.p(g.s.active);const i=g.s.deck.findIndex(c=>c.startsWith('A01#'));if(i>=0)p.hand.push(g.s.deck.splice(i,1)[0]);else {const q=g.s.players.find(q=>q.hand.some(c=>c.startsWith('A01#')));p.hand.push(q.hand.splice(q.hand.findIndex(c=>c.startsWith('A01#')),1)[0])}publish();return p.hand.find(c=>c.startsWith('A01#'))}''')
    page.locator('#resolutionMode').select_option('step');page.locator(f'#hand [data-card="{card}"]').click();page.get_by_role('button',name='Jouer le pouvoir · Raccourci',exact=True).click()
    nxt=page.locator('#resolutionNext');expect(nxt).to_be_visible();expect(page.locator('#tower [data-floor="0"] .token')).to_have_count(2);expect(page.locator('#exportLog')).to_be_disabled()
    nxt.click();expect(page.locator('#resolutionCards .card-name')).to_have_text('Raccourci');expect(page.locator('#tower [data-floor="0"] .token')).to_have_count(2)
    nxt.click();expect(page.locator('#resolutionText')).to_contain_text('aucune affinité')
    nxt.click();expect(page.locator('#resolutionText')).to_contain_text('Avancez de 1 case')
    nxt.click();expect(page.locator('#tower [data-floor="1"] .token')).to_have_count(1);expect(nxt).to_be_hidden();expect(page.locator('#exportLog')).to_be_enabled()
    expect(page.locator('#log details').first).to_contain_text('terminée');expect(page.locator('#log details').first).to_contain_text('0 → 1')
    with page.expect_download() as download:
        page.locator('#exportLog').click()
    data=json.loads(Path(download.value.path()).read_text());assert data['format']=='TEMELENS-resolution-v1';assert any(e['kind']=='move' and e['data']['to']==1 for e in data['events']);assert all(e.get('data',{}).get('player')==page.evaluate('window.__fixture.engine.s.active') for e in data['events'] if e['kind']=='draw_detail')
    with page.expect_download() as download:
        page.locator('#exportPublic').click()
    public=json.loads(Path(download.value.path()).read_text());assert public['scope']=='public';assert not any(e['private'] or e['kind']=='draw_detail' for e in public['events'])
    # Now verify animated movement and card reveals on a second real power.
    card2=page.evaluate('''()=>{const {engine:g,publish}=window.__fixture;const p=g.p(g.s.active);const i=g.s.deck.findIndex(c=>c.startsWith('A01#'));if(i>=0)p.hand.push(g.s.deck.splice(i,1)[0]);else {const q=g.s.players.find(q=>q.hand.some(c=>c.startsWith('A01#')));if(q!==p)p.hand.push(q.hand.splice(q.hand.findIndex(c=>c.startsWith('A01#')),1)[0])}publish();return p.hand.find(c=>c.startsWith('A01#'))}''')
    page.locator('#resolutionMode').select_option('animated');page.locator(f'#hand [data-card="{card2}"]').click();page.get_by_role('button',name='Jouer le pouvoir · Raccourci',exact=True).click();expect(page.locator('#resolutionCards .card-name')).to_have_text('Raccourci');expect(page.locator('#resolutionSkip')).to_be_visible();expect(page.locator('#tower [data-floor="2"] .token')).to_have_count(1,timeout=5000);expect(page.locator('#resolutionSkip')).to_be_hidden(timeout=5000)
    page.locator('#resolutionMode').select_option('step');page.get_by_role('button',name='Terminer le tour').click();expect(page.locator('#privacy')).to_be_visible();page.locator('#privacyShow').click();expect(page.locator('#resolutionNext')).to_be_visible();expect(page.locator('#resolutionCards')).to_be_empty();page.locator('#resolutionSkip').click();expect(page.locator('#resolutionNext')).to_be_hidden();assert not errors,errors
    print('PASS: default animated, manual card/affinity/movement sequence, actual animated movement, grouped history, private export, skip and local handoff')
    browser.close()
