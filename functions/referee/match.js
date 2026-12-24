// The match state machine: plain functions that change a match object. No network, no clock of its own.
import { judge, answerName } from '../engine/match.js'; import { strictKey } from '../engine/normalize.js'; import { tierOf, metresOf, coinsForDig, MODES, ROUNDS } from '../engine/tiers.js'; import { planBot } from './bots.js';

export const TIMING = { intro: 4000, question: 25000, grace: 400, reveal: 6500, big: { 4: 1400, 5: 3200 }, away: 6000, dead: 60000, gone: 20000, queueStale: 30000, fillAfter: 8000 };
export const FAST = { intro: 250, question: 1600, grace: 150, reveal: 350, big: { 4: 80, 5: 180 }, away: 500, dead: 6000, gone: 900, queueStale: 4000, fillAfter: 500 };
export const WIN_BONUS = 60, DRAW_BONUS = 30;

const isMap = o => o && typeof o === 'object';
export const humansOf = p => Object.keys(p.players).filter(u => !p.players[u].bot);
/** Gone for good (left) or without a connection for `ms`. */
export const isGone = (m, uid, now, ms) => !!m.pub.left?.[uid] || (!m.pub.players[uid].bot && m.pub.online?.[uid] !== true && now - (m.pub.away?.[uid] || m.at) > ms);

export function newMatch({ id, mode, players, packId, now, timing, room = null, notice = null }) {
  const M = MODES[mode], pub = {
    id, mode, pack: packId, teams: M.teams, players: {}, phase: 'intro', round: -1, startsAt: now, until: now + timing.intro, wake: now + timing.intro, depth: {}, teamDepth: {}, rounds: ROUNDS, seconds: timing.question / 1000,
  };
  M.teams.forEach(t => { pub.teamDepth[t] = 0; });
  players.forEach((p, i) => { pub.players[p.id] = { name: p.name, team: p.team, slot: i, equip: p.equip, ...(p.bot ? { bot: true } : {}) }; pub.depth[p.id] = 0; if (p.bot) (pub.online ||= {})[p.id] = true; });
  if (notice) pub.notice = notice;
  return { at: now, pub, srv: { pack: packId, ...(room ? { room } : {}) } };
}

function openRound(m, round, now, cx) {
  const p = m.pub, q = cx.library.pack(m.srv.pack).q[round];
  Object.assign(p, { phase: 'question', round, startsAt: now, endsAt: now + cx.timing.question, until: now + cx.timing.question + cx.timing.grace, prompt: q.p, cat: q.c, qid: q.id, locked: null, reveal: null, examples: null });
  m.srv.now = {}; m.srv.bots = {}; m.srv.maybe = null;
  for (const id of Object.keys(p.players)) if (p.players[id].bot && !p.left?.[id]) m.srv.bots[id] = planBot(q, now, cx.timing.question, cx.random);
  setWake(m);
}
function setWake(m) {
  const p = m.pub; let w = p.until; if (p.phase === 'question') for (const [id, b] of Object.entries(m.srv.bots || {})) if (b.at && !p.locked?.[id]) w = Math.min(w, b.at);
  p.wake = w;
}
function lock(m, uid, entry) { (m.srv.now ||= {})[uid] = entry; (m.pub.locked ||= {})[uid] = true; }
function moveBots(m, now, cx) {
  let moved = false; const p = m.pub, q = cx.library.pack(m.srv.pack).q[p.round];
  for (const [id, b] of Object.entries(m.srv.bots || {})) if (b.at && b.at <= now && !p.locked?.[id]) { lock(m, id, { i: b.i, at: b.at }); moved = true; }
  // Nobody wants to wait for a bot: once every person is done, the bots hurry up.
  const people = humansOf(p).filter(u => !isGone(m, u, now, cx.timing.away));
  if (people.length && people.every(u => p.locked?.[u])) for (const b of Object.entries(m.srv.bots || {})) if (!p.locked?.[b[0]] && !b[1].rush) { b[1].rush = true; if (b[1].at) b[1].at = Math.min(b[1].at, now + Math.round(cx.timing.question * (0.03 + 0.05 * cx.random()))); moved = true; }
  return moved && !!q;
}
/** The round can end early when nobody who is still here has something left to do. */
function allDone(m, now, cx) {
  const p = m.pub, here = humansOf(p).filter(u => !isGone(m, u, now, cx.timing.away)); if (!here.length) return Object.keys(p.players).every(u => p.locked?.[u]);
  return here.every(u => p.locked?.[u]) && Object.entries(m.srv.bots || {}).every(([id, b]) => p.locked?.[id] || !b.at);
}
function closeRound(m, now, cx) {
  const p = m.pub, q = cx.library.pack(m.srv.pack).q[p.round], n = q.a.length, got = (m.srv.now ||= {}), reveal = {}, first = {};
  for (const [uid, g] of Object.entries(m.srv.maybe || {})) if (!got[uid] && !p.left?.[uid]) got[uid] = g; // time ran out on an open suggestion: it counts
  const order = Object.keys(p.players).sort((a, b) => (got[a]?.at ?? Infinity) - (got[b]?.at ?? Infinity) || p.players[a].slot - p.players[b].slot);
  for (const uid of order) {
    const g = got[uid], team = p.players[uid].team; if (!g) { reveal[uid] = { tier: -1, metres: 0 }; continue; }
    const k = team + ':' + g.i, dup = !!first[k], metres = dup ? 0 : metresOf(g.i, n); first[k] = true;
    reveal[uid] = { text: g.text || answerName(q, g.i), answer: answerName(q, g.i), tier: tierOf(g.i, n), metres, ...(dup ? { dup: true } : {}) };
    p.depth[uid] = (p.depth[uid] || 0) + metres; p.teamDepth[team] = (p.teamDepth[team] || 0) + metres;
  }
  // A taste of what was still down there.
  const said = new Set(Object.values(got).map(g => g.i)), rare = []; for (let k = 0; k < 24 && rare.length < 3 && n > 3; k++) { const i = Math.floor(n ** (0.62 + 0.38 * cx.random())) - 1; if (i > 0 && i < n && !said.has(i)) { said.add(i); rare.push({ answer: answerName(q, i), tier: tierOf(i, n) }); } }
  p.examples = rare.sort((a, b) => b.tier - a.tier); p.reveal = reveal; (m.pub.log ||= [])[p.round] = reveal; p.phase = 'reveal';
  const top = Math.max(...Object.values(reveal).map(x => x.tier)); p.until = now + cx.timing.reveal + (cx.timing.big?.[top] || 0); p.wake = p.until; // big finds get time for their celebration
}
const tiersOf = (p, uid) => Array.from({ length: ROUNDS }, (_, r) => { const x = p.log?.[r]?.[uid]; return !x || x.dup || x.tier === undefined ? -1 : x.tier; });
export function finish(m, now, forfeit = false) {
  const p = m.pub, alive = t => Object.keys(p.players).some(u => p.players[u].team === t && !p.left?.[u]);
  const teams = p.teams.filter(alive), field = teams.length ? teams : p.teams, best = Math.max(...field.map(t => p.teamDepth[t] || 0)), top = field.filter(t => (p.teamDepth[t] || 0) === best), played = (p.log || []).filter(isMap).length;
  const winner = top.length === 1 ? top[0] : 'draw', coins = {}; m.srv.tiers = {};
  for (const u of humansOf(p)) {
    const t = tiersOf(p, u), out = !!p.left?.[u]; m.srv.tiers[u] = t.map(x => x < 0 ? '-' : x).join('');
    const bonus = played < 3 || out ? 0 : winner === 'draw' ? DRAW_BONUS : winner === p.players[u].team ? WIN_BONUS : 0; coins[u] = out ? 0 : Math.min(700, coinsForDig(t, p.mode) + bonus);
  }
  p.phase = 'done'; p.endedAt = now; p.until = now; p.wake = null; p.result = { winner, coins, ...(forfeit ? { forfeit: true } : {}) };
}
/** Moves the match on if its time has come. Returns true when something changed. */
export function advance(m, now, cx) {
  const p = m.pub; if (p.phase === 'done' || p.phase === 'dead') return false;
  if (now > p.until + cx.timing.dead) { p.phase = 'dead'; p.endedAt = now; p.wake = null; return true; } // nobody was here for a minute
  if (p.phase === 'intro') { if (now < p.until) return false; openRound(m, 0, now, cx); return true; }
  if (p.phase === 'reveal') { if (now < p.until) return false; if (p.round >= ROUNDS - 1) finish(m, now); else openRound(m, p.round + 1, now, cx); return true; }
  const moved = moveBots(m, now, cx); if (now >= p.until || allDone(m, now, cx)) { closeRound(m, now, cx); return true; }
  if (moved) setWake(m); return moved;
}
/** One typed answer. Returns {out, changed}. The tier is never revealed here.
 *  A typo or half a name comes back as "maybe" with the answer we think was meant: sending that answer confirms it, sending something else drops it,
 *  and running out of time confirms it. last = sent by the player's screen as the clock hit zero, so there is no time left to ask. */
