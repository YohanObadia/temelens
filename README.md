# TEMELENS — Web prototype v1.2.2 (resolution update)

A static bilingual French/English browser implementation of the TEMELENS collection game. The game rules and catalogue are a JavaScript port of the recovered Python v1.1 engine and catalogue, with the latest v1.2 changes. This is a prototype for playtesting with trusted friends, not an anti-cheat or production matchmaking service.

## Play immediately

Open `standalone.html` in a recent browser and choose **Tester en local**. It contains the engine, catalogue, styles, icons, and interface in a single HTML file. Local play works without the internet or an HTTP server. The online mode requires internet access and works best when hosted on HTTPS (such as GitHub Pages). The multi-file source uses ES modules, which browsers may block under `file://`; use `standalone.html` for a double-click launch instead.

## Publish on GitHub Pages

1. Create a GitHub repository, e.g. `temelens-game` (a public repository is the simplest option).
2. Extract the ZIP and upload its contents into the repository root, not into a nested directory. Keep `index.html`, `style.css`, `catalogue.js`, `engine.js`, `app.js`, and `assets/` together. The test and documentation files are optional for hosting.
3. Go to **Settings → Pages → Build and deployment**.
4. Choose **Deploy from a branch**, `main`, and `/ (root)`, then save.
5. Open the published URL shown by GitHub Pages, normally `https://YOUR-USERNAME.github.io/temelens-game/`. No Node build, Python runtime, API key, database, or custom server is required.

Alternatively, upload only `standalone.html`, renamed to `index.html`. The same online features will be available when hosted over HTTPS. This single-file version is generated from the same source.

## Online play

- One player opens the page, enters a name, clicks **Créer une salle en ligne**, and waits for **Salle en ligne**. The room has an eight-character random hexadecimal ID.
- Share **Copier le code** or **Copier le lien**. Friends open the same page, enter a name, and join via the code. An invitation link prefills the room ID.
- The host chooses the game settings and clicks **Lancer la partie** once 2–6 players are connected.
- Each player has their own browser view. Only the active player can perform ordinary actions, but other players can react, consent to deals, pick duel cards, trigger traps, etc. when prompted. A non-active player can also propose an exchange with the active player during the action phase.
- The host must keep their browser tab open. If a guest disconnects, gameplay pauses until they return. The client attempts reconnection; a token stored in the same tab's session storage can reclaim the seat. The host cannot be migrated and refreshing/closing the host loses the game. If a guest loses their tab session entirely, a running room cannot restore their seat. There is no persistence or spectator mode.

### Serverless architecture: precise meaning

GitHub Pages serves static assets only. PeerJS (pinned browser CDN release 1.5.5) connects the host and guest browsers with WebRTC data channels using its public cloud signaling service. The signaling service maps peer IDs and negotiates connections. STUN/TURN infrastructure can be involved in establishing or relaying WebRTC connections; restrictive networks may need a relay and can fail without a suitable one. No custom backend is deployed or stores game state. Automatic joining with a short ID is not possible with a strictly zero-infrastructure web page, because peers need a way to discover one another. The offline local mode does not load PeerJS at all.

The host is authoritative: it owns the deck, rules, random generator, and all private data, and validates every action and response against the rules. Guests receive only their filtered observation and their own legal decisions. Duel selections are not disclosed before both have selected. Ordinary peer-to-peer clients cannot inspect opposing hands through the transmitted state, but the host can inspect game memory, and a determined player could infer information through timing or game events. This is not a competitive anti-cheat system. The optional fixed seed is not sent to guests.

See https://peerjs.com/client/faq and https://peerjs.com/client/api/peer for the transport's behavior. Public signaling, CDN, STUN/TURN and GitHub availability are outside this project's control.

## Default rules

