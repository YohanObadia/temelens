"""Generate fixed-state differential scenarios using the actual Python V0.7 Roche engine.
Usage: python parity-fixtures.py /path/to/Telemens_Roche
No shared RNG is assumed: the full ordered decks and hands are transferred.
"""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[1]).resolve()))
from evolution import EvolutionGame,BASE,STYLES,replace
from test_evolution import EvolutionTests
helper=EvolutionTests(); rows=[]
def case(name,config=None,col=(),positions=(4,0),hand=(),actions=(),settle=True,elan=False,others=None):
    cfg=config or {}; py=dict(cfg); balance=[]
    if py.pop('force',False):balance.append('E1')
    if py.pop('rarity',False):balance.append('E4')
    pose=py.pop('pose','E0')
    if pose!='E0':balance.append(pose)
    py['balance']='+'.join(balance) or 'E0'
    g=EvolutionGame(len(positions),replace(BASE,**py),[STYLES[0]]*len(positions),912,True)
    g.active=0;g.turn=2;g.round=2;g.startpos=positions[0]
    for i,p in enumerate(g.ps):helper.clear(g,i);p.pos=p.record=positions[i]
    helper.board(g,0,col)
    for m in hand:helper.give(g,0,m)
    for i,ms in (others or {}).items():helper.board(g,i,ms)
    g.turn_before=g.ps[0].stat.copy()
    for i in range(len(positions)):g.refresh_skills(i)
    g.elan_ready[0]=elan
    state=dict(tiles=g.tiles,deck=g.deck[:],monsters=[a[:] for a in g.md],pd=g.pd[:],md=g.dd[:],pending=g.pending[:],players=[dict(pos=p.pos,record=p.record,hand=p.hand[:],col=sorted(p.col),locked=sorted(p.locked),enchants=g.enchants[i],elanReady=g.elan_ready[i]) for i,p in enumerate(g.ps)])
    for a in actions:
        if a[0]=='move':g.move(a[1],a[2],'power',a[3])
        elif a[0]=='collect':g.collect(0,a[1])
        elif a[0]=='silence':g.used_elements.add(a[1])
        elif a[0]=='lock':g.ps[a[1]].locked.add(a[2]);g.refresh_skills(a[1])
        elif a[0]=='unlock':g.ps[a[1]].locked.remove(a[2]);g.refresh_skills(a[1])
    if settle:g.settle_rewards(0)
    g.conserve()
    expected=dict(positions=[p.pos for p in g.ps],hands=[sorted(p.hand) for p in g.ps] if not settle else [sorted(g.ps[0].hand)],collections=[sorted(p.col) for p in g.ps],skills=[sorted(s[0] for s in g.skills(i)) for i in range(len(g.ps))],rewards=g.ps[0].stat['explore_turns'])
    rows.append(dict(name=name,config=cfg,state=state,actions=actions,settle=settle,expected=expected))
case('D2 double ascension',{'ascent':'D2'},actions=[['move',0,1,0],['move',0,2,0]])
case('D2 aller-retour puis chute',{'ascent':'D2'},actions=[['move',0,2,0],['move',0,-2,0],['move',0,2,0],['move',0,-3,0]])
case('D3 retour à altitude initiale',{'ascent':'D3'},actions=[['move',0,2,0],['move',0,-2,0]])
case('D3 mouvement imposé',{'ascent':'D3'},actions=[['move',0,2,1]])
case('C1 talent automatique',{'talents':'C1'},col=[4,6],actions=[['move',0,2,0]])
case('C2 enchantement acquis',{'talents':'C2'},col=[4,5,6],actions=[['move',0,2,0]])
case('C3 identité et neutralisation',{'talents':'C3'},col=[4,5,6],actions=[['lock',0,4],['move',0,2,0]])
case('C3 silence',{'talents':'C3','silence':True},col=[4,5],actions=[['silence',1],['move',0,2,0]])
case('C3 Fulgar avant D3',{'talents':'C3','ascent':'D3'},col=[16,17,18],actions=[['move',0,1,0]])
case('E2b pose avec sacrifice',{'talents':'C3','pose':'E2b'},col=[4,5],hand=[6,4],actions=[['collect',6,4]])
case('Élan +2 et récompense D3',{'talents':'C3','ascent':'D3','rock_elan':'move','rock_elan_steps':2},col=[12,13],elan=True)
case('Élan consommé par une attaque',{'talents':'C3','rock_elan':'move','rock_elan_steps':2},col=[12,13],elan=True,actions=[['move',0,-1,1]])
case('Gardien tiers, deux créatures',{'talents':'C3','rock_ally':True,'rock_ally_host':14,'rock_ally_threshold':2,'rock_ally_wide':True},positions=[8,4,5],others={2:[12,14]},actions=[['move',1,-2,0],['move',1,-2,0]],settle=False)
case('Reconstruction du sacrifice',{'talents':'C3','pose':'E2b','rock_rebuild':'recover'},col=[12,13],hand=[14,12],actions=[['collect',14,12]])
Path(__file__).with_name('parity-fixtures.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print(len(rows),'scénarios exportés depuis Python')
