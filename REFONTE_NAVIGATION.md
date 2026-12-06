# Correctif final de navigation — UI4

Base : Telemens_Refonte_UI_Mobile.zip. Aucun changement de règles, du catalogue, des agents ni du protocole réseau.

- Barre supérieure stable : Guide, Journal et Menu ; icônes de 20 px, cibles tactiles uniformes de 44 × 40 px sur petit écran, labels sur desktop.
- Langues FR/EN, plein écran, vibration (si disponible), catalogue, sauvegarde, salon et accueil regroupés dans un menu séparé. Le guide et le menu restent disponibles à l'accueil.
- Le menu respecte la zone d'exclusion de la tour, ne redimensionne pas le plateau, défile si nécessaire et se ferme par clic extérieur, Échap ou action de navigation. Les réglages de langue et vibration restent utilisables sans fermeture.
- Les identifiants des commandes et le système de traduction sont conservés. Les contrôles non disponibles gardent leur état désactivé ou masqué.
- nav.css est chargé après les feuilles historiques ; build.py l'intègre aussi dans la version autonome. Version des ressources : 08-ui4.

## Vérifications

Chromium, 667×320, 780×360, 932×430 et 1366×768 : nav-browser-tests.py et ui-audit-tests.py. Dimensions et alignement, ouverture/fermeture du menu, tour non masquée, traduction FR/EN, guide, journal et reprise de décision.
Six suites moteur : tests.cjs, parity-tests.cjs, modes-tests.cjs, score-tests.cjs, experimental-tests.cjs et v08-tests.cjs.
Non testé : Safari, appareil physique, connexion P2P réelle et plein écran natif sur téléphone.

## Installation

Extraire l'archive à la racine du dépôt en conservant .git. Aucun dossier .git n'est inclus. Le point d'entrée est index.html. Pour une version HTML autonome : python build.py chemin.html.
