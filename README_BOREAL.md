# Telemens V10.1c — thème Boréal

Variante visuelle de V10.1c : fond sombre, faisceaux SVG inspirés d'Atelier Boréal V1.4, panneaux de verre, cinq couleurs élémentaires. Le moteur, les effets de carte, quantités, seuils et paramètres de jeu sont inchangés. Seules les constantes de couleur de catalogue.js et la présentation HTML/CSS ont été modifiées. Les fichiers d'impression des cartes restent blancs pour l'impression physique.

## Utilisation
- Déployer le contenu de Temelens sur le même hébergement statique que la version précédente, ou lancer `python -m http.server 8000` dans ce dossier puis ouvrir http://localhost:8000.
- `python build.py standalone.html` génère une version HTML autonome (les modules V10.1 sont inclus).
- Le fascicule sombre et sa source HTML se trouvent dans livraison-v101. L'ancien fascicule clair est conservé pour l'impression économique.

## Vérifications
- Tests v101-tests.cjs réussis, y compris 6 parties de contrôle.
- Chromium : accueil à 390×844, démarrage de partie locale, plateau, ouverture de la main et sélection d'une carte à 1366×768 et 844×390 ; aucune erreur JavaScript dans ces parcours.
- Fascicule PDF : 5 pages A4, pas de débordement constaté.
- Non testé : P2P réel, Safari/iOS, périphériques physiques, tous les écrans de configuration et dialogues rares.
