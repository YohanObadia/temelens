# Audit UI mobile — 08-ui3

## Installation
Décompresser l'archive complète à la racine du dépôt existant, sans créer de sous-dossier. `index.html` est le point d'entrée ; `python build.py standalone.html` construit une version autonome. Les ressources d'origine, le moteur, le catalogue, les agents et le protocole réseau sont conservés.

## Correctifs
- Le bouton de reprise remplace les actions de jeu dans le dock pendant une inspection. Il ne couvre ni le bas de la tour ni les cartes repliées.
- Toutes les décisions affichées en cours de jeu sont cantonnées à gauche de la tour, avec une zone de choix défilante et des commandes séparées. La tour reste visible ; « Voir le plateau » rend son contenu interactif sans résoudre la décision.
- Le premier étage est indiqué explicitement dans le choix initial et le bouton d'inspection place la tour au départ pendant la distribution.
- Les détails de main/collection sont repliés par défaut sur mobile ; pendant une inspection, la main peut être agrandie et lue sans autoriser une action de jeu. Les choix et sélections sont conservés.
- Guide, journal, infobulles et notifications utilisent une zone qui exclut la tour. Pas d'infobulle automatique au toucher ; l'aide explicite reste disponible.
- Navigation de la tour sur une rangée (sommet, position, départ), boutons de décision et actions tactiles agrandis. Les pions et étages conservent leur densité ; la taille de chaque petit contrôle n'est donc pas uniformément de 44 px.
- Pas de fenêtre déplaçable : les emplacements fixes évitent les gestes ambigus sur petit écran.

## Validation
Tests Chromium Playwright aux dimensions 667×320, 780×360, 932×430 et 1366×768 : décision initiale, inspection et premier étage, lecture de la main pendant inspection, reprise de décision, guide/journal, échange (conservation de la sélection, séparation du pied de fenêtre), écran de réaction représentatif, confidentialité avant passage d'écran et absence de chevauchement avec la tour. Les réactions et échanges sont déclenchés via leur interface réelle depuis un état de jeu, sans jouer chaque chaîne complète de combat. Tests de main tactile et invocation effective réussis sur trois formats ; grande main, 6 joueurs et 25 étages testés à 780×360. Suites moteur tests.cjs, modes-tests.cjs, score-tests.cjs, v08-tests.cjs, experimental-tests.cjs, parity-tests.cjs réussies. Les tests ne couvrent pas toutes les combinaisons de pouvoirs, ni la connexion P2P réelle, ni Safari/iOS ou un téléphone physique.
