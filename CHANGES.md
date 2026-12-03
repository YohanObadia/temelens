# Changements — édition mobile et reprise de session

Base : `Telemens_V08_Salon_Permanent_Racine.zip`. La structure de déploiement reste à la racine. Aucune mécanique ni valeur de carte n'a changé.

- `mobile.js` (nouveau) : navigation mobile, sélection des vues, déplacement vers les actions, alerte de début de tour et vibration facultative, adaptation portrait/paysage.
- `index.html` : barre de navigation, menu compact, statut de connexion, section Journal, paramètres viewport et version de cache `08-mobile1`.
- `style.css` : présentation mobile compacte, défilement horizontal des cartes et quotas, vues dédiées, ergonomie tactile, bandeau de décision au-dessus de la navigation, safe areas, paysage.
- `app.js`, `ux.js` : maintien du défilement et du focus, inspection des joueurs depuis la tour, consultation et retour des décisions, hooks d'interface mobile.
- `network.js` : resynchronisation ciblée après retour au premier plan, contrôle de liveness par ping/pong, reconnexion après canal silencieux, reprise authentifiée du siège, réponse au prompt seulement après état synchronisé, checkpoint hôte aux points stables, nouveau protocole `temelens-p2p-08-mobile1`.
- `build.py`, `browser-tests.py`, `lobby-tests.py` adaptés ; `mobile-tests.py` ajouté ; documentation et logs de tests mis à jour.

Moteur, règles/presets, agents, catalogue, illustrations et assets inchangés octet pour octet (54 fichiers vérifiés). Aucun fichier applicatif à supprimer ; le nouveau `mobile.js` doit être ajouté au dépôt. Ne pas recréer les dossiers de versions historiques. Les salles utilisant l'ancien protocole doivent être recréées.

## Historique : édition salon permanent

# Changements — salon permanent / racine

## Fichiers applicatifs modifiés

- `index.html` : accueil/zone de salon, en-tête et liens racine, cache versionné ; suppression des liens de versions historiques.
- `network.js` : cycle de vie salon, invitations, slots, connexion, validation des actions et choix, état par match, rematch, projections publiques, diagnostic intégral séparé, token de reprise.
- `app.js` : configuration locale en écran, accueil, sauvegarde accessible, classement final, actions de revanche et adaptation du journal affiché ; garde contre l'activité des robots pendant l'accueil.
- `ui-rules.js` : laboratoire repliable, paramètres existants réutilisés.
- `ux.js` : guide dépendant également du mode en préparation dans le salon.
- `style.css` : accueil, salon responsive, invitations, liste des places, zone de lancement et classement.
- `assets-map.js` : exemple d'arborescence obsolète retiré (rendu des cartes inchangé).
- `.nojekyll` : publication statique à la racine.

Moteur `engine.js`, `experimental.js`, `variants.js`, `catalogue.js`, `agents.js` et `art.js` identiques bit à bit à l'archive source. Les fichiers d'illustration restent identiques. Les paramètres et presets ne sont pas redéfinis.

## Tests et documentation

- `browser-tests.py` adapté aux nouveaux écrans ; tests de reconnexion et revanche ajoutés.
- `lobby-tests.py`, `static-test.py`, `rtc-test.py` : contrôles supplémentaires.
- `simulation-results.json`, `v08-smoke-results.json` : résultats régénérés.
- `README.md`, `TEST_RESULTS.txt`, `test-logs/` : instructions, limites et sorties de cette campagne.
- Guides historiques conservés sous `references/previous-release/` uniquement. Ne pas suivre leurs anciennes instructions de déploiement.

## Fichiers devenus obsolètes

Aucun fichier moteur à supprimer. Ne pas conserver/recréer les anciennes applications `v2`, `v07`, `historique`, ni l'ancien jeu V1. S'ils sont déjà absents, aucune suppression supplémentaire nécessaire. Ne pas supprimer `assets/`. Les anciens documents de déploiement à la racine (`README_UX.md`, `README_V08.md`, `TEST_RESULTS_UX.txt`, `TEST_RESULTS_V08.txt`) ont été déplacés sous `references/previous-release/`; supprimer les copies anciennes à la racine si elles sont encore présentes. Les tests et références de simulation sont préservés.


## 08-mobile2-export
- `app.js`, `network.js`, `index.html`, `style.css` : export JSON, secours copie et message inline ; pas de changement des règles ni du protocole.
- `export-tests.py` et `test-logs/export-*.log` : tests et non-régression.
- Aucun fichier applicatif à supprimer.

## V0.8 — Score / fin de manche

Voir README_SCORE_WEB.md : sélecteur Avancé, score combiné, fin de manche, paramètres indépendants, politiques des robots, terminologie et tests.
