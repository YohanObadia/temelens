# TEMELENS V2 — Découverte, Avancé et Personnalisé (V0.7-web-modes)

Prototype destiné au playtesting d'un futur jeu physique, pas à une compétition en ligne sécurisée. Version de moteur `V0.7-web-modes`, protocole P2P 5. Le dossier `v2/` est autonome pour le jeu ; le lien V1 et le favicon référencent le dépôt existant. Aucun fichier V1 n'est modifié.

## Installation

Extraire l'archive à la racine du dépôt GitHub existant, accepter le remplacement des fichiers de `v2/` uniquement. Toutes les illustrations de la V2 sont incluses. Aucun npm, serveur applicatif ni compilation obligatoire. GitHub Pages sert `v2/index.html`. Les joueurs doivent actualiser la page et ouvrir une nouvelle salle (protocole 5, différent des anciennes versions). L'hôte doit rester connecté ; le service externe PeerJS doit être disponible. Pour une page locale unique : `python v2/build.py Temelens.html`. Le multijoueur et le presse-papier sont à utiliser de préférence depuis l'URL HTTPS de GitHub Pages.

```
git add v2/
git commit -m "Add Discovery Advanced and Custom playtest modes"
git push origin main
```

## Utilisation

Nouvelle partie : 2 à 6 joueurs, humains et robots, profils individuels ou aléatoires, graine facultative, tour de 10/15/20/25 étages, deux niveaux de robots. Même configuration dans le salon P2P avant le départ. Sélectionner un preset puis modifier librement les options avant le lancement. Les règles ne changent plus pendant la partie.

### Trois modes

- **Découverte (défaut)** : 15 étages, D3, B, C0, E0, pouvoirs hybrides et Résonance désactivés. Les pouvoirs conservent leurs effets monoélémentaires normaux et renforcés. La progression, l’ancrage, les bonus de collection, les affinités, le terrain, les échanges, duels, pièges, réactions, neutralisations et éveils restent actifs. Difficulté simple proposée par défaut, modifiable.
- **Avancé** : 25 étages, D3, B, C3, E2b, hybride et Résonance actifs ; R8-wide (`candidate_roche.json`) : Élan +2, Granito/Gardien seuil 3 et élargi, Titanroc/Reconstruction seuil 3. Force, rareté et restriction inchangées/désactivées. Interception et pouvoirs Roche actifs expérimentaux désactivés. Difficulté avancée proposée par défaut, modifiable. 5 cases de chaque élément + départ neutre, même distribution de cartes.
- **Personnalisé** : options complètes dont hauteur 10/15/20/25, anciens presets, Gardien seuil 2/3/4, et options ci-dessous. Modifier un paramètre mécanique convertit un mode fixe en personnalisé ; le bouton dédié conserve ses valeurs. Réglages figés au départ et envoyés par l’hôte. Le JSON copié inclut `config.mode`, `config.preset` et les paramètres effectifs.

La précédente V2 intégrale est accessible à `v2/historique/` via le lien V2 historique (sauvegarde séparée et protocole P2P 4). Le nouveau moteur conserve aussi le preset V2 stable dans Personnalisé. La V1 n’est pas modifiée.

### Presets expérimentaux (mode Personnalisé)

- V2 stable : A0/C0, distribution historique, aucun coût, aucun nouveau pouvoir ou compétence. Règles historiques, mais les robots et l'interface sont mis à jour.
- D2, D3, distribution B, C1, C2, C3 seuls ; sacrifice E2b ; rareté E4.
- V0.7 finaliste Python : D3 + B + C3 + E2b, restriction désactivée, force et rareté originales.
- Roche (ancien preset, seuil 2) : finaliste V0.7 + Élan +2, Gardien sur Granito dès 2 actives (neutralisation incluse), Reconstruction sur Titanroc dès 3 actives. Ce preset correspond à la précédente version web, pas à R8-wide.
- Roche laboratoire : même preset + usages actifs et interception expérimentaux. Ces deux mécaniques n'ont pas été simulées en Python. Elles sont indépendantes.

### Options techniques

