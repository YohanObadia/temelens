# Telemens V2 — V0.8, aide et décisions contextualisées

Cette version est issue de l'archive `Telemens_V2_V08_Adaptatif.zip`. Aucun nouveau contenu, ajustement de force, changement de preset ou changement d'agent n'a été introduit. Les règles et le catalogue V0.8 sont conservés. Les changements dans `engine.js` et `experimental.js` enrichissent les métadonnées des décisions (source, participants, quantité initiale/restante, créature visée, contexte du duel, chasse) sans modifier leurs effets. Les métadonnées sont également conservées dans le journal d'audit.

## Jouer et comprendre

- Guide express dans la création de partie, actualisé en fonction des options réellement choisies.
- Bouton « Guide de jeu » : panneau latéral repliable, glossaire, quotas, principes des cinq éléments, exemples de synergies et rappel des règles actives. Les sections avancées ne sont pas proposées quand les compétences sont désactivées. Le contenu est construit à partir des paramètres actifs et de textes d'aide maintenus dans `ux.js` ; il ne s'agit pas d'une génération automatique de chaque règle à partir du code.
- Survol/focus des cartes, actions et indicateurs : descriptions, coûts, renforcement, fréquence et quotas. Sur écran tactile, les indicateurs et le bouton « ? » de la carte sélectionnée ouvrent l'aide. Les tooltips ne sont pas des boutons jouant une action.
- Les indicateurs distinguent le joueur actif, les actions consommées et le bonus de défense du joueur consulté. Les explications d'indisponibilité et les aperçus complètent les actions réellement légales. Les destinations sont annoncées comme des prévisions avant ajustements et réactions ; aucun résultat caché n'est révélé.
- Aide discrète/complète : préférence locale, indépendante des règles de jeu. Le mode discret masque les conseils et aperçus supplémentaires des actions, pas les informations indispensables aux choix.

## Décisions

Les fenêtres ouvertes pendant une partie proposent « Voir le plateau temporairement ». Le dialogue est masqué sans détruire son DOM, ses sélections, ses callbacks ni la promesse de résolution. Une barre fixe « Fenêtre en attente » avec le titre et « Reprendre la décision » apparaît. Elle reste visible pendant la consultation du plateau. Les commandes de jeu locales sont bloquées ; les robots n'avancent pas pendant une décision locale. Une vraie décision du moteur bloque déjà sa résolution chez l'hôte. En P2P, un état retransmis portant le même identifiant de décision ne rouvre pas le dialogue masqué et ne le duplique pas. À la reprise, les options et cases cochées sont intactes. Les fenêtres initiales de création et de salon sans partie en cours ne proposent pas cette fonction, puisqu'il n'y a pas de plateau à consulter. Une fenêtre purement informative masquée chez un participant en ligne ne met pas arbitrairement en pause les autres appareils ; les décisions du moteur restent bloquantes pour tous.

Les réactions affichent les informations disponibles sur l'attaquant, la cible, les étages, le pouvoir source, le recul restant, la destination prévue, les effets de neutralisation et les récompenses éventuelles. Les protections passives publiquement connues et les réductions déjà effectuées sont distinguées d'éventuelles réactions ultérieures, qui ne sont pas garanties. Les choix de chasse, duel, piège, échange, récupération, destination, conversion initiale et compétence disposent d'explications adaptées aux métadonnées disponibles. La main et les collections du décideur restent dans une section repliable. Le choix de créature indique toujours doublon/nouvelle espèce et les effets sur la collection. En jeu local à plusieurs humains, les écrans de transmission préservent la confidentialité : avant révélation, main masquée ; après révélation, la consultation montre la main du décideur. Le journal de playtesting reste intégral, conformément à la politique existante.

## Inspection des joueurs

Clique sur un aventurier ou un pion de la tour pour afficher ses collections, affinités, créatures neutralisées, compétences et position. Le bouton « Revenir à mes collections » revient au joueur local. Le focus est purement visuel : il ne change ni le joueur actif, ni les permissions, ni la main jouable. En local contre des robots, la main humaine reste consultable même pendant leurs tours. Les pions portent le nom (abrégé si long) du joueur, avec une couleur cohérente dans la liste ; les labels qui se confondraient après abréviation sont distingués. Le nom complet apparaît dans l'attribut d'aide et le panneau d'inspection.

## Déploiement

Extraire l'archive à la racine du dépôt, remplacer `v2/`, puis `git add v2/`, `git commit` et `git push`. La V1 et les dossiers `v2/v07/` et `v2/historique/` sont préservés. `index.html` utilise un nouveau suffixe de cache `08-ux1`. Le protocole PeerJS utilise désormais `temelens-v2-p2p-08-ux1` : tous les participants doivent actualiser la page et recréer une salle. La clé de sauvegarde locale V0.8 et la version logique des règles sont conservées. Aucune modification du dépôt distant n'est effectuée par cette archive.

## Tests et limites

Voir `TEST_RESULTS_UX.txt` et `test-logs-ux/`. Tests automatisés Node et Chromium exécutés sur cette archive. Les scénarios navigateur utilisent un transport P2P simulé et un presse-papier de test : il reste à vérifier PeerJS/WebRTC réel et presse-papier natif après déploiement. La confidentialité de l'affichage ordinaire ne constitue pas un dispositif anti-triche : le journal reste volontairement exhaustif. Les aides ne garantissent pas la résolution future des pièges, réactions ou tirages aléatoires. Aucun nouveau résultat d'équilibrage humain n'est revendiqué.

Fichiers modifiés : `index.html`, `style.css`, `app.js`, `ui-rules.js`, `network.js`, `engine.js`, `experimental.js`, `build.py`, `browser-tests.py`. Nouveau module : `ux.js`. Documentation et résultats : `README_UX.md`, `TEST_RESULTS_UX.txt`, `CHANGES.md`, `test-logs-ux/`. Les modules `agents.js`, `catalogue.js`, `variants.js`, les illustrations et le catalogue JSON n'ont pas changé.