| Setting | V1.2 |
| --- | --- |
| Players | 2–6 |
| Tower | 15 elemental tiles plus start (balanced shuffled elements) |
| Deck | 60 monsters + 60 powers (variant C doubles all V1.1 action copies) |
| Card identities | 20 monsters + 23 powers |
| Starting hand | 6; the randomly selected first player has 5 |
| Normal draw | 1 each turn, from deck or top discard |
| Recycle | optional 1:1, maximum once per turn; deck or previous top discard |
| Collection progression | cumulative 0 / 1 / 2 / 4 / 7 per element |
| Duels | 1 free per active turn, on shared elemental tile |
| Trades | enabled; gifts, requests, consent; active player involved |
| Traps | 1 per player, bluff enabled, optional triggering, pre-trigger negotiation |

For recycle-to-discard, the previously visible top is taken before the sacrifice is put down. The sacrifice is never the card directly recovered. For ordinary deck draws, if the draw pile is exhausted, the discard is reshuffled, as in the Python engine. A sacrifice can re-enter this reshuffled deck. Powers which draw cards use the normal draw pile, not the top-discard option. The rule engine allows multiple legal actions in a turn, with the configured caps on recycling and free duels.

The lobby exposes all parameters listed above plus custom progression, explicit tile sequence, random seed, starting player penalty, number of normal draws, multiplier for powers, recycle cost/limit, free-duel limit, and toggles for exchanges, discard draws, traps, bluff and trap negotiation. The first player is randomly selected. The default configuration is restored with the reset button.

## Interface

Select one or more cards in your hand. The engine provides legal operations for the selection. Select distinct monsters of the same element to collect them in a single movement. Select a power to see its legal targets and available enhanced effects. Select a card to set a trap (when bluffing is enabled) or recycle. Select a monster of the proper element to reactivate a neutralized monster. Use the duel button when a compatible opponent shares your tile, and the trade button to propose a consensual exchange. The discard catalogue is public; opponents' hands and trap types are hidden. The complete card catalogue and quick rules are available from the top bar.

The interface, cards, rules, decisions and resolution history are available in French and English. Choose FR or EN in the header at any time. Language is local to each browser; mixed-language rooms share the same gameplay IDs. Creature names remain unchanged. Each element has an original SVG icon and color; power cards with no element use the neutral icon. There are no separate monster illustrations in this initial prototype. Trade and trap promises can be negotiated verbally alongside the game; the app implements card transfer consent, not a binding future promise or voice/text chat.

## Resolution playback and audit history (v1.2.2)

The **Résolution** panel shows the current event in order. Each browser independently selects its preferred speed (default: **Animée**; preference saved locally when storage is available):

- **Instantanée**: jump straight to the latest state, with the full history retained.
- **Animée**: short card reveals and token movements, approximately 420 ms per event and 550 ms for a move. Reduced-motion system preferences disable visual movement effects.
- **Pas à pas**: click **Étape suivante** to display the next event, or **Tout afficher** to skip to the latest state. The same skip button is available during animated playback.

The game engine is not delayed by presentation timers. A browser cannot send a new game action or required decision until its own playback has caught up; other browsers can have different speeds. Real decisions (e.g. trap triggers, reactions, trades, duel choices) still require the appropriate player to respond. In local mode the normal privacy handoff is maintained. The tower reflects intermediate movements and trap markers; hands, collections, affinity totals and other game controls synchronize to the latest authoritative state when playback catches up. Playback is a presentation of events, not a fully rewindable simulation.

The **Journal** groups every top-level action with its consequences in chronological order within each expandable group; the newest action appears first. Explanations include collection thresholds, affinity calculation and required threshold, enhanced effects, targets, duel results/rewards, trap activation or decline, bluff and cancellation, and movement before/after. The history is retained for the entire browser session, not truncated to 300 events. **Exporter mon journal** downloads a JSON copy of the events visible to that player, including their private information. **Exporter public** excludes private draw, theft and trade details for sharing playtest feedback. The exports contain current positions and rule configuration (seed omitted); neither is a savegame or a deterministic replay file. Refreshing or closing the host still loses the session.

For larger histories, the host splits state messages into bounded chunks and the guest reconstructs them; state is still filtered per recipient. All players should use this updated version: a new room protocol namespace prevents mixing old and new builds. Existing rooms cannot be migrated. The Temelens branding uses a new PeerJS room-ID namespace, storage keys and history export format identifier; use the same branded build on all devices. The game rules and version remain unchanged.

