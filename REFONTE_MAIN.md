# Refonte Fantasy – Main continue (08-fan2)

## Installation
Décompresser les fichiers à la racine du dépôt existant (pas de sous-dossier V2). Le ZIP contient la codebase complète, hors historique `.git`. Conserver son propre dépôt Git. `index.html` est le point d’entrée. `python build.py standalone.html` construit une version HTML autonome.

## Interactions
- Main repliée : faces visibles, toucher une carte ou la zone de main pour l’ouvrir.
- Main déployée : les mêmes nœuds HTML s’agrandissent et remontent. Les exemplaires identiques restent groupés avec leur compteur, comme auparavant. Les grandes mains défilent horizontalement (glissement, molette, trackpad).
- Carte choisie : les autres cartes redescendent ; seules la carte choisie et les actions contextuelles restent en avant. Les détails complémentaires sont accessibles sous les actions.
- Clic/toucher extérieur ou Échap : replier. Les contrôles du plateau restent accessibles. Les véritables décisions de jeu (choix obligatoire, échange, réaction, etc.) gardent leurs fenêtres existantes.
- Le mode paysage et la protection des mains privées sont maintenus.

## Fichiers
`hand.css`, `mobile.js`, `app.js`, `index.html`, `i18n.js` et `build.py` portent l’évolution. La précédente refonte Fantasy est fusionnée avec la codebase complète du 3 décembre. Aucune modification du moteur, du catalogue, des agents ni du protocole réseau.

## Validation
Chromium : 1366×768, 780×360 et 932×430 ; ouverture/fermeture, conservation du nœud de carte, invocation effective, confidentialité hotseat. Main de plus de 20 cartes sur mobile, six joueurs, 25 étages : défilement tactile réel et conservation du scroll après render. Tests moteur : tests.cjs, modes-tests.cjs, score-tests.cjs, v08-tests.cjs, experimental-tests.cjs, parity-tests.cjs réussis. Les tests de navigateur historiques ciblent parfois l’ancienne disposition (portrait, anciennes fenêtres) et ne sont pas tous adaptés à cette refonte. Les scripts hand-browser-tests.py et hand-long-tests.py couvrent le nouveau comportement. La connexion PeerJS réelle sur Internet n’a pas été testée.