| Champ | Valeurs |
|---|---|
| `height` | 10, 15, 20, 25 |
| `mode`, `preset` | mode de jeu et preset expérimental |
| `hybrid`, `resonance` | false/true |
| `collection_bonus` | bonus de pioche 3e/4e, progression/ancrage inchangés |
| `trade`, `duels`, `traps` | false/true |
| `ascent` | A0 record, D2 chaque ascension réelle, D3 progression nette |
| `opening` | false/true : B facultative, un pouvoir supplémentaire convertible |
| `talents` | C0/C1/C2/C3, exclusifs |
| `enchant_threshold` | 3, 4 (C2) |
| `silence` | D1 false/true, pour compétences C3 marquées uniquement |
| `force` | E1 false/true : forces 3/2/1/1 |
| `pose` | E0, E2a sacrifice en main libre, E2b même élément, E3 remplacement, E5 une créature active préalable |
| `rarity` | E4 false/true : 5/3/3/1 copies |
| `rock_elan` | off (Abri), draw, move |
| `rock_elan_steps` | 1, 2 |
| `rock_ally` | Gardien off/on |
| `rock_ally_host` | 14 Granito, 15 Titanroc |
| `rock_ally_threshold` | 2, 3, 4 |
| `rock_ally_wide` | Gardien protège aussi la neutralisation |
| `rock_rebuild` | off, draw, recover |
| `rock_active` | expérimental : usages actifs des pouvoirs Roche |
| `rock_intercept` | expérimental : interception volontaire |
| `difficulty` | simple, advanced |

La désactivation des duels et pièges conserve les cartes Défi ouvert/Trappe/Filet pour chasse ou recyclage. Neutralisation et éveil restent indissociables des pouvoirs existants : pas de sélecteur présenté (pas de comportement alternatif validé pour Brasier et Forteresse). Les réactions restent actives. Les coûts, la force, la rareté et la restriction sont applicables en C3 seulement. Le moteur normalise les options incohérentes en désactivant ces options hors C3. Les deux expérimentations Roche actives peuvent également être essayées sans C3. La force, la rareté et un coût peuvent être combinés. Les coûts concernent les espèces historiquement aux slots 3/4, même si les nouvelles compétences Roche sont débloquées à des seuils plus bas. Le catalogue Python source est dans `catalogue_v07.json` ; `variants.js` contient la définition utilisée dans le navigateur, avec les surcharges Roche. Les identifiants 0–19 et 20–42 sont conservés.

## Résolution des nouvelles règles

A0 conserve la règle stable de record. D2 enregistre toutes les hausses propres au joueur actif, effectivement réalisées, avant réaction d'arrivée/piège ; un échange de positions est atomique. Aucune limite du nombre de récompenses. D3 teste l'altitude finale du joueur actif par rapport au début de son tour, quelle que soit l'origine de la hausse. Les montées gagnantes ne distribuent pas de récompense supplémentaire. Les récompenses sont différées ; les montées de compétence comptent aussi.

B : distribution 4/5, un pouvoir supplémentaire à chaque joueur, décision facultative de convertir un pouvoir monoélémentaire en une créature aléatoire du même élément. Défausses initiales rendues accessibles avant le premier tour. La créature rejoint la main. La conversion normale reste disponible.

Les compétences C1/C2/C3 reposent sur le nombre de créatures distinctes actives, sans bonus du terrain. La neutralisation désactive le porteur et éventuellement d'autres compétences ; l'éveil restaure les effets. C2 garde l'enchantement choisi en mémoire même si désactivé ; acquisition non répétable. C3 : une compétence par espèce porteuse. Une chute ne supprime pas les collections. D1 compte une utilisation effective de pouvoir durant son propre tour, même annulé, y compris les réactions et déclenchements de piège ; pas de défausse, conversion, pose de piège non déclenché ou talent. Les effets éligibles de fin de tour sont pris en snapshot (pas de cascade). Les effets de Tourbillon ne déclenchent pas `power_move`, conformément à la catégorie `swap` du Python.

E2 : la carte sacrifiée est distincte physiquement de celle posée, un doublon de même espèce est légal. E3 : remplacement atomique, sans mouvement, ancrage ni bonus de collection. La neutralisation du remplacé disparaît. E5 : une créature distincte active préalable du même élément. Les espèces restent limitées à 4 par élément ; ajouter de nouvelles espèces exige de faire évoluer l'indexation des deux moteurs.

### Roche