## Source map

- `index.html` — screen markup and structure
- `style.css` — responsive layout and card styling
- `catalogue.js` — physical deck counts, all 43 card definitions, effects and display descriptions
- `engine.js` — asynchronous authoritative rules engine, legal action enumeration, filtered observations, card conservation, seeded shuffle, rollback
- `app.js` — room/PeerJS transport, game UI, decisions, local hot-seat mode
- `assets/` — logo and six element icons (SVG)
- `build-standalone.py` — combines the static files into `standalone.html` (Python standard library only, not required to run the game)
- `tests/engine.test.js` — Node's built-in test runner
- `tests/browser_smoke.py` — offline Chromium UI and simulated-peer integration tests (requires Playwright and Chromium)
- `tests/resolution_browser.py` — Chromium tests for manual/animated playback, movement, export privacy, skip, and hot-seat handoff
- `test-results.txt`, `browser-test-results.txt`, `resolution-test-results.txt` — test output for this build

## Development and verification

Run `npm test` with Node.js 18 or later (no npm install necessary). For the multi-file development site, run `python3 -m http.server 8000` and open `http://localhost:8000`. Regenerate the standalone after source changes with `python3 build-standalone.py`.

The engine suite covers the 23 card effects, collection and affinity, hidden information, recycling, trap chaining/negotiation, duels, consent, victory resolution, and invalid decision rollback. It also runs 100 automated technical games with simple agents, not balance-testing agents. Browser tests exercise local gameplay, manual/animated playback, and online host/guest messaging using an in-memory PeerJS-compatible test transport. These do not validate internet signaling, ICE, NAT traversal, or live multi-device behavior. The first real deployment should be tested on two separate devices/networks.

## Porting decisions and limitations

- JavaScript uses a seeded Mulberry32 RNG, not Python's Mersenne Twister. Equal seeds reproduce a web game but will not produce the same shuffle as Python.
- The original decision callbacks are asynchronous in the browser so that remote players can respond. The state is held until the required choices are made; no automatic timeout/pass is imposed. If someone stops responding, the game waits.
- The V1.1 Python engine was retrieved as text from the original project, rather than as an executable archive; the browser engine is a reimplementation of those mechanics, not the Python engine itself. It has not been run against the original Python test suite for exact cross-engine equivalence.
- The v1.2 defaults were recovered from the most recent design conversation. Card descriptions are concise UI paraphrases of the original mechanical definitions. No rule balancing was changed beyond the recovered v1.2 settings.
- Real public PeerJS signaling was not accessible for an end-to-end network test in the build environment. The two-player UI and message protocol were tested with a substitute transport. The real transport uses the public PeerJS service and can be affected by connectivity, mobile background suspension, or service changes.

## V1.2.2 — Card controls and bilingual interface

- Select a creature and use the prominent Collect button; the preview shows the cumulative threshold and movement before committing. Distinct creatures of the same element may be selected together.
- Select a power and use Play power. Normal and enhanced options are separate, with target/direction selectors when required. Disabled actions remain visible with a reason (affinity, unavailable target, reaction timing, duplicate creature). Cards have availability labels on the active turn.
- Clicking a different power or incompatible creature switches the selection by default. Enable Multi-select to select unrelated cards for multi-card recycling or trades. Recycle, trap, duel and trade controls remain separate; End turn is last.
- FR/EN is a per-browser preference. Engine event strings carry both languages and retain the same audience filter. Exported history uses the selected language and retains bilingual text; no hidden cards are newly exposed. Custom player names are preserved.
- The room namespace changed to `temelens-v12r3`; every participant needs this release. No game rules or balance defaults changed.
- Run `npm test`, `python tests/browser_smoke.py`, `python tests/resolution_browser.py` and `python tests/bilingual_browser.py` for regression coverage. Live PeerJS/WebRTC still requires a real-device test.
