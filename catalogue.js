export const ELEMENTS=['feu','eau','nature','roche','foudre'];
export const ELEMENT_INFO={feu:{name:'Feu',color:'#e35c47'},eau:{name:'Eau',color:'#398bd2'},nature:{name:'Nature',color:'#55a668'},roche:{name:'Roche',color:'#ad8964'},foudre:{name:'Foudre',color:'#e1b83f'},neutre:{name:'Neutre',color:'#9a93b0'}};
const monsters=[['FE','feu','Flamio','Brazy','Pyrocorne','Drakou'],['EA','eau','Bublo','Aquino','Nautilo','Leviak'],['NA','nature','Poussy','Floriko','Moussor','Sylvar'],['RO','roche','Caillou','Rocobec','Granito','Titanroc'],['FO','foudre','Zippy','Voltino','Fulgar','Tonnerox']].flatMap(([prefix,element,...names])=>names.map((name,i)=>({id:`${prefix}-0${i+1}`,name,element,copies:[3,3,4,2][i],strength:[1,1,2,3][i],type:'monster',description:'Ajoutez ce monstre à votre collection (une seule fois par identité). Il donne +1 affinité et peut participer aux duels sur une case de son élément.'})));
const move=delta=>({op:'move',delta}),draw=count=>({op:'draw',count});
// id, name, element, copies in V1.1, timing, affinity, bonus affinity, base, enhanced, text, bonus text
const rows=[
['A01','Raccourci',null,2,'action',0,null,move(1),null,'Avancez de 1 case.'],
['A02','Bouclier',null,2,'reaction',0,null,{op:'cancel_for_target'},null,'Annulez un effet hostile qui vous cible.'],
['A03','Pickpocket',null,1,'action',0,null,{op:'steal_random'},null,'Volez une carte au hasard à un autre joueur.'],
['A04','Trappe',null,2,'trap',0,null,move(-1),null,'À son arrivée sur cette case, faites reculer un autre joueur de 1 case.'],
['A05','Filet',null,2,'trap',0,null,{op:'steal_random'},null,'À son arrivée sur cette case, volez une carte au hasard à un autre joueur.'],
['A06','Désamorçage',null,1,'action',0,null,{op:'discard_trap'},null,'Défaussez le piège d’un autre joueur.'],
['A07','Marché forcé',null,1,'action',0,null,{op:'exchange_chosen_for_random'},null,'Donnez une carte de votre choix à un autre joueur et prenez-lui une carte au hasard.'],
['A08','Duel à enjeu',null,1,'action',0,null,{op:'forced_duel'},null,'Forcez un duel entre deux joueurs sur la même case élémentaire. Le perdant défausse son monstre de duel.'],
['A09','Boule de feu','feu',1,'action',0,2,move(-1),move(-2),'Faites reculer un autre joueur de 1 case.','Faites-le reculer de 2 cases.'],
['A10','Vague','eau',1,'action',0,2,{op:'move',delta_choices:[-1,1]},{op:'move',delta_choices:[-2,2]},'Déplacez un autre joueur de 1 case, dans le sens choisi.','Déplacez-le de 2 cases dans le sens choisi.'],
['A11','Passage aquatique','eau',1,'action',0,2,move(1),{op:'next_element_tile',element:'eau',max_distance:3},'Avancez de 1 case.','Rejoignez la prochaine case Eau dans les 3 cases devant vous.'],
['A12','Cueillette','nature',2,'action',0,2,draw(1),draw(2),'Piochez 1 carte.','Piochez 2 cartes.'],
['A13','Récupération','nature',1,'action',0,2,draw(1),{op:'recover_discard_monster'},'Piochez 1 carte.','Récupérez un monstre de votre choix dans la défausse.'],
['A14','Rempart','roche',2,'reaction',0,2,{op:'reduce_recoil',amount:1},{op:'reduce_recoil',amount:2},'Réduisez de 1 case un recul qui vous cible.','Réduisez ce recul de 2 cases.'],
['A15','Élan électrique','foudre',2,'action',0,2,move(1),move(2),'Avancez de 1 case.','Avancez de 2 cases.'],
['A16','Brasier','feu',1,'action',3,null,{op:'neutralize'},null,'Neutralisez un monstre actif de la collection d’un autre joueur.'],
['A17','Tourbillon','eau',1,'action',2,null,{op:'swap_positions'},null,'Échangez votre position avec celle d’un autre joueur.'],
['A18','Floraison','nature',1,'action',2,null,draw(3),null,'Piochez 3 cartes.'],
['A19','Forteresse','roche',1,'reaction',2,null,{op:'cancel_for_target_then_draw'},null,'Annulez un effet hostile visant n’importe quel joueur, puis piochez 1 carte.'],
['A20','Supercharge','foudre',1,'action',3,null,move(3),null,'Avancez de 3 cases.'],
['A21','Éruption volcanique','feu',1,'action',4,null,{op:'sequence'},null,'Volez une carte au hasard à un autre joueur (si possible), puis faites-le reculer de 3 cases.'],
['A22','Inversion totale',null,1,'action',0,null,{op:'swap_hands'},null,'Échangez les mains de deux joueurs de votre choix.'],
['A23','Coalition',null,1,'action',0,null,{op:'move',delta:-3},null,'Avec l’accord d’un allié qui défausse une carte de son choix, faites reculer un troisième joueur de 3 cases.']];
const powers=rows.map(([id,name,element,copies,timing,min_affinity,bonus_affinity,base,enhanced,description,bonusDescription])=>({id,name,element,copies,timing,min_affinity,bonus_affinity,base,enhanced,description,bonusDescription,type:'action'}));
export const DEFINITIONS=[...monsters,...powers];
export const DEFS=Object.fromEntries(DEFINITIONS.map(d=>[d.id,d]));
export const def=c=>DEFS[c?.split('#')[0]];
export const cardName=c=>def(c)?.name||'Carte';
export function makeDeck(multiplier=2){return DEFINITIONS.flatMap(d=>Array.from({length:d.copies*(d.type==='action'?multiplier:1)},(_,i)=>`${d.id}#${String(i+1).padStart(2,'0')}`));}