- Élan (Rocobec) : garde passive automatique d'un étage lors d'un recul adverse, une réserve par cycle. Après déblocage, recharge à la fin de son tour ; si la réserve n'a pas été utilisée, conversion à la fin de son tour suivant, +1/+2 étages ou +1 pouvoir selon option. Consommer avant mouvement pour éviter une réutilisation contre un piège. Perte du seuil ou neutralisation annule la réserve ; pas de conversion immédiate lors de l'éveil.
- Gardien : intervention volontaire après les réactions ordinaires, sur un tiers (ni l'attaquant ni la victime), une fois entre deux débuts de tour du gardien. Réduit de 1 le recul restant ; si option large, annule une neutralisation. Pioche un pouvoir si intervention. Si plusieurs gardiens, choix dans l'ordre cyclique du joueur actif ; premier qui accepte agit. Pas d'intervention tierce à deux joueurs.
- Reconstruction : pioche ou récupère une carte de créature réellement sacrifiée pour un coût de pose ce tour, en fin de tour. Ne récupère pas une carte quelconque. Avec Gardien porté par Granito, Reconstruction migre sur Titanroc (seuil 3).
- Expérimental, hors résultats Python : Rempart actif prépare une réserve non cumulable (+1/+2 au prochain tour, absorbe 1 recul). Forteresse active éveille une créature (pioche 1 si renforcée). Bouclier actif prépare une protection d'un autre joueur jusqu'au début du prochain tour du lanceur. Purification active prépare la récupération d'un sacrifice de pose en fin de tour, une fois par tour. Ces usages consomment une carte, le quota normal si non renforcé et Confluence si applicable. La protection préparée n'est pas empilable. Une interception volontaire exige au moins 2 Roche actives, une altitude suffisante et une intervention au plus par cycle ; le tiers subit le recul résiduel, ses défenses ordinaires s'appliquent, sans cascade d'interceptions. Pas de nouvelle règle d'aggro forcée ou de représailles.

Ordre : mouvement et réactions → arrivées/pièges → victoire après action. Fin de tour : snapshot d'éligibilité des compétences → Élan préparé/inné → compétences éligibles (C1/C3 ordre du catalogue, C2 ordre d'acquisition) → éventuelle Purification active → ascension(s) → ancrage et bonus → réarmement Élan → défausses disponibles → tour suivant et pioche. Un sommet atteint par une compétence arrête la partie après résolution du déplacement. Aucun plafond de farming. Watchdogs techniques : 100 actions robot dans un tour et profondeur de chaîne de pièges excessive ; erreur journalisée, non comptée comme victoire.

## Interface et analyse

Thème clair forcé, tour centrale, collections et potentiel adverse, nom et élément des créatures, cibles de neutralisation avec propriétaire. Choix de chasse : état déjà en main/collectée/neutralisée/nouvelle espèce et contexte de main/collection ; aperçu du coût et des compétences potentielles. Confluence indique les pouvoirs bénéficiaires. Les compétences actives, dormantes, bloquées et consommées sont visibles dans les collections et les détails de cartes. La vue développée du journal est chronologique ; la vue compacte conserve tous les événements en ordre inverse. Les mains sont affichées normalement dans l'espace personnel mais le journal et l'export révèlent tout, conformément à la mission de playtesting, également pour les invités. Aucun téléchargement de replay dans l'interface. Cliquer sur « Copier la partie complète » (durant la partie entre actions ou après victoire) puis coller le JSON dans ChatGPT. L'export inclut version, config, profils, graine, catalogue, compétences, actions, choix, pioches, transferts, états avant/après, journal et stats. Il est volontairement volumineux ; sauvegarde locale limitée par le quota du navigateur, sans troncature volontaire du journal. Statistiques visibles à la victoire, plus compteurs détaillés dans le replay. Temps écoulé réel = horloge de l’hôte (y compris pauses/attente et conversion initiale). Tours depuis acquisition = nombre de fins de tour propres depuis le déblocage, pas nombre de rounds globaux. Actions = actions principales moteur, échanges/duels détaillés séparément. La victoire interrompt le tour : le dernier tour non terminé est compté dans les tours individuels globaux, pas dans les tours terminés personnels. Les incidents sont journalisés et ne sont pas des victoires. La tour longue est défilante avec accès au sommet, à sa position et au départ.

## Agents et limites de comparaison