export function answer(m, uid, round, text, now, cx, last = false) {
  const p = m.pub; if (p.phase !== 'question' || p.round !== round) return { out: { status: 'late' }, changed: false };
  if (now > p.endsAt + cx.timing.grace) return { out: { status: 'late' }, changed: advance(m, now, cx) };
  if (p.locked?.[uid]) return { out: { status: 'locked', answer: m.srv.now?.[uid] ? answerName(cx.library.pack(m.srv.pack).q[round], m.srv.now[uid].i) : '' }, changed: false };
  if (p.left?.[uid]) return { out: { status: 'late' }, changed: false };
  const q = cx.library.pack(m.srv.pack).q[round], open = m.srv.maybe?.[uid], typed = String(text).trim().slice(0, 60);
  const take = (i, said) => { lock(m, uid, { i, at: now, text: said }); if (m.srv.maybe) delete m.srv.maybe[uid]; setWake(m); advance(m, now, cx); return { out: { status: 'ok', answer: answerName(q, i) }, changed: true }; };
  if (open && strictKey(answerName(q, open.i)) === strictKey(text)) return take(open.i, open.text);
  const v = judge(q, text, { realWords: cx.library.realWords });
  if (v.status === 'ok' || (v.status === 'maybe' && last)) return take(v.index, typed);
  if (v.status === 'maybe') { (m.srv.maybe ||= {})[uid] = { i: v.index, at: now, text: typed }; return { out: { status: 'maybe', answer: v.answer }, changed: true }; }
  if (open) delete m.srv.maybe[uid];
  return { out: { status: v.status === 'near' || v.status === 'many' ? v.status : 'no' }, changed: !!open };
}
/** A player walks out for good. */
export function leave(m, uid, now, cx) {
  const p = m.pub; (p.left ||= {})[uid] = true; (p.online ||= {})[uid] = false; if (p.phase === 'done' || p.phase === 'dead') return;
  const alive = p.teams.filter(t => Object.keys(p.players).some(u => p.players[u].team === t && !p.left[u]));
  if (!humansOf(p).some(u => !p.left[u])) { p.phase = 'dead'; p.endedAt = now; p.wake = null; } else if (alive.length === 1) { if (p.phase === 'question') closeRound(m, now, cx); finish(m, now, true); } else advance(m, now, cx);
}
