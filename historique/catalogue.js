// TEMELENS V2 · Catalogue V0.6. IDs identiques au simulateur Python.
const ELEMENTS=['Feu','Eau','Nature','Roche','Foudre'];
const COLORS=['#e96b52','#4ca8db','#83bf78','#d2aa70','#b19aef'];
const DARK=['#6c2c26','#174a70','#28553e','#615035','#493477'];
const MONSTERS=[['Flamio','Brazy','Pyrocorne','Drakou'],['Bublo','Aquino','Nautilo','Leviak'],['Poussy','Floriko','Moussor','Sylvar'],['Caillou','Rocobec','Granito','Titanroc'],['Zippy','Voltino','Fulgar','Tonnerox']].flat();
const DESCRIPTIONS=['Renard de feu','Salamandre ardente','Bélier volcanique','Dragon de lave','Poisson-bulle','Loutre aquatique','Tortue marine','Dragon des océans','Pousse animée','Renard végétal','Créature de mousse','Gardien de la forêt','Galet vivant','Oiseau de pierre','Golem de granit','Colosse minéral','Souris électrique','Lièvre électrique','Rapace de foudre','Dragon des orages'];
const [FIRE,STEAL,BURN,ERUP,WAVE,PASS,SWAP,INVERT,DRAW,RECOVER,BLOOM,MARKET,COAL,WALL,FORT,SHIELD,TRAP,DISARM,DASH,SUPER,SHORT,DUEL,NET]=Array.from({length:23},(_,i)=>20+i);
// name, element, copies, threshold, timing, base, enhanced, alternate threshold
const POWER_ROWS=[
 ['Combustion',0,3,2,'action','Fais reculer un adversaire de 1.','Recul de 2. Si réussi : pioche 1 ou chasse Feu. Résonance possible.'],
 ['Pickpocket',0,4,2,'action','Vole 1 carte au hasard.','Regarde 2 cartes au hasard et garde-en 1.'],
 ['Brasier',0,3,3,'action','Fais reculer un adversaire de 1.','Neutralise 1 monstre adverse. Si réussi : chasse Feu.',[0,2,1,1]],
 ['Éruption volcanique',0,2,4,'action','Vole 1 carte au hasard.','Vole 1 carte et fais reculer de 3.'],
 ['Vague',1,3,2,'action','Déplace un adversaire de +1 ou −1.','Déplace de +2 ou −2. Vole 1 carte s’il arrive sur ta case.'],
 ['Passage aquatique',1,4,2,'action','Avance de 1.','Rejoins la prochaine case Eau à 3 étages max, sinon +1.'],
 ['Tourbillon',1,2,3,'action','Échange ta place avec un joueur à 2 étages max.','Échange ta place avec un joueur à 4 étages max.'],
 ['Confluence',1,3,2,'action','+1 affinité au prochain pouvoir d’action non Eau ce tour.','Même bonus, sans consommer le pouvoir normal.',[1,1,2,1]],
 ['Cueillette',2,3,2,'action','Pioche 1 pouvoir.','Pioche 2 pouvoirs.'],
 ['Récupération',2,3,2,'action','Pioche 1 pouvoir.','Récupère un monstre défaussé au choix ou pioche 1.'],
 ['Floraison',2,2,3,'action','Pioche 2 pouvoirs.','Pioche 3 pouvoirs.'],
 ['Transmutation',2,2,2,'action','Sacrifie 1 monstre en main : pioche 1 pouvoir.','Sacrifie 1 monstre : chasse dans un élément au choix.',[2,1,3,1]],
 ['Coalition',2,2,2,'action','Fais reculer de 1. Un allié peut sacrifier 1 pouvoir : −1 en plus.','Recul de 2, avec le même renfort possible.'],
 ['Rempart',3,3,2,'reaction','Bloque 1 étage de recul.','Bloque 2. Pioche 1 si recul évité, 2 si deux étages adverses bloqués. Résonance : 3 cartes et +1.'],
 ['Forteresse',3,2,2,'reaction','Annule une neutralisation qui te cible.','Annule et pioche 1 pouvoir.'],
 ['Bouclier',3,3,2,'reaction','Annule un effet hostile qui te cible.','Peut aussi protéger un autre joueur.'],
 ['Trappe',3,2,2,'trap','Piège : recul de 1.','Piège : recul de 2. Résonance possible sur soi.',[3,1,0,1]],
 ['Purification',3,2,2,'action','Détruis un piège adverse ou réveille un monstre à toi.','Même effet, puis pioche 1 si réussi.'],
 ['Élan électrique',4,3,2,'action','Avance de 1.','Avance de 2.'],
 ['Supercharge',4,2,3,'action','Avance de 1.','Avance de 3.'],
 ['Raccourci',4,3,2,'action','Avance de 1.','Avance de 1 ; pioche 1 si tu arrives sur Foudre.'],
 ['Défi ouvert',4,2,3,'action','Duel à 2 étages max, élément de ton choix parmi tes monstres en main. Le perdant défausse son monstre.','Portée 3. Le gagnant avance de 1 et le perdant recule de 1.',[4,2,3,1]],
 ['Filet',4,2,2,'trap','Piège : vole 1 carte.','Regarde 2 cartes au hasard et garde-en 1.']
];
const CARDS=[...MONSTERS.map((name,id)=>({id,name,e:Math.floor(id/4),copies:[3,3,4,2][id%4],strength:[1,1,2,3][id%4],timing:'monster',description:DESCRIPTIONS[id]})),...POWER_ROWS.map(([name,e,copies,threshold,timing,base,enhanced,hybrid],i)=>({id:i+20,name,e,copies,threshold,timing,base,enhanced,hybrid}))];
const PROGRESSION=[0,1,2,3];
const ICONS=[`<path d="M50 10C65 31 48 36 70 52c11 9 10 29-8 38C34 105 13 83 21 62c4-12 15-15 17-28 7 9 8 15 8 20 12-15 4-29 4-44Z"/><path d="M51 53c13 17 20 24 6 35-12 8-24-2-19-14 3-7 9-11 13-21Z" fill="#fff1bb" stroke="none"/>`,`<path d="M14 64C24 39 44 31 63 44c-20-2-25 16-10 23 10 5 24-1 35-11-3 23-19 35-38 35C25 91 14 79 14 64Z"/><path d="M21 39c15-21 39-27 56-10" fill="none" stroke-width="6" stroke-linecap="round"/>`,`<path d="M19 80C3 44 33 12 86 13c-1 50-23 80-62 70L15 91"/><path d="M21 84 68 35M38 66l-3-19M49 55l20 1" stroke="#e9f4d0" stroke-width="4" fill="none"/>`,`<path d="M50 11 83 25v29c0 21-15 33-33 42C32 87 17 75 17 54V25Z"/><path d="M50 22 70 32v22c0 14-7 24-20 32-13-8-20-18-20-32V32Z" fill="none" stroke="#fff0c4" stroke-width="3"/><path d="M35 51h30M35 62h30M49 41v10M50 62v12" stroke="#fff0c4" fill="none" stroke-width="3"/>`,`<path d="M58 6 18 58h30L39 94 85 40H55Z"/><path d="M48 53 60 41" stroke="#fff4b1" stroke-width="4" stroke-linecap="round"/>`];
function emblem(e,cls=''){return `<svg class="${cls}" viewBox="0 0 100 100" aria-hidden="true"><g fill="currentColor" stroke="currentColor" stroke-linejoin="round">${ICONS[e]}</g></svg>`}
