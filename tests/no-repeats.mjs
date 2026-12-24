// Proof that nobody ever gets the same question twice: hundreds of simulated games in every mode, on several devices,
// with the real pack picker, the real booking rule (each dig can be booked once per account) and the real referee.
//   node tests/no-repeats.mjs [games=1000] [players=48]
import fs from 'node:fs'; import path from 'node:path'; import { published } from '../tools/library/open.mjs'; import { promptKey, rng } from '../tools/library/core.mjs'; import { pickUnseen } from '../public/js/engine/packs.js'; import { MODES } from '../public/js/engine/tiers.js';
import { createReferee } from '../functions/referee/referee.js'; import { memoryStore } from '../functions/referee/store.js'; import { openLibrary } from '../functions/referee/library.js';
const GAMES = +process.argv[2] || 1000, PLAYERS = +process.argv[3] || 48, rand = rng(2026), pick = a => a[Math.floor(rand() * a.length)];
const packs = new Map(); let count = { s: 0, d: 0, a: 0 }; for (const { pack, q } of published(path.join(import.meta.dirname, '../library'), undefined, true)) { if (!packs.has(pack)) { packs.set(pack, []); count[pack[0]] = Math.max(count[pack[0]], +pack.slice(1)); } packs.get(pack).push([q.id, promptKey(q.p, q.word), q.p]); }
const rota = JSON.parse(fs.readFileSync(path.join(import.meta.dirname, '../library/rota.json'))), early = id => +id.slice(1) >= rota.solo.first[0]; let everyday = 0, soloN = 0; let now = Date.UTC(2026, 11, 24, 6); const clock = () => now, store = memoryStore(clock), library = openLibrary(), ref = createReferee({ store, library, clock, random: rand });
const people = Array.from({ length: PLAYERS }, (_, i) => ({ uid: 'player' + String(i).padStart(3, '0'), ids: new Set(), texts: new Set(), devices: [new Set(), new Set()], games: 0 })), byMode = {}; let repeats = 0, shown = 0, raceLost = 0;
for (const p of people) await store.update({ [`users/${p.uid}/name`]: 'P' + p.uid.slice(-3), [`users/${p.uid}/createdAt`]: 1 });
function show(p, pack, mode) { for (const [id, text, prompt] of packs.get(pack)) { shown++; if (p.ids.has(id) || p.texts.has(text)) { repeats++; console.log('REPEAT', p.uid, mode, pack, prompt); } p.ids.add(id); p.texts.add(text); } p.games++; byMode[mode] = (byMode[mode] || 0) + 1; }
const book = async (uid, pack) => (await store.tx(`seen/${uid}/${pack}`, cur => cur === null ? now : undefined)).committed; // what the database rule enforces
const fresh = async (p, d) => { p.devices[d] = new Set(await store.keys(`seen/${p.uid}`, '')); return p.devices[d]; };
async function solo(p, d, stale) { const seen = stale ? p.devices[d] : await fresh(p, d); for (let t = 0; t < 40; t++) { const id = pickUnseen('s', count.s, [seen], rand, 24, rota.solo); if (!id) return 'out'; if (await book(p.uid, id)) { soloN++; if (early(id)) everyday++; seen.add(id); show(p, id, 'solo'); return id; } raceLost++; seen.add(id); } }
async function finish(id, uids) { for (let guard = 0; guard < 40; guard++) { const pub = await store.get(`matches/${id}/pub`); if (!pub || pub.phase === 'done' || pub.phase === 'dead') return pub; now = Math.max(now + 200, (pub.wake || pub.until) + 1); await ref.handle(uids[0], 'tick', { matchId: id }); } }
// Some players had already played older digs before the everyday ones arrived: their questions must not come back in the new digs.
for (const p of people.slice(0, 30)) for (let i = 0; i < 12; i++) for (const [v, r] of [['s', rota.solo], ['a', rota.arena]]) { const [a, b] = pick(r.off), id = v + (a + Math.floor(rand() * (b - a + 1))); if ((packs.get(id) || []).some(([q, t]) => p.ids.has(q) || p.texts.has(t))) continue; /* the older version kept such digs apart too */ if (await book(p.uid, id) && packs.has(id)) show(p, id, 'before the update'); }
let games = 0, day = 1, out = 0;
while (games < GAMES) {
  now += 45e3; const r = rand();
  if (r < 0.34) { await solo(pick(people), rand() < 0.5 ? 0 : 1, false); games++; }
  else if (r < 0.42) { const p = pick(people); await fresh(p, 0); await fresh(p, 1); await Promise.all([solo(p, 0, true), solo(p, 1, true)]); games += 2; } // same account, two devices, same moment
  else if (r < 0.5) { if (day <= count.d) for (const p of people) if (rand() < 0.4 && await book(p.uid, 'd' + day)) { show(p, 'd' + day, 'daily'); games++; } day++; }
  else { // multiplayer, sometimes with rematches
    const mode = pick(Object.keys(MODES)), M = MODES[mode], group = [...people].sort(() => rand() - 0.5).slice(0, M.players), uids = group.map(p => p.uid); let id = null;
    if (rand() < 0.5) { const { code } = await ref.handle(uids[0], 'createRoom', { mode }); for (const u of uids.slice(1)) await ref.handle(u, 'joinRoom', { code }); const online = {}; for (const u of uids) online[`rooms/${code}/online/${u}`] = true; await store.update(online); id = (await ref.handle(uids[0], 'startRoom', { code })).matchId; }
    else { for (const u of uids) { const x = await ref.handle(u, 'queue', { mode }); if (x.matchId) id = x.matchId; } }
    for (let again = 0; id && again < 3; again++) {
      const m = await store.get('matches/' + id), here = {}; for (const u of uids) here[`matches/${id}/pub/online/${u}`] = true; await store.update(here); for (const p of group) show(p, m.srv.pack, mode); games++; await finish(id, uids);
      if (rand() < 0.55) { id = null; break; } let next = null; for (const u of uids) { now += 400; const x = await ref.handle(u, 'rematch', { matchId: id }); if (x.matchId) next = x.matchId; } if (!next) { console.log('rematch did not start', mode); repeats++; } id = next; if (again === 2 && id) { const m2 = await store.get('matches/' + id); for (const p of group) show(p, m2.srv.pack, mode); for (const u of uids) await ref.handle(u, 'leaveMatch', { matchId: id }).catch(() => {}); }
    }
  }
}
const most = Math.max(...people.map(p => p.games)); console.log(`Library: ${[...packs.keys()].filter(k => k[0] === 's').length} endless digs, ${count.d} daily digs, ${[...packs.keys()].filter(k => k[0] === 'a').length} multiplayer digs\nGames played: ${games} (${JSON.stringify(byMode)} player-games)\nPlayers: ${PLAYERS}, busiest player: ${most} games\nQuestions shown: ${shown}\nTwo devices tried to book the same dig: ${raceLost} times, refused every time\nEndless digs that were everyday ones: ${everyday} of ${soloN}\nRepeats: ${repeats}`);
// Running out: a player who has had everything is told so, never given a repeat.
{ const p = people[0]; const all = {}; for (let i = 1; i <= count.s; i++) all[`seen/${p.uid}/s${i}`] = 1; for (const a of library.ids) all[`seen/${p.uid}/${a}`] = 1; await store.update(all); const s = await solo(p, 0, false); let code = ''; now += 6e4; try { const { matchId } = await ref.handle(p.uid, 'queue', { mode: '1v1', fill: true }); code = 'got ' + matchId; } catch (e) { code = e.code; } console.log(`Everything used up → endless: "${s}", multiplayer: "${code}"`); if (s !== 'out' || code !== 'out-of-questions') { console.log('Running out is not handled'); process.exit(1); } }
if (repeats) process.exit(1); console.log('PASS: zero repeats');
