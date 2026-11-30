"""Chromium smoke tests, offline. The multiplayer test substitutes an in-memory
PeerJS-compatible transport, exercising room/game protocol, not live WebRTC/ICE.
Run: python tests/browser_smoke.py (requires playwright and Chromium)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'standalone.html').read_text().replace('const invite=new URL(location.href)', 'window.__fixture={get engine(){return engine},publish};const invite=new URL(location.href)')
MOCK=r'''
class Emitter{constructor(){this.handlers={}}on(k,f){(this.handlers[k]??=[]).push(f)}emit(k,...a){for(const f of this.handlers[k]||[])f(...a)}}
const peers=new Map();let serial=0;
class Connection extends Emitter{constructor(){super();this.open=false}send(m){if(!this.open)throw Error('Closed');const other=this.other;queueMicrotask(()=>other.emit('data',structuredClone(m)))}close(){if(!this.open)return;this.open=false;this.other.open=false;this.emit('close');this.other.emit('close')}}
class FakePeer extends Emitter{constructor(id){super();this.id=id||'guest-'+(++serial);this.open=false;peers.set(this.id,this);queueMicrotask(()=>{this.open=true;this.emit('open',this.id)})}connect(id){const a=new Connection(),b=new Connection();a.other=b;b.other=a;queueMicrotask(()=>{const target=peers.get(id);if(!target){this.emit('error',{type:'peer-unavailable'});return}target.emit('connection',b);a.open=b.open=true;a.emit('open');b.emit('open')});return a}reconnect(){this.open=true}}
window.FakePeer=FakePeer;
'''
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1280,'height':900})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(HTML)
    page.locator('#local').click()
    page.locator('#localCount').select_option('2')
    page.locator('#seedInput').fill('123')
    page.locator('#start').click()
    page.locator('#privacyShow').click()
    assert page.locator('#tower .floor').count()==16
    assert page.locator('#hand .card').count()==5
    page.locator('#resolutionMode').select_option('instant')
    page.get_by_role('button',name='Piocher (109 cartes)').click()
    assert page.locator('#hand .card').count()==6
    page.locator('#hand .card').first.click()
    assert page.locator('#hand .card.selected').count()==1
    page.locator('#clearSelection').click()
    page.get_by_role('button',name='Terminer le tour').click()
    assert page.locator('#privacy').is_visible()
    page.locator('#privacyShow').click()
    assert page.locator('#hand .card').count()==6
    page.locator('#rulesBtn').click()
    assert page.locator('#modalBody .card').count()==43
    page.locator('#modalClose').click()
    assert not errors,errors
    print('PASS: local game, hand privacy, draw, pass, selection, 43-card catalogue')
    # Two distinct browser contexts within same document, each with its own UI/engine module.
    page.set_content('<iframe id="host" style="width:620px;height:950px"></iframe><iframe id="guest" style="width:620px;height:950px"></iframe>')
    page.evaluate("()=>{"+MOCK+"}")
    page.evaluate('html=>{for(const f of document.querySelectorAll("iframe"))f.srcdoc=html}',HTML.replace('<script type="module">','<script>window.Peer=parent.FakePeer;</script><script type="module">'))
    h=page.frame_locator('#host');g=page.frame_locator('#guest')
    h.locator('#name').fill('Hôte');g.locator('#name').fill('Invité');h.locator('#create').click()
    room=h.locator('#roomCode').inner_text();assert len(room)==8
    g.locator('#roomInput').fill(room);g.locator('#join').click();h.locator('#start').wait_for(state='visible');h.locator('#seedInput').fill('123')
    h.locator('#start').click();h.locator('#game').wait_for(state='visible');g.locator('#game').wait_for(state='visible')
    h.locator('#resolutionMode').select_option('instant');g.locator('#resolutionMode').select_option('instant')
    assert h.locator('#tower .floor').count()==16 and g.locator('#tower .floor').count()==16
    assert h.locator('#hand .card').count()+g.locator('#hand .card').count()==11
    hp=h.get_by_role('button',name='Piocher (109 cartes)');gp=g.get_by_role('button',name='Piocher (109 cartes)')
    current,other=(h,g) if hp.count() else (g,h)
    before=current.locator('#hand .card').count();current.get_by_role('button',name='Piocher (109 cartes)').click();current.get_by_role('button',name='Terminer le tour').wait_for();assert current.locator('#hand .card').count()==before+1
    current.get_by_role('button',name='Terminer le tour').click();other.get_by_role('button',name='Piocher (108 cartes)').wait_for();assert current.get_by_role('button',name='Piocher (108 cartes)').count()==0
    other.get_by_role('button',name='Piocher (108 cartes)').click();other.get_by_role('button',name='Terminer le tour').wait_for()
    # A non-active participant offers a gift and the active participant accepts.
    current.get_by_role('button',name='Proposer un échange').click();current.locator('#modalBody input[type=checkbox]').first.check();current.get_by_role('button',name='Envoyer la proposition').click();other.get_by_role('button',name='Accepter').wait_for();before=other.locator('#hand .card').count();other.get_by_role('button',name='Accepter').click();other.get_by_role('button',name='Terminer le tour').wait_for();assert other.locator('#hand .card').count()==before+1
    # Mixed presentation speeds: a manual recipient sees the offer before consent.
    other.locator('#resolutionMode').select_option('step')
    current.get_by_role('button',name='Proposer un échange').click();current.locator('#modalBody input[type=checkbox]').first.check();current.get_by_role('button',name='Envoyer la proposition').click()
    other.locator('#resolutionNext').wait_for(state='visible');assert other.get_by_role('button',name='Accepter').count()==0
    other.locator('#resolutionNext').click();other.get_by_role('button',name='Accepter').click();other.locator('#resolutionNext').wait_for(state='visible');other.locator('#resolutionSkip').click();other.get_by_role('button',name='Terminer le tour').wait_for()
    # Large history is split into bounded messages; instant clients reconstruct it.
    other.locator('#resolutionMode').select_option('instant')
    page.evaluate('''()=>{const {engine:g,publish}=document.querySelector('#host').contentWindow.__fixture;for(let i=0;i<350;i++)g.log('test','Long audit event '+i+' '+('x'.repeat(100)));publish()}''')
    g.locator('#log li').filter(has_text='Long audit event 349').wait_for(state='attached');assert g.locator('#log li').filter(has_text='Long audit event 0 ').count()==1
    assert not errors,errors
    print('PASS: mixed playback speeds, required consent after manual playback, chunked 350-event history')
    print('PASS: room creation, ID join, synchronized state, remote draw/pass, non-active private trade and consent (mock transport)')
    browser.close()
