# Telemens V2 — migration V0.8 adaptative

## Sources et priorité
- Web : `Telemens_V2_Trois_Modes.zip` (conservé sous `v07/`, en plus du dossier `historique/` déjà présent).
- Python : `Telemens_V08_Agents_Adaptatifs.zip` / sources `v08.py`, `adaptive.py`, `evolution.py`, `sim.py`, `catalogue.py`, tests et spécifications associées. Les presets Python sont copiés dans `python_presets_v08.json`, les définitions dans `catalogue_v08.json` et les spécifications dans `references/`.
- Dernier arbitrage : `all_normal_first_two` + `first2`, et non les premiers candidats V0.8 ou le premier catalogue V0.7.

## Presets
| Règle | Découverte | Avancé |
|---|---|---|
| Hauteur | 15 | 25 |
| Ascension | D3 | D3 |
| Conversion initiale | oui | oui |
| Matériel | 30 espèces, 75 créatures, 60 pouvoirs | identique |
| Collection | K1, 4 distinctes | K2, 4 distinctes, remplacement |
| Compétences | C0 | C3, V0.8 |
| Pose | E0 | E2b, espèces spéciales |
| Hybrides et Résonance | non | oui |
| Combat | libre | libre |
| Force inverse / rareté / restriction | non | non |
| Réactions Roche sur tiers | normales et renforcées | identique |
| Bonus Roche | première protection renforcée effective de chaque protecteur par tour individuel : deux pouvoirs, à la place du remboursement classique | identique |
| Butin Feu | première attaque renforcée effective : créature Feu + pouvoir | identique |
| Traque | inactive | duel imposé sans limite de portée, initiateur Feu, défenseur libre |
| Ferveur | inactive | +1 |
| Élan / Gardien / Reconstruction | inactifs | +2 / seuil 3 / seuil 3 |
| Défense productive native, Purification sur autrui | désactivées | désactivées |
| Spécialistes robots | First 2 | First 2 |

Chaque élément conserve 15 créatures réparties en 4 standards, 3 combattants, 2 exemplaires de chacune des 4 espèces à compétence. Les ID historiques 0–42 sont conservés ; les nouvelles espèces sont 100–109. Le catalogue historique de 60 créatures reste sélectionnable. Les nouvelles espèces utilisent le rendu vectoriel générique élémentaire du jeu ; leurs illustrations définitives ne sont pas incluses.

## Règles
Le moteur existant conserve les quotas, les réactions, les échanges, les pioches séparées, les pièges, la chasse, les duels et la résolution différée. Les 20 compétences V0.8 ont des hooks réels : Butin, Traque, Cendres, Ferveur ; Courant, Marée, Reflux, Escale ; Semence, Greffe, Symbiose, Compost ; Élan, Gardien, Reconstruction, Fortification ; Étincelle, Impulsion, Relais, Surcharge. Les seuils comptent les espèces actives et non le terrain. Le remplacement ne rapporte ni progression, ni ancrage, ni bonus de collection. En K3, la progression de collection s'arrête à quatre ; l'affinité pour les pouvoirs est plafonnée à quatre, hors terrain. Les compétences ne sont pas limitées globalement. Les options historiques C0/C1/C2/C3, A0/D2/D3, E0/E1/E2a/E2b/E3/E4/E5 restent accessibles selon compatibilité. Le bonus Roche ne récompense jamais une défense normale. Les effets et remboursements classiques des réactions renforcées suivantes sont conservés. Le compteur se renouvelle au changement de joueur actif. Les règles et le catalogue figurent dans le replay intégral.

## Agents
First2, First3, First4, flexible et historique ; préférence de synergie désactivable. Même logique de valorisation du second élément que le code adaptatif Python (main propre, espèces posables, coûts, affinités, information publique et horizon). Le premier moteur continue à être valorisé, le pivot est mémorisé et le second élément réévalué. Les profils mono, les paires et plusieurs triples sont disponibles, ainsi que les profils historiques. La recherche sélective avancée anticipe jusqu'à cinq actions ; le niveau simple utilise une évaluation locale. Les trajectoires JS ne sont pas une reproduction exacte des politiques Python, et les effets cachés, réactions et tirages futurs ne sont pas simulés exhaustivement. Pas de nouvelle campagne d'équilibrage ; les parties automatisées sont des tests techniques.

## Différences / limites
- Les fixtures différentielles Python/JS sont les 14 scénarios historiques V0.7. Les 24 nouveaux tests JS couvrent les nouvelles mécaniques, mais ne constituent pas une démonstration de parité complète V0.8. Générateurs RNG différents et choix humains asynchrones. Le moteur web traite les réactions dans l'ordre de choix humain (victime puis tiers), le simulateur Python choisit parmi les scores candidats. La politique de négociation et le planificateur ne sont pas strictement identiques.
- Les variantes historiques Python à 4 espèces/75 cartes (`deck75_control`), les sélecteurs `new_elements`/`old_skill_ids` par espèce et les variantes de défense productive 1–6 et 9 ne sont pas transposés individuellement. Défense productive native 7/8 disponible ; anciennes compétences globales disponibles. Les variantes rémunérant les protections normales ne sont pas proposées conformément à la dernière décision utilisateur. Purification d'autrui reste une option web expérimentale, sans nouvelle récompense. Les autres paramètres d'expérience Python ne sont pas tous exposés dans l'interface (voir presets de référence).
- P2P : tests hôte/invité via transport simulé, pas de connexion WebRTC réelle. Presse-papier via shim Chromium ; à vérifier sur GitHub Pages. Tous les joueurs doivent recharger le site et créer une nouvelle salle (protocole V0.8 distinct). Les anciennes sauvegardes ne sont pas migrées vers une nouvelle partie V0.8 ; les versions historiques gardent leurs propres clés.
- Les textes de cartes et les nouveaux choix sont intégrés dans l'interface ; la documentation de référence décrit les variantes Python. Pas de nouvelle illustration spécifique à chaque espèce, pas de déploiement effectué.

## Reproduction
Node.js récent : `node tests.cjs`, `node experimental-tests.cjs`, `node modes-tests.cjs`, `node parity-tests.cjs`, `node v08-tests.cjs`, `node v08-smoke.cjs`. `python browser-tests.py` nécessite Playwright et Chromium. Les sorties de la dernière exécution sont dans `test-logs-v08/` ; `v08-smoke-results.json` contient les 20 parties et graines. Les anciens rapports et résultats V0.7 sont conservés pour référence, ne pas les confondre avec les résultats V0.8.

## Déploiement
Extraire à la racine du dépôt. Remplacer les fichiers `v2/` fournis. V1 inchangée. `git add v2/ && git commit -m "Migrate V2 to V0.8 adaptive" && git push origin main`. Nouvelle V2 à `/temelens/v2/`, précédente V0.7 à `/temelens/v2/v07/`, historique plus ancien à `/temelens/v2/historique/`.