`agents.js` contient 21 profils et deux niveaux. Le niveau avancé évalue la main propre et l'état public, avec une recherche sélective de séquences déterministes (largeur 7, jusqu'à 4 actions) ; acquisitions inconnues évaluées par heuristique, non révélées. Les décisions sont réévaluées après action. Ce n'est pas la politique Python à l'identique, pas une résolution exhaustive ni une optimisation garantie. La négociation automatique est limitée aux robots entre eux, offre 1 contre 1 sur cartes publiées volontairement, au plus une transaction proposée par tour par le robot actif ; un humain peut initier un échange avec un robot ou un autre humain. Les agents ne négocient pas encore explicitement une protection contre paiement, et ne proposent pas spontanément des échanges à un humain. Le moteur conserve les choix explicites de réaction, chasse, sacrifice et enchantement du joueur humain. Sur 25 étages, la valorisation des compétences tient compte du chemin restant en unités de la tour historique (15 étages), sans augmenter la profondeur de recherche. Les deux RNG sont différents : une même graine reproduit une partie dans un moteur, pas le même mélange Python/JS. L'ordre des réactions humaines peut différer des décisions heuristiques Python, tout comme les choix E3. Les échanges et les coûts physiques utilisent des identifiants d'espèce, avec multiplicité et conservation vérifiées.

## Tests et reproduction

Node.js (sans dépendance npm) :
```
node v2/tests.cjs
node v2/experimental-tests.cjs
node v2/parity-tests.cjs
node v2/modes-tests.cjs
node v2/simulation-tests.cjs
```
`parity-fixtures.json` provient du moteur Python Roche de référence : 14 scénarios avec pioches ordonnées et états initiaux identiques. Pour régénérer les données à partir de cette archive Python décompressée : `python v2/parity-fixtures.py /chemin/Telemens_Roche`. Les tests comparent positions, mains (joueur actif après récompenses, toutes pour les tests sans transition de tour), collections, compétences, nombre de récompenses. Ils ne constituent pas une preuve de parité intégrale. Le test robot 105 parties couvre 21 configurations x 5 nombres de joueurs, deux niveaux ; il teste la boucle de choix/action, pas les négociations de l'interface ni les taux de victoire à l'équilibre.

Navigateur : `python v2/browser-tests.py` avec Playwright et Chromium installés. L'environnement de vérification bloquait URL locales et presse-papier natif ; l'HTML assemblé est chargé dans Chromium, le stockage et le presse-papier sont remplacés uniquement dans le test. Le test réseau utilise deux contextes de page iframe et un transport PeerJS simulé. Le mode Avancé, sa hauteur 25 et Gardien seuil 3 sont vérifiés avant/après lancement. Aucun test de parité Python à 25 étages : R8-wide est fourni en Python sur 15 étages, et la hauteur 25 est une nouvelle expérience web. Le protocole réel WebRTC, l'accès CDN et la copie native doivent être validés en conditions réelles sur GitHub Pages ; aucun déploiement n'a été effectué. La reconnexion d'une salle réelle n'a pas été validée de bout en bout dans cette campagne. Consulter `TEST_RESULTS.txt` pour les sorties effectives et `simulation-results.json` pour les graines, profils de difficulté, résultats et compteurs.

## Fichiers

- `engine.js` : état et actions V2, conservation, log/replay.
- `variants.js` / `catalogue_v07.json` : paramètres/presets, catalogue permanent.
- `experimental.js` : résolution des variantes, coûts, talents, Roche.
- `agents.js` : profils et planification limitée.
- `ui-rules.js` / `app.js` / `style.css` / `index.html` : interface.
- `network.js` : P2P hôte autoritaire, synchronisation des paramètres et choix, export intégral par morceaux.
- `catalogue.js` / `art.js` / `assets-map.js` / `assets/` : catalogue et illustrations historiques.
- `build.py` : assemblage facultatif HTML local.
- Scripts de tests et résultats : ci-dessus.

## Sources et différences de version

`references/` contient les fichiers Python de référence inspectés (configuration R8-wide, V0.7 et SPEC_HTML). La hauteur 25, les modes et les interrupteurs duels/pièges/bonus sont des extensions web à tester, pas de nouveaux résultats Python. Aucune nouvelle carte ou compétence n’a été créée. Les tests de parité historiques sont inchangés et ne démontrent pas la parité complète.
