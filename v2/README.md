# TEMELENS V2 — Ascension & Ancrage · Peer-to-peer

This update is applied to the existing `v2/` directory at the root of the `temelens` repository. It does not modify V1, the V2 rules engine, or the catalogue and art assets.

## Publication

Copy the `v2/` directory from the patch archive into the existing repository, replacing only the five existing files (`index.html`, `app.js`, `style.css`, `build.py`, `README.md`) and adding `network.js`. No build is required for GitHub Pages.

```sh
git add v2/index.html v2/app.js v2/style.css v2/build.py v2/README.md v2/network.js
git commit -m "Add PeerJS multiplayer to Temelens V2"
git push origin main
```

Expected Pages URL: https://yohanobadia.github.io/temelens/v2/

## Play online

- From **Jouer en ligne**, create a room and share the invitation URL or eight-character code.
- Other players open the same version and join the room. The host can add robots, for 2–6 total seats, then start a normal game or an atelier.
- A single authoritative engine runs on the host. Guests receive only the public board, their own hand and trap, legal actions for their own turn, and their own private decisions. Opponents' hands, hidden trap cards, deck order and RNG seed/state are not sent. Remote actions and decisions are validated on the host.
- Reactions, targeted hunts, loot, duels, traps, trades and Resonance use the same engine as the local mode. Choices are routed to the correct participant; guests can respond outside their own turn.
- A disconnected guest can reconnect using the same browser tab/session (including reloading the invitation page). The engine pauses new actions while any human is disconnected; pending decisions are retained on the host and resent. If the browser loses its session token, the reserved seat cannot be reclaimed automatically.
- Keep the host tab open. Closing/reloading it ends the room; there is no host migration or persistent online save. Online export is restricted to the public journal.
- PeerJS 1.5.5 is loaded on demand from jsDelivr, like V1. WebRTC uses PeerJS's default signaling/ICE service. Internet access, signaling availability and compatible NAT/firewall are required; restrictive networks may need a TURN relay (not configured). No dedicated game server is required. The host is trusted and can inspect the complete engine in developer tools; this is not an anti-cheat system.

## Local and offline

Local hot-seat and bot play remain available without loading PeerJS. `node v2/tests.cjs` runs the existing engine regression suite and 100 automated games. `python v2/build.py` produces the standalone HTML (online mode still requires Internet access and a suitable secure web origin; GitHub Pages HTTPS is recommended).

## Verification

The existing engine suite passes 16/16, with 100/100 automatic games completed. Browser integration checks using an asynchronous in-memory PeerJS test double cover a three-participant room, private views, turn authorization, Resonance, remote defensive reaction, bilateral trade, targeted hunt, disconnection/reconnection during a pending choice and resuming play. This environment blocks real WebRTC connectivity; the production PeerJS signaling/ICE path has not been validated. Verify a real two-device session after publishing, ideally from two separate networks.

Future revisions should preserve both local and online modes and add integration tests for new private decisions.

## Correctif playtest (journal et lisibilité)
- Le journal public conserve et affiche tous les événements (ancienne limite : 60 affichés et transmis). Le bouton sous le journal et l'écran de victoire exportent un JSON en un clic.
- En solo contre les robots, l'export inclut les états privés, les actions avant/après, les décisions du moteur, les pioches, les chasses, les vols, les affinités et le catalogue. En multijoueur, l'export est public pendant la partie ; après la victoire, l'hôte (ou le joueur local en hotseat) peut exporter le replay privé complet. Les invités reçoivent uniquement le journal public, jamais les mains adverses.
- Une ancienne sauvegarde conserve son journal existant mais le replay détaillé commence à la reprise (`completeFromSetup: false`). Les informations privées non enregistrées auparavant ne peuvent pas être reconstituées automatiquement.
- Les collections adverses montrent quatre emplacements, les neutralisations et la valeur du prochain monstre, sans prédire les cartes cachées. Brasier indique l'élément et le propriétaire des cibles ; Confluence affiche ses pouvoirs déverrouillés et son expiration.
- Le protocole PeerJS passe à `temelens-v2-p2p-2` : tous les participants doivent recharger la V2 et créer une nouvelle salle après le déploiement. Aucun changement de règle ni de catalogue.
- Validation locale : 16 tests du moteur, 100/100 parties automatiques et test Chromium des nouvelles fonctions, avec contrôle du filtrage de l'observation P2P. Le transport WebRTC réel n'a pas été retesté.
