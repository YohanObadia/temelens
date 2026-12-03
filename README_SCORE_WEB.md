# TELEMENS V0.8 — Course au sommet / Exploration (web)

## Installation

Cette archive est une version complète, directement à la racine de `yohanobadia/temelens`, sans dossier V2. Remplacer les fichiers existants. URL : https://yohanobadia.github.io/temelens/ . Tous les joueurs doivent recharger le site et créer une nouvelle salle : le protocole de session `temelens-p2p-08-score1` est distinct des anciennes versions. Les anciens états locaux compatibles V0.8 sont migrés vers la Course historique ; les checkpoints de salle de l'ancien protocole sont invalidés. Ne pas mettre à jour au milieu d'une partie en ligne.

## Sélection et paramètres

- Découverte : 15 étages, Course historique, 4 cartes initiales au premier, 5 aux autres. Le supplément d'ouverture et la pioche du début de tour restent inchangés.
- Avancé : 25 étages. Sélecteur Course au sommet / Exploration. Course reste le choix initial lors du changement de mode, afin de préserver le comportement historique ; Exploration se sélectionne d'un geste. Les préférences du salon sont mémorisées comme avant.
- Exploration : score = position finale + nombre de créatures présentes dans la collection (neutralisées incluses) + 2 au premier arrivé au sommet. Cinq cartes initiales pour tous, même ouverture qu'auparavant. Fin de manche ; le premier arrivé n'est pas forcément le gagnant. Le premier arrivé conserve le bonus s'il recule ensuite. Les cartes en main ne rapportent rien. Départage par altitude, puis égalité réelle (rangs partagés). Le déclencheur termine son tour après l'action en cours et les sièges suivants jouent leur dernier tour entier. Cela suit la convention Python rank2 : pas de récompenses différées supplémentaires au tour déclencheur. Le sommet est validé après résolution de l'effet, comme dans la version historique. Un déplacement existant tel que Vague peut déclencher la fin au bénéfice d'un autre joueur ; aucun nouvel effet n'a été ajouté.
- Personnaliser ce mode : hauteur 10/15/20/25/30, condition de victoire, bonus 0–3, fin immédiate ou fin de manche, handicap initial ou mains égales, objectif des agents (mixte / première place / classement / ambitieux). Toutes les options existantes sont conservées. En Course, le bonus est nul et la fin est immédiate ; la combinaison Course + fin de manche n'a pas été validée par la campagne Python. Le sélecteur rétablit les paramètres de victoire recommandés, sans effacer les autres choix du Laboratoire.

Score visible dans le statut, le panneau des joueurs et le panneau d'inspection ; indication de la dernière manche, du premier arrivé et du nombre de tours restants ; classement final décomposé ; export intégral JSON, y compris les résultats, paramètres et événements de score. Réactions, reprise de session, salons permanents, revanches, masquage de fenêtres et navigation mobile préservés.

## Moteur et agents

Source : `Telemens_V08_Mobile_Export_JSON.zip`, `Telemens_V08_Score_Fin_de_Manche.zip` (Python `score.py`, `README_SCORE.md`, `test_score.py`). Les mêmes paramètres sont implémentés en JS. Les effets et valeurs des cartes, le catalogue mécanique et les illustrations restent identiques. La politique de décision web reprend la valorisation des créatures, l'évaluation terminale, les trois objectifs, la menace publique, le risque de donner une créature utile à un adversaire et l'anticipation d'une fin de manche par les gains observés. Elle conserve le moteur de recherche et les profils JS existants : ce n'est pas une reproduction action-par-action des agents Python. Les prévisions de réactions/duels/compétences automatiques restent heuristiques. Aucune nouvelle campagne d'équilibrage n'est revendiquée.

Les textes courants emploient Invocation pour l'obtention d'une créature, Matérialisation pour son entrée en collection. Les identifiants historiques (`hunt`, `collect`, `monster`, etc.) et les JSON de référence archivés restent inchangés pour la compatibilité des replays. Pas de changement de noms d'éléments ou d'espèces.

## Fichiers modifiés (runtime)

`index.html`, `style.css`, `variants.js`, `engine.js`, `experimental.js`, `agents.js`, `ui-rules.js`, `app.js`, `network.js`, `ux.js`, `catalogue.js` (textes français). `mobile.js`, illustrations et assets inchangés. Tous les modules utilisent un suffixe de cache actualisé. Tests nouveaux : `score-tests.cjs`, `score-browser-tests.py`, `score-smoke.cjs`. Les anciens résultats inclus sont historiques ; les résultats de cette livraison sont préfixés `score-` dans `test-logs/`.

## Tests et limites

- Tests moteur historiques : 106 contrôles (21 + 28 + 19 + 14 + 24). Les 14 tests différentiels sont les scénarios historiques, pas une preuve de parité intégrale des agents.
- 14 tests spécifiques : presets, hauteur 30, mains, score, neutralisation, retrait d'espèce, quatre bonus, départage, égalités, fin automatique du tour déclencheur, dernier siège, Vague, restauration/replay, migration locale, agents et informations cachées.
- Automate historique : 100 parties terminées, 11 872 actions vérifiées. Automate Exploration : 60 parties, 9 100 actions, 15/25/30 étages, 2–6 joueurs, fin immédiate/manche, B0/B2, aucune erreur. Conservation de cartes et égalité des tours vérifiées dans chaque simulation à fin de manche. Ce sont des tests de fonctionnement, pas de nouvelles statistiques d'équilibrage.
- Chromium : suites historiques, mobile et export ; scénario spécifique Exploration avec sélection, configuration, score public, déconnexion/reconnexion en dernière manche, victoire d'un joueur non arrivé au sommet et export. Voir sorties brutes.
- Vérification statique des ressources et chemins racine : réussie. L'ouverture de l'URL externe est bloquée dans l'environnement de test. Les connexions P2P ont utilisé le transport simulé, pas un vrai canal WebRTC entre téléphones. Safari/Firefox mobiles physiques non testés. Il faut vérifier avec deux véritables appareils après déploiement. La récupération de l'hôte pendant une décision non terminée demeure non garantie, comme dans la version précédente.

### Reproduction

```
node tests.cjs
node experimental-tests.cjs
node modes-tests.cjs
node parity-tests.cjs
node v08-tests.cjs
node score-tests.cjs
node score-smoke.cjs
python browser-tests.py
python mobile-tests.py
python export-tests.py
python score-browser-tests.py
python static-test.py
```

Les tests navigateur requièrent Playwright et Chromium. Les tests injectent des états contrôlés afin de vérifier les cas limites ; ils ne changent pas le code du jeu déployé.
