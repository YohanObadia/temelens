# V0.8 — Spécialisation séquentielle adaptative

## Règles inchangées
Ce projet est une copie du moteur `Telemens_V08_Roche_Tank`, sans modification de `sim.py`, `v08.py`, `evolution.py`, des cartes ou des règles de légalité. Les campagnes utilisent `tank_campaign.config(mode,'all_normal_first_two')` : D3, conversion initiale, K1/C0 à 15 étages en Découverte, K2/C3/E2b à 25 en Avancé ; récompense Feu mixte ; protections normales et renforcées sur tous les joueurs, seules les premières protections renforcées efficaces de chaque tour individuel sont récompensées de deux pouvoirs ; en Avancé Traque imposée, initiateur Feu et défenseur libre, Ferveur +1. Défense productive native désactivée. Aucun nouveau bonus, plafond, coût ou changement à Purification.

## Politique
`AdaptiveGame` dans `adaptive.py` est une sous-classe du moteur V08, `AdaptiveConfig` hérite de sa configuration. Aucun changement de règles. Les profils historiques restent utilisables. Seuls les profils à un élément et à concentration >= 2.5 sont modifiés. Le nom du profil reste celui de l'élément de départ pour les statistiques.

- `historical` : focus initial fixe (1.70 contre 0.75).
- `first2`, `first3`, `first4` : changement de priorité lorsque le nombre de créatures distinctes actives de l'élément initial atteint le seuil. Avant ce seuil, comportement identique à l'ancien spécialiste. Les autres couleurs restent légalement jouables.
- `flexible` : seuil 3 par défaut, pivot possible à 2 si une occasion suffisamment intéressante existe dans une autre couleur, ou sortie précoce en cas de manque d'options après le round 2 ou de fin de partie proche.
- `flex_no_prior` : même politique que flexible, sans les préférences de synergie.
- `first2_no_prior` : même politique que first2, sans les préférences de synergie (contrôle apparié sur le lot holdout).

Le pivot est mémorisé et ne disparaît pas après une neutralisation. Après pivot, le poids du premier élément reste à 1.20 tant que la collection n'est pas pleine, puis 1.04. Le meilleur élément secondaire reçoit 1.60 ; les autres restent autour de 1.0, et les collections déjà développées obtiennent une prime légère. Tous ces poids convergent vers 1 quand le sommet est à moins de six étages du leader. Aucun nouveau coût ni action interdite. Les paramètres historiques de personnalité (agression, défense, économie, etc.) restent inchangés.

## Choix de l'élément secondaire
Réévalué en fonction de la main propre et du plateau public : espèces nouvelles et effectivement posables, coûts E2b, nombre de pouvoirs de l'élément, créatures déjà actives, renforcement marginal des pouvoirs, estimation de la disponibilité des espèces (composition initiale moins exemplaires visibles), horizon et, en C3 seulement, potentiel des compétences. Les matrices `SYNERGY_D` et `SYNERGY_A` apportent un a priori faible (maximum 0.30/0.35) ; une nouvelle espèce posable pèse 0.78, un pouvoir 0.30, une créature déjà active 0.47. Un élément absent de la main et des collections n'est pas sélectionné par cette heuristique. Cela n'interdit pas de le chasser à travers les autres heuristiques existantes. En Découverte, aucun bonus ne valorise une compétence dormante. La recherche de routes à cinq actions demeure celle de V0.8 : elle utilise les poids de l'état réel au début de la recherche et réévalue après résolution de chaque action, sans simuler les pivots internes de tous les nœuds. Les préférences sont des hypothèses de conception et non des probabilités estimées.

## Reproduction
Python 3.10+ standard library. Depuis ce dossier :
```
python -m unittest discover -q
python adaptive_campaign.py --out screen --reps 10 --offset 401000000
python adaptive_campaign.py --out holdout --offset 402000000 --reps 8 --policies historical,first2,first4
python adaptive_campaign.py --out all_adapt --offset 403000000 --reps 6 --policies historical,first2 --all-adapt
python adaptive_campaign.py --out no_prior --offset 402000000 --reps 8 --policies first2_no_prior
python analyse_adaptive.py adaptive_results/screen adaptive_results/holdout adaptive_results/all_adapt adaptive_results/no_prior
python compare_priors.py
```
Les deux premières campagnes changent seulement la politique du joueur focal ; les adversaires historiques sont identiques dans chaque paire. La dernière change celle de tous les spécialistes forts monoélémentaires du plateau. Les profils opportunistes/généralistes et hybrides historiques sont inchangés. Comparaison appariée par seed, mode, n, élément initial et siège. Dix, huit et six graines par cellule respectivement ; composition adverses varie (spécialistes, généralistes, mixtes) ; sièges tournants ; tous les n de 2 à 6. Les trajectoires RNG divergent après les décisions différentes. Les indices sont des moyennes de n × victoire. IC95 approximatifs, non corrigés des comparaisons multiples. Les seuils de pivot et préférences sont testés mais non prescrits comme règles de jeu. Aucun résultat de playtesting humain ni modification HTML.

## Fichiers
`adaptive_results/<lot>/games.csv` : statistiques du joueur focal et de la partie. `summary.csv`, `paired_ci.csv`, `secondary_targets.csv` : agrégats. `traces.json` : exemples complets à quatre joueurs pour la première graine par élément, politique et mode. `config.json` : configuration. `errors.json` : exceptions ; la colonne failure et action_cap distinguent les interruptions. `tests_adaptive.txt` : tests techniques. Les lots postérieurs au screening instrumentent également les usages de pouvoirs par élément (actions et réactions), les comptes actifs au pivot et les usages après pivot ; le premier lot ne contient pas ces champs. Les statistiques `post_turns` incluent le tour partiel du pivot. `target` est la dernière préférence observée, non une preuve de collection réellement construite ; `secondary_max` mesure le plus grand nombre de créatures actives dans un autre élément en fin de partie. Les anciens résultats du Tank ne sont pas dupliqués dans l'archive, mais ses sources et rapports sont conservés.
