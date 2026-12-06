# Telemens V09 — intégration Web

Source : archive Python `Telemens_V09_Epopee_Agents(2).zip`, dossier `Telemens_Energy`, en particulier `experiment_energy.py`, `meta_campaign.py` et `README_V09.md`. Le catalogue actif est dérivé de la variante `full4` (60 pouvoirs et 75 créatures). `catalogue_v09.json` est l'export informatif du catalogue ; les règles exécutées sont dans `catalogue.js`, `variants.js`, `engine.js`, `experimental.js`, et `v09.js`.

## Jouer
- Découverte : ancien catalogue, 15 étages, sans compétences de créatures ; nouvelle négociation humain–robot disponible.
- Avancé : catalogue énergétique V09, compétences V08, 25 étages par défaut ; Exploration par défaut, Course sélectionnable. Le mode personnalisé permet également 30 étages et les variantes précédentes.
- Épopée : 25 × 2 ou 30 × 2, terrain répété à l'identique, altitude cumulée, aucun palier sécurisé. Une tour physique à l'écran avec I/II sur les pions et marqueurs. Le calcul des distances, des pièges, des scores, des reculs et de la victoire conserve l'altitude cumulée. Exploration, +2 premier sommet, fin de manche, mains égales. Les robots visent la victoire comme dans la campagne Python.

## Carte / seuils naturels / effets

| Carte | Minimum | Renforcé | Effet normal / renforcé |
|---|---:|---:|---|
| Éruption volcanique | 2 | 4 | Vol / vol et recul 3 |
| Tourbillon | 2 | 4 | Permutation 2 / 4 |
| Floraison | 2 | 4 | Pioche 2 / 3 |
| Cataclysme | 2 | 5 | Recul 2 / cible −3, autres −1, butin Feu si effectif |
| Tsunami | 3 | 5 | Permutation 4 / 10 |
| Renaissance | 2 | 5 | Espèce nouvelle dans un élément / deux éléments distincts |
| Point d’ancrage | 2 | 4 | +2 / +2 puis restauration au début du prochain tour |
| Architecture tellurique | 2 | 4 | 1 pouvoir Roche sacrifié pour +2 / jusqu'à 2 pour +4 |
| Transfert d’inertie | 3 | 5 | Réaction de fin de tour après dépassement : +2 sans dépasser / permutation illimitée |
| Vitesse lumière | 2 | 5 | +2 / trois pas unitaires, intercalables, un seul pouvoir comptabilisé |
| Éclair rebondissant | 2 | 4 | +2 / +3 et +1 par adversaire distinct croisé |

Confluence et Symbiose ne changent pas les seuils naturels et la déclaration d'un rare ne consomme pas Confluence. Marée et Impulsion s'appliquent aux nouveaux déplacements ordinaires ; pas de bonus sur chaque pas de Vitesse lumière renforcée. Les pas restants sont exposés dans le dock. Étincelle et Relais reconnaissent ce pouvoir. Les cartes de défense, le butin Feu mixte, la Résonance riche, la Traque de portée 25 et les compétences antérieures sont conservés.

## Agents et échanges
`v09.js` adapte les incitations Meta du Python au moteur et planificateur JS existants : conservation des ultimes, chasse en fonction de la main, valeur des compétences complémentaires, anticipation d'un alignement de terrain, évaluation des neutralisations, surcharge, économie et déplacements. Le planificateur déterministe existant explore jusqu'à cinq actions ; les transitions nouvelles sont ajoutées pour les déplacements déterministes. Il ne consulte pas l'ordre des futures pioches ou les identités des cartes cachées adverses pour prendre ses décisions. Renaissance est une exception de règle : les espèces effectivement disponibles sont révélées pour le choix autorisé, comme le moteur Python inspecte les espèces accessibles.

`botNegotiation()` permet maintenant au robot de proposer une de ses propres cartes à un humain. Celui-ci peut refuser ou proposer une carte de sa propre main ; le robot évalue seulement cette contre-proposition, puis l'humain confirme si le robot l'accepte. Le robot ne choisit pas sa proposition à partir des identités cachées de la main humaine. Une sollicitation maximale au début d'un tour robot ; les échanges inter-robots restent autorisés. Ce flux d'interface n'existe pas dans la simulation Python exclusivement robot.

## Compatibilité et tests
- Le protocole réseau V09 est distinct de V08 : mettre à jour tous les clients avant de recréer une salle. Les sauvegardes locales V08 gardent leur catalogue historique.
- Les tests Python fournis (10) ont été rejoués avec succès.
- `node v09-tests.cjs` : neuf tests ciblés, huit parties automatiques (Épopée 60 et 50, Avancé, Découverte) terminées avec conservation des cartes vérifiée après chaque action.
- `python v09-browser-tests.py` : Chromium 780×360 et 1366×768, sélection Épopée, terrain physique, Vitesse lumière en trois pas, refus d'échange humain–robot. `python nav-browser-tests.py` : quatre tailles de navigateur. Les six suites JS V08 historiques passent également.
- Pas de parité bit à bit Python/JS V09 : générateurs aléatoires, heuristiques, planification et décisions humaines différents. La campagne Python de 729 parties n'a pas été reproduite dans le navigateur ; les tests de fumée ne démontrent pas l'équilibre statistique. Le réseau P2P réel et Safari/téléphones physiques ne sont pas validés. Les effets et textes nouveaux ont été intégrés au dictionnaire FR/EN existant ; pas d'audit linguistique exhaustif.


## Correctif V09.1 — sacrifices et espace des collections
- Nouvelles parties Avancé et Épopée : E2a au lieu de E2b, sacrifice d'une **autre créature de n'importe quel élément en main** pour les espèces spéciales. Découverte et préréglages historiques inchangés ; le mode personnalisé permet toujours de sélectionner E2b. L'éveil d'une créature neutralisée conserve son coût propre.
- Le panneau d'action indique le coût ou le blocage directement, hors de la section Détails. Les actions légales continuent de préciser la créature sacrifiée.
- Greffe interéléments devient redondante sous E2a : son texte le signale, et les agents ne la valorisent plus comme avantage de sacrifice ou combo spécifique. Aucun nouveau bonus de Greffe n'a été inventé.
- Main repliée : 38 px visibles (mobile paysage) et 62 px (desktop) avant rotation des cartes ; boutons du dock compacts, médaillons réduits, états du tour en bas à droite. Les vingt emplacements restent visibles dans les configurations testées. Cliquer sur un élément de collection révèle ses compétences et les détails ; cliquer sur un joueur replie la main.
- Cache et protocole P2P : 09-energy2 ; mettre à jour tous les clients avant de recréer une salle.
- Tests : `compact-tests.py` (Chromium, 667×320, 780×360, 932×430, 1366×768 ; six joueurs, vingt emplacements visibles sans défilement, sacrifice Corallin Eau → Pyrocorne Feu, message de blocage), six suites JS historiques réussies dont 100 parties historiques et 14 scénarios de parité historiques. Les neuf tests ciblés V09 passent ; cinq parties automatiques Épopée 60 avec E2a se terminent avant expiration du délai de la suite. Les trois autres parties de cette suite n'ont pas été validées lors de ce passage. Le module Python source n'a pas été modifié et aucune nouvelle campagne d'équilibrage n'a été exécutée. Safari et le P2P réel restent non testés.
