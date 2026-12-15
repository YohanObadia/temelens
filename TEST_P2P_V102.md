# Contrôle du multijoueur

## Périmètre

Chromium, interfaces séparées, vrai moteur JavaScript et vrai protocole de jeu `network.js`, mais PeerJS remplacé par un transport mémoire de test. Les scénarios de jeu ciblés injectent des états valides sur l'hôte pour provoquer les événements souhaités. Ce ne sont ni des parties complètes entre humains ni une validation de PeerJS/WebRTC sur Internet.

## Résultats

- Salon : création, connexion, attribution de sièges, réglages synchronisés, limite de six participants, refus de rejoindre en cours de partie.
- Partie à trois humains : distribution, choix initial, changement de tour, recyclage, état public identique, mains privées côté invités.
- Duel obligatoire : choix du joueur adverse lorsque deux joueurs sont présents ; résultat unique et synchronisé ; duel en cascade.
- Réaction hors tour : Rempart bloque une attaque ; utilisation et position synchronisées.
- Leviak : action envoyée par un invité, déplacement et limite d'une activation par tour.
- Déconnexion simulée au milieu d'un duel : reprise du même siège et du choix en attente.
- Rechargement simulé de l'invité et de l'hôte (hors action pour l'hôte) : mains, état et sièges préservés.
- Tests unitaires v101 et v102 réussis et six parties automatisées terminées.

## Correction

`ux.js` : le ResizeObserver pouvait s'exécuter avant la déclaration de `$` dans app.js. L'accès aux éléments DOM utilise maintenant `document.getElementById` dans ce calcul de géométrie. Aucun changement de règle ni de protocole réseau.

## Limites et points ouverts

- DNS vers cdn.jsdelivr.net et 0.peerjs.com inaccessible dans l'environnement de test. Le test WebRTC natif local (`rtc-test.py`) expire à l'ouverture du DataChannel ; pas de validation du réseau réel, des NAT, du Wi-Fi/4G ou de Safari iOS.
- Dans certaines exécutions automatisées avec clic souris et changement de focus entre cadres, le choix initial n'a pas été transmis du premier coup. Le scénario final vérifie la visibilité puis déclenche le bouton DOM après synchronisation : la transmission passe. Cette observation ne permet pas de déclarer les interactions de reconnexion irréprochables sur appareils réels.
- Le salon testé à six comprend des robots ; pas de partie complète à six clients humains testée.
- Le lien d'invitation reste celui du site GitHub Pages prévu par le code. Il faut publier la même version sur ce site ou utiliser le code de salle dans deux exemplaires de la même version.

## Reproduction

`python p2p-v102-tests.py` et `python p2p-lobby-landscape.py` (Playwright, Chromium). Les tests utilisent le shim et le double de transport de `browser-tests.py`. Pour la connexion WebRTC native de diagnostic, `python rtc-test.py`.
