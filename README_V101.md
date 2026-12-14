# TELEMENS V10.1 — migration du moteur web

## Lancer
Servir le dossier via un serveur HTTP statique (par ex. `python -m http.server 8000`) ou déployer les fichiers sur GitHub Pages. Ouvrir `index.html`. Les salles PeerJS nécessitent une connexion Internet et des clients de la même version. Pas de déploiement effectué ici. Les anciennes sauvegardes et salles V09 ne sont pas compatibles.

## Source et modifications
Le seul moteur livré à cette conversation était V09.1 (`Temelens(3).zip`). Le catalogue V10 et la spécification de simulation V10 ont donc servi à migrer le moteur, puis à appliquer V10.1. `catalogue-v101.js` reprend les quantités, textes et seuils du catalogue Excel. `v101.js` contient la migration de règles, les actions et les ajustements aux agents. Les trois modes officiels sont disponibles ; les anciennes configurations expérimentales sont masquées. Aucun concept d'extension ajouté.

- Brasier 1/4, destruction de 1 ou jusqu'à 2 créatures du même adversaire ; récupération 1/3, choix de 1/2 pouvoirs en défausse définitive.
- Confluence : 5 exemplaires Avancé/Épopée, 3 Découverte ; bonus +1/+2 cumulables, toutes couleurs et tous pouvoirs ; Passage aquatique 3/4 exemplaires.
- Ondulo : D3, choix de couleur finale ou voisine, avec Aquino union des choix, pas de carte supplémentaire. Les cases hors tour ou neutres ne constituent pas une couleur. D3 après les mouvements de fin de tour, y compris Transfert d'inertie.
- Lianes : aucune réduction des permutations, y compris Transfert d'inertie renforcé. Autres effets selon les textes du catalogue.
- Déplacements immédiats, ancrage conservé, pouvoirs d'action illimités, quotas de réaction, disparition des pièges et neutralisation, progression 1/1/2/2, suppression des bonus cachés et des hybrides/résonance.

## Vérification
`node v101-tests.cjs` dans le dossier. Voir `TEST_RESULTS_V101.txt` (12 contrôles PASS et 6 parties de fumée terminées). Démarrage du jeu local et ouverture du guide contrôlés dans Chromium par injection des fichiers JS (navigation réseau bloquée dans l'environnement). Le catalogue a été chargé dans le générateur réel Chromium, tous les exemplaires contrôlés. Les anciennes fixtures et scripts de tests V09 conservés sont historiques, non certifiés pour V10.1.

## Limites / divergences résiduelles
Code et résultats Python reçus après cette livraison ; voir README_V101b.md. Les tests ciblés ne permettent pas de garantir la parité exhaustive des anciennes cartes et compétences, des stratégies d'agents, de tous les déclencheurs ou du timing avec le simulateur. La migration de la base V09.1 est plus large que les six ajustements ; en particulier, les robots restent heuristiques et n'ont pas fait l'objet d'une campagne d'équilibrage. Tests réseau PeerJS, mobiles, relecture/export et sauvegarde/reprise complète non rejoués. Quelques libellés historiques peuvent subsister hors du guide principal (écrans de diagnostic, anciennes configurations, fichiers d'archive). Ne pas assimiler les six parties de fumée à une validation d'équilibre. La version Excel est la référence pour les effets non modifiés.
