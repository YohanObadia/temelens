# Telemens V10.2 (identifiant technique)

Ouvrir index.html via un serveur statique, ou utiliser le HTML autonome fourni séparément.

- Catalogue commun : 137 cartes dans chacun des modes, composition Avancé conservée, 15/25/60 étages.
- Leviak : avec quatre créatures Eau, rapproche un autre joueur d’un étage une fois par tour. L’action apparaît dans les compétences disponibles. Pas de Lianes sur cette compétence ; les protections applicables peuvent intervenir.
- Duels automatiques à chaque arrivée sur une case occupée, même après un duel. Choix de la cible par le joueur déplacé. Égalité sans mouvement, force 0 sans créature compatible. En permutation, les positions sont échangées simultanément, les arrivées sont résolues dans l’ordre du tour.
- Sécurité technique : interruption après 128 duels imbriqués (un test construit une répétition réelle à trois joueurs, les créatures des duels classiques restant en main). Aucun quota de duels par tour.
- Nouvelle version du protocole réseau, ne pas mélanger clients anciens et nouveaux. Les sauvegardes Découverte de l’ancien paquet ne sont pas compatibles.
- Python n’a pas été modifié. Pas de nouvelle campagne d’équilibrage. Tests du protocole P2P en transport simulé, voir TEST_P2P_V102.md ; réseau Internet non validé.

Tests : `node v102-tests.cjs` et `node v101-tests.cjs`. Les anciens scripts et références conservés sont historiques. Le fascicule, le catalogue et le générateur actuels sont dans `livraison/`.
