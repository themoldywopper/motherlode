# MOTHERLODE ⛏️

A web game about digging for rare answers. You get a prompt ("Name a fruit"), 25 seconds and one answer. The rarer it is, the deeper your digger goes. Seven prompts make one dig.

**Putting it online? Read [SETUP.md](SETUP.md).** It is written for complete beginners.

## Try it now
Install Node.js 22 or newer, open a terminal in this folder and run `npm start`, then open <http://localhost:5173>.

## What is inside
| Folder | What it is |
|---|---|
| `public/` | The website. Plain HTML, CSS and JavaScript modules, no framework |
| `public/js/world` | The underground world and its effects (flat pixel art, drawn by code) |
| `public/js/cosmetics` | The shop catalogue and the pixel-art diggers |
| `public/js/audio` | Every sound and the music, synthesised live |
| `public/js/engine` | Answer matching, rarity tiers and coins, shared with the server |
| `public/js/net` | Accounts, saving and multiplayer client |
| `functions/` | The multiplayer referee: timer, answers and scores are decided only here |
| `library/` | The questions, packed. `stats.json` has the totals, `fixes.json` takes accepted reports |
| `tools/library/` | Scripts that built the library from open data, the checker and the generator |
| `tests/` | Simulated players, rule attacks and the no-repeat proof |
| `database.rules.json` | Security rules (generated from the shop prices by `tools/make-rules.mjs`) |

## The library today
3,598 questions, 1,410,200 answers and 377,690 aliases (counted per question; `library/stats.json` has the current totals), plus 384 in reserve. That is 236 endless digs, 118 daily digs and 160 multiplayer matches before anyone runs out.

**Only easy questions.** Prompts should be things anyone can answer in seconds ("a food people often put ketchup on"). There are no questions about years, birthdays or dates. `tools/library/gate.mjs` holds the rules, and the weekly growing script obeys them too. `tools/library/easy.mjs` laid out the current library from the lists in `tools/library/easy/`: hand-picked questions, 298 new ones and the most obvious answers for about 1,600 prompts. `library/rota.json` says which digs come first and which older digs are retired (they keep their number but are empty).

**Famous answers score low.** `tools/library/rank.mjs` keeps well-known films, people, songs and games near the top of every list, so "Iron Man" is Topsoil.

## Commands
| Command | Does |
|---|---|
| `npm start` | Runs the site on your computer |
| `npm run deploy` | Puts everything online (Blaze plan) |
| `npm run deploy:free` | Puts everything except multiplayer online (free plan) |
| `npm run library:check` | Checks the whole library |
| `npm run library:grow` | Adds new questions if a vault is running low (`-- --force 2100` adds that many now) |
| `npm test` | Runs all tests (first `npm install` in `tests/` and `functions/`) |

## How rarity works
Every answer list is sorted from most to least commonly thought of, using open popularity signals: word frequency, population, how often an article is mentioned, ratings, votes, games played. The position in that order decides the tier:

| Find | Metres |
|---|---|
| Topsoil | 15–45 |
| Pay Dirt | 80–150 |
| Silver Seam | 200–320 |
| Geode | 420–600 |
| Fire Opal | 750–950 |
| Motherlode | 1,200 |

## Autocorrect
The same rules run in the browser and on the server (`public/js/engine/match.js`).
1. Capitals, spaces, accents, punctuation, "the", plurals and British/American spelling never matter. A match locks in at once.
2. Otherwise the closest name or alias is **suggested**: up to 4 letters typed forgives no wrong letters, 5 to 7 forgives one, 8 or more forgives two. Part of an ordinary phrase is suggested the same way ("armpit" → "Armpit hair").
   Names are easier: one part is enough and locks in at once. "James" counts as the best-known James on the list. In everyday questions a kind of something counts too ("steak knife" is a knife).
3. Digging again confirms the suggestion, typing something else drops it, and running out of time confirms it.
4. A different real word is not treated as a typo.

## Never the same question twice
Questions are packed into digs of seven, and every question in play exists in exactly one dig. The digs are split into three separate vaults (endless, daily, multiplayer), so one mode can never repeat another. A dig is booked on the account **before** its first prompt is shown, and the database rules allow each booking only once, so two devices can never get the same one. Multiplayer picks a dig that is new to everyone in the match, and books it for all of them.

## Licences
Code: MIT (see `LICENSE`). Question library: CC BY-SA 4.0, because it builds on Wikipedia and other share-alike data (see `LICENSE-LIBRARY.md`). Font: a fan-made Minecraft-style pixel font by Idrees Hassan, SIL Open Font License. MOTHERLODE is not connected with Minecraft, Mojang or Microsoft.
