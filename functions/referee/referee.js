// MOTHERLODE referee: rooms, matchmaking and matches. The server alone decides time, answers and scores.
// Every state change is a database transaction, so any number of server copies can run at once.
import { MODES } from '../engine/tiers.js'; import { RefError, fail } from './errors.js'; import { makeBot } from './bots.js';
import { TIMING, newMatch, advance, answer, leave, humansOf, isGone } from './match.js';

const LETTERS = 'BCDFGHJKLMNPQRSTVWXZ23456789'; // no vowels (no accidental words) and no 0/O/1/I
const HOUR = 3600e3, DEFAULT_EQUIP = { digger: 'd_mole', skin: 's_classic', trail: 't_dust', reveal: 'r_spark' };
const isId = s => typeof s === 'string' && /^[A-Za-z0-9_-]{6,40}$/.test(s);
const running = p => p && p.phase !== 'done' && p.phase !== 'dead';

export function createReferee({ store, library, clock = Date.now, random = Math.random, timing = TIMING }) {
  const cx = { library, timing, random };
  const codeOf = c => { const s = String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, ''); return s.length === 6 ? s : fail('room-not-found', 'That code does not look right. Codes have 6 letters or numbers.'); };
  const modeOf = m => MODES[m] || fail('bad-request', 'Unknown game mode.');
  const matchOf = id => isId(id) ? 'matches/' + id : fail('match-not-found', 'That match no longer exists.');

  /** Name and outfit come from the account (the database rules only allow owned items), never from the request. */
  async function me(uid) { const [name, equip] = await Promise.all([store.get(`users/${uid}/name`), store.get(`users/${uid}/equip`)]); return { id: uid, name: String(name || 'Digger').slice(0, 20), equip: { ...DEFAULT_EQUIP, ...(equip || {}) } }; }

  // ---- question packs -------------------------------------------------------------------------------------------
  async function freePacks(uid) { const seen = new Set(await store.keys(`seen/${uid}`, 'a')); let n = 0; for (const id of library.ids) if (!had(seen, id)) n++; return n; }
  /** Finds a pack none of these players has had and books it for all of them, or books nothing. */
  const had = (s, id) => s.has(id) || !!library.from?.[id]?.some(n => s.has('a' + n)); // a dig, or an older dig that shares a question with it
  async function reservePack(uids) {
    if (!library.ids.length) fail('no-library', 'The multiplayer questions are missing on the server. Run "node tools/build.mjs" and deploy again.');
    const seen = await Promise.all(uids.map(async u => new Set(await store.keys(`seen/${u}`, 'a')))), now = clock();
    for (let attempt = 0; attempt < 12; attempt++) {
      const look = ids => { const out = []; for (const id of ids) { if (seen.some(s => had(s, id))) continue; out.push(id); if (out.length >= 24) break; } return out; };
      const free = look(library.ids);
      if (!free.length) { const out = uids.filter((u, i) => library.ids.every(id => had(seen[i], id))); fail('out-of-questions', out.length ? 'You have dug through every multiplayer question there is! New ones are added regularly, so please come back soon.' : 'There is no question set left that is new to everyone here. Try a match with other players, or come back when new questions are added.', { out }); }
      const id = free[Math.floor(random() * free.length)], got = await Promise.all(uids.map(u => store.tx(`seen/${u}/${id}`, cur => cur === null ? now : undefined)));
      if (got.every(r => r.committed)) { const most = Math.max(...seen.map(s => s.size)) + 1; store.tx('usage/arena', cur => (cur || 0) < most ? most : undefined).catch(() => {}); return id; } // tells the question generator how much is left
      await Promise.all(got.map((r, i) => r.committed ? store.set(`seen/${uids[i]}/${id}`, null) : seen[i].add(id)));
      await new Promise(r => setTimeout(r, 5 + 40 * random()));
    }
    fail('busy', 'The mine is very busy. Please try again.');
  }

  // ---- creating a match -----------------------------------------------------------------------------------------
  /** players: [{id,name,equip,team?,bot?}]; anyone without a team is spread evenly. */
  function seat(mode, players) {
    const M = MODES[mode], count = Object.fromEntries(M.teams.map(t => [t, 0])), out = [];
    for (const p of players.filter(p => p.team && count[p.team] < M.size)) { count[p.team]++; out.push(p); }
    for (const p of players) if (!out.includes(p)) { const t = M.teams.reduce((a, b) => count[b] < count[a] ? b : a); count[t]++; out.push({ ...p, team: t }); }
    while (out.length < M.players) { const t = M.teams.reduce((a, b) => count[b] < count[a] ? b : a); count[t]++; out.push({ ...makeBot('bot_' + out.length + Math.floor(random() * 1e6).toString(36), out.map(x => x.name), random), team: t }); }
    return out.sort((a, b) => M.teams.indexOf(a.team) - M.teams.indexOf(b.team));
  }
  async function createMatch({ mode, players, room = null, prev = null, notice = null }) {
    const list = seat(mode, players), humans = list.filter(p => !p.bot).map(p => p.id), packId = await reservePack(humans), now = clock(), id = store.newId();
    const m = newMatch({ id, mode, players: list, packId, now, timing, room, notice }), up = { [`matches/${id}`]: m, [`gc/m/${id}`]: now };
    for (const u of humans) up[`active/${u}`] = id;
    if (room) { up[`rooms/${room}/status`] = 'playing'; up[`rooms/${room}/matchId`] = id; up[`rooms/${room}/starting`] = null; up[`gc/r/${room}`] = now; }
    if (prev) { up[`matches/${prev}/pub/next`] = id; up[`matches/${prev}/srv/making`] = null; }
    await store.update(up); tidy(); return id;
  }
  /** The match this player is in the middle of, or null. */
  async function current(uid) {
    const id = await store.get(`active/${uid}`); if (!id) return null; const p = await store.get(`matches/${id}/pub`), now = clock();
    if (running(p) && !p.left?.[uid] && now <= p.until + timing.dead) return id;
    await store.tx(`active/${uid}`, cur => cur === id ? null : undefined); return null;
  }
  async function mustBeFree(uid) { const id = await current(uid); if (id) fail('already-playing', 'You are still in a match. Rejoin it or leave it first.', { matchId: id }); }

  // ---- paying out -----------------------------------------------------------------------------------------------
  /** Safe to repeat: each player is paid once per match, whatever happens to the server in between. */
  async function settle(id, m) {
    const p = m.pub, now = clock(), r = p.result; if (!r || p.phase !== 'done') return;
    await Promise.all(humansOf(p).map(async uid => {
      const tiers = m.srv.tiers?.[uid] || '-------', out = !!p.left?.[uid], res = out ? 'left' : r.winner === 'draw' ? 'draw' : r.winner === p.players[uid].team ? 'win' : 'loss', coins = r.coins?.[uid] || 0, depth = p.depth?.[uid] || 0;
      const opponents = Object.values(p.players).filter(x => x.team !== p.players[uid].team).map(x => x.name + (x.bot ? ' (bot)' : '')).join(', ').slice(0, 120);
      await store.tx(`users/${uid}`, u => {
        if (!u || !u.createdAt || u.paid?.[id]) return undefined;
        const s = u.stats ||= {}, t = s.tiers ||= {}; u.coins = (u.coins || 0) + coins; s.digs = (s.digs || 0) + 1; s.mpGames = (s.mpGames || 0) + 1; s.best = Math.max(s.best || 0, depth); s.totalDepth = (s.totalDepth || 0) + depth;
        for (let k = 0; k < 6; k++) t[k] = (t[k] || 0) + (tiers.split(String(k)).length - 1); s.motherlodes = (s.motherlodes || 0) + (tiers.split('5').length - 1);
        if (res === 'win') (s.wins ||= {})[p.mode] = (s.wins[p.mode] || 0) + 1; else if (res !== 'draw') (s.losses ||= {})[p.mode] = (s.losses[p.mode] || 0) + 1;
        u.paid = Object.fromEntries([...Object.entries(u.paid || {}).sort((a, b) => a[1] - b[1]).slice(-7), [id, now]]); return u;
      });
      await store.set(`history/${uid}/${id}`, { mode: p.mode, packId: m.srv.pack, depth, tiers, coins, ts: p.endedAt || now, result: res, opponents });
      await store.tx(`active/${uid}`, cur => cur === id ? null : undefined);
    }));
    const up = { [`matches/${id}/srv/paid`]: true }; await store.update(up);
    if (m.srv.room) await store.tx(`rooms/${m.srv.room}`, room => room && room.matchId === id && room.status === 'playing' ? { ...room, status: 'open' } : undefined);
  }
  async function closeDead(id, m) { await Promise.all(humansOf(m.pub).map(u => store.tx(`active/${u}`, cur => cur === id ? null : undefined))); if (m.srv.room) await store.tx(`rooms/${m.srv.room}`, room => room && room.matchId === id && room.status === 'playing' ? { ...room, status: 'open' } : undefined); }
  async function after(id, before, m) { if (!m) return; if (m.pub.phase === 'done' && (before !== 'done' || (!m.srv.paid && clock() - (m.pub.endedAt || 0) > 5000))) await settle(id, m); else if (m.pub.phase === 'dead' && before !== 'dead') await closeDead(id, m); }

  // ---- lazy housekeeping (at most once a minute per server copy) ------------------------------------------------
  let lastTidy = 0;
  function tidy() {
    const now = clock(); if (now - lastTidy < 60e3) return; lastTidy = now;
    (async () => {
      const [ms, rs] = await Promise.all([store.older('gc/m', now - 24 * HOUR, 20), store.older('gc/r', now - 3 * HOUR, 20)]), up = {};
      for (const id of Object.keys(ms)) { up[`matches/${id}`] = null; up[`gc/m/${id}`] = null; } for (const c of Object.keys(rs)) { up[`rooms/${c}`] = null; up[`gc/r/${c}`] = null; }
      if (Object.keys(up).length) await store.update(up);
    })().catch(() => {});
  }

  // ---- rooms ----------------------------------------------------------------------------------------------------
  const countTeam = (r, t) => Object.values(r.players || {}).filter(p => p.team === t).length;
  const freeTeam = r => MODES[r.mode].teams.reduce((a, b) => countTeam(r, b) < countTeam(r, a) ? b : a);
  const people = r => Object.keys(r.players || {}).filter(u => !r.players[u].bot);
  const absent = (r, u, now) => r.online?.[u] !== true && now - (r.away?.[u] || r.players[u].at || r.at) > timing.gone;
  /** Changes a room in one transaction; fn returns the new room, null (delete) or throws a RefError. */
  async function editRoom(code, uid, fn, { member = true } = {}) {
    let err = null, out = null; const now = clock();
    const r = await store.tx('rooms/' + code, room => {
      err = null; out = null;
      try {
        if (!room || !room.code) fail('room-not-found', 'No room has this code. Check it, or ask your friend for a new one.');
        if (member && !room.players?.[uid]) fail('not-in-room', 'You are not in this room any more.');
        const res = fn(room, now, v => { out = v; }); if (res) { res.at = now; } return res;
      } catch (e) { if (!(e instanceof RefError)) throw e; err = e; return undefined; }
    });
    if (err) throw err; return { room: r.value, out };
  }
  /** A room whose match is over (or was abandoned) opens again. */
  async function reopen(code) {
    const r = await store.get('rooms/' + code); if (!r || r.status !== 'playing') return; const p = r.matchId ? await store.get(`matches/${r.matchId}/pub`) : null;
    if (!running(p) || clock() > p.until + timing.dead) await store.tx('rooms/' + code, x => x && x.status === 'playing' && x.matchId === r.matchId ? { ...x, status: 'open' } : undefined);
  }
  const hostOnly = (r, uid) => { if (r.host !== uid) fail('not-host', 'Only the host can do that.'); };
  const stillOpen = r => { if (r.status === 'playing') fail('room-playing', 'This room is in the middle of a dig.'); };

  const actions = {
    ping: async () => ({ ok: true, now: clock(), packs: library.ids.length }),

    async createRoom(uid, { mode }) {
      modeOf(mode); await mustBeFree(uid); const who = await me(uid), now = clock(); tidy();
      for (let i = 0; i < 20; i++) {
        const code = Array.from({ length: 6 }, () => LETTERS[Math.floor(random() * LETTERS.length)]).join('');
        const r = await store.tx('rooms/' + code, cur => cur ? undefined : { code, mode, host: uid, status: 'open', at: now, players: { [uid]: { name: who.name, equip: who.equip, team: 'A', at: now } } });
        if (r.committed) { await store.set('gc/r/' + code, now); return { code }; }
      }
      fail('busy', 'Could not make a room just now. Please try again.');
    },
    async joinRoom(uid, { code }) {
      code = codeOf(code); const now0 = await store.get(`rooms/${code}/players/${uid}`); if (!now0) await mustBeFree(uid); await reopen(code); const who = await me(uid);
      const { room } = await editRoom(code, uid, (r, now) => {
        if (r.players?.[uid]) { r.players[uid].name = who.name; r.players[uid].equip = who.equip; return r; } stillOpen(r);
        const need = MODES[r.mode].players; r.players ||= {};
        for (const u of people(r)) if (Object.keys(r.players).length >= need && absent(r, u, now)) dropPlayer(r, u);
        let team = null; if (Object.keys(r.players).length >= need) { const bot = Object.keys(r.players).find(u => r.players[u].bot); if (!bot) fail('room-full', 'This room is already full.'); team = r.players[bot].team; delete r.players[bot]; }
        r.players[uid] = { name: who.name, equip: who.equip, team: team || freeTeam(r), at: now }; if (!r.players[r.host]) r.host = people(r)[0]; return r;
      }, { member: false });
      return { code, mode: room.mode, matchId: room.status === 'playing' ? room.matchId : null };
    },
    async leaveRoom(uid, { code }) {
      code = codeOf(code); try { const { room } = await editRoom(code, uid, r => { dropPlayer(r, uid); return people(r).length ? r : null; }); if (!room) await store.set('gc/r/' + code, null); } catch (e) { if (!['room-not-found', 'not-in-room'].includes(e.code)) throw e; }
      return { ok: true };
    },
    async setTeam(uid, { code, team }) {
      await editRoom(codeOf(code), uid, r => {
        stillOpen(r); const M = MODES[r.mode]; if (!M.teams.includes(team)) fail('bad-request', 'Unknown team.'); const mine = r.players[uid]; if (mine.team === team) return r;
        if (countTeam(r, team) >= M.size) { const bot = Object.keys(r.players).find(u => r.players[u].bot && r.players[u].team === team); if (!bot) fail('team-full', 'That team is already full.'); r.players[bot].team = mine.team; }
        mine.team = team; return r;
      }); return { ok: true };
    },
    async addBot(uid, { code, team }) {
      const { out } = await editRoom(codeOf(code), uid, (r, now, ret) => {
        hostOnly(r, uid); stillOpen(r); const M = MODES[r.mode]; if (Object.keys(r.players).length >= M.players) fail('room-full', 'This room is already full.');
        const t = M.teams.includes(team) && countTeam(r, team) < M.size ? team : freeTeam(r), b = makeBot('bot_' + Math.floor(random() * 36 ** 6).toString(36), Object.values(r.players).map(p => p.name), random);
        r.players[b.id] = { name: b.name, equip: b.equip, bot: true, team: t, at: now }; ret(b.id); return r;
      }); return { id: out };
    },
    async removeBot(uid, { code, id }) { await editRoom(codeOf(code), uid, r => { hostOnly(r, uid); stillOpen(r); if (typeof id !== 'string' || !r.players[id]?.bot) fail('bad-request', 'That is not a bot.'); delete r.players[id]; return r; }); return { ok: true }; },
    /** Called by members when somebody has been offline for a while: frees the seat and hands over the host badge. */
    async tidyRoom(uid, { code }) { await editRoom(codeOf(code), uid, (r, now) => { if (r.status === 'playing') return undefined; const gone = people(r).filter(u => u !== uid && absent(r, u, now)); if (!gone.length) return undefined; gone.forEach(u => dropPlayer(r, u)); return r; }).catch(e => { if (!(e instanceof RefError)) throw e; }); return { ok: true }; },
    async startRoom(uid, { code }) {
      code = codeOf(code); await mustBeFree(uid); await reopen(code);
      const { room } = await editRoom(code, uid, (r, now) => {
        hostOnly(r, uid); stillOpen(r); if (r.starting && now - r.starting < 15e3) fail('already-starting', 'The dig is already starting.');
        const lost = people(r).filter(u => u !== uid && absent(r, u, now)); if (lost.length) fail('player-away', `${r.players[lost[0]].name} has lost connection. Wait for them, or let them rejoin with the code.`);
        const M = MODES[r.mode], n = Object.keys(r.players).length; if (n < M.players || M.teams.some(t => countTeam(r, t) !== M.size)) fail('not-full', `A ${r.mode} dig needs ${M.players} diggers. Invite friends or add bots.`);
        r.starting = now; return r;
      });
      try {
        const players = await Promise.all(Object.entries(room.players).sort((a, b) => (a[1].at || 0) - (b[1].at || 0)).map(async ([id, p]) => p.bot ? { id, ...p } : { ...(await me(id)), team: p.team }));
        for (const p of players) if (!p.bot && await current(p.id)) fail('player-busy', `${p.name} is still in another match.`);
        return { matchId: await createMatch({ mode: room.mode, players, room: code }) };
      } catch (e) { await store.tx('rooms/' + code, r => r ? { ...r, starting: null } : undefined); throw e; }
    },

    // ---- matchmaking ----
    async queue(uid, { mode, fill = false }) {
      const M = modeOf(mode), at = await current(uid); if (at) return { status: 'matched', matchId: at };
      if (library.ids.length && !await freePacks(uid)) await reservePack([uid]); // gives the "out of questions" message
      const who = await me(uid), now = clock(); let picked = null, waiting = 0; await clearQueues(uid, mode);
      await store.tx('queue/' + mode, q => {
        q ||= {}; picked = null; for (const u of Object.keys(q)) if (u !== uid && now - q[u].ts > timing.queueStale) delete q[u];
        q[uid] = { since: q[uid]?.since || now, name: who.name, equip: who.equip, ts: now, fill: !!fill };
        const ids = Object.keys(q).sort((a, b) => q[a].since - q[b].since || (a < b ? -1 : 1));
        if (ids.length >= M.players) picked = ids.slice(0, M.players); else if (fill && now - q[uid].since >= timing.fillAfter) picked = ids.filter(u => q[u].fill);
        if (picked) { picked = picked.map(id => ({ id, name: q[id].name, equip: q[id].equip, since: q[id].since, fill: q[id].fill })); for (const p of picked) delete q[p.id]; }
        waiting = Object.keys(q).length; return q;
      });
      if (!picked) return { status: 'waiting', waiting };
      try { const id = await createMatch({ mode, players: picked.map(({ id, name, equip }) => ({ id, name, equip })) }); return picked.some(p => p.id === uid) ? { status: 'matched', matchId: id } : { status: 'waiting', waiting }; } catch (e) {
        // Put the others back in line; this player hears why it did not work (or digs with bots if they allowed it).
        await Promise.all(picked.filter(p => p.id !== uid).map(p => store.tx(`queue/${mode}/${p.id}`, cur => cur ? undefined : { since: p.since, name: p.name, equip: p.equip, ts: clock(), fill: p.fill })));
        if (e.code === 'out-of-questions' && fill && picked.length > 1) return { status: 'matched', matchId: await createMatch({ mode, players: [who] }) }; throw e;
      }
    },
    async cancelQueue(uid) { await clearQueues(uid); return { ok: true, matchId: await current(uid) }; },

    // ---- matches ----
    async tick(uid, { matchId }) {
      const path = matchOf(matchId), now = clock(); let before = null, err = null;
      const r = await store.tx(path, m => { err = null; before = null; if (!m || !m.pub) { err = 'match-not-found'; return undefined; } if (!m.pub.players[uid]) { err = 'not-in-match'; return undefined; } before = m.pub.phase; return advance(m, now, cx) ? m : undefined; });
      if (err) fail(err, err === 'not-in-match' ? 'You are not part of this match.' : 'That match no longer exists.'); await after(matchId, before, r.value);
      return { changed: r.committed, phase: r.value.pub.phase, round: r.value.pub.round, now };
    },
    async submit(uid, { matchId, round, text, last }) {
      const path = matchOf(matchId), now = clock(); if (!Number.isInteger(round) || round < 0 || round > 6 || typeof text !== 'string') fail('bad-request', 'That answer could not be read.');
      if (!text.trim()) return { status: 'no' }; text = text.slice(0, 90); let before = null, err = null, out = null;
      const r = await store.tx(path, m => { err = null; out = null; before = null; if (!m || !m.pub) { err = 'match-not-found'; return undefined; } if (!m.pub.players[uid] || m.pub.players[uid].bot) { err = 'not-in-match'; return undefined; } before = m.pub.phase; const a = answer(m, uid, round, text, now, cx, last === true); out = a.out; return a.changed ? m : undefined; });
      if (err) fail(err, err === 'not-in-match' ? 'You are not part of this match.' : 'That match no longer exists.'); await after(matchId, before, r.value); return out;
    },
    async leaveMatch(uid, { matchId }) {
      const path = matchOf(matchId), now = clock(); let before = null;
      const r = await store.tx(path, m => { before = null; if (!m || !m.pub?.players[uid] || m.pub.left?.[uid]) return undefined; before = m.pub.phase; leave(m, uid, now, cx); return m; });
      await store.tx(`active/${uid}`, cur => cur === matchId ? null : undefined); if (r.committed) { await after(matchId, before, r.value); if (r.value?.pub.phase === 'done' && r.value.pub.rematch) await tryRematch(matchId).catch(() => {}); } return { ok: true };
    },
    async rematch(uid, { matchId }) {
      const path = matchOf(matchId); let err = null;
      await store.tx(path, m => { err = null; if (!m || !m.pub) { err = ['match-not-found', 'That match no longer exists.']; return undefined; } if (!m.pub.players[uid]) { err = ['not-in-match', 'You are not part of this match.']; return undefined; } if (m.pub.phase !== 'done') { err = ['match-running', 'This match is not over yet.']; return undefined; } if (m.pub.next || m.pub.rematch?.[uid]) return undefined; if (m.pub.left?.[uid]) delete m.pub.left[uid]; (m.pub.rematch ||= {})[uid] = true; m.pub.rematchError = null; return m; });
      if (err) fail(...err); return tryRematch(matchId);
    },
  };

  function dropPlayer(r, uid) { delete r.players[uid]; if (r.online) delete r.online[uid]; if (r.away) delete r.away[uid]; if (r.host === uid) r.host = people(r).sort((a, b) => (r.players[a].at || 0) - (r.players[b].at || 0))[0] || null; }
  async function clearQueues(uid, except) { await Promise.all(Object.keys(MODES).filter(m => m !== except).map(m => store.set(`queue/${m}/${uid}`, null))); }
  /** Starts the next match once everybody who is still here has asked for it. */
  async function tryRematch(id) {
    const now = clock(); let go = null, gone = [], next = null, waiting = [];
    const r = await store.tx('matches/' + id, m => {
      go = null; next = null; gone = []; waiting = []; if (!m || !m.pub) return undefined; const p = m.pub; if (p.next) { next = p.next; return undefined; }
      const all = humansOf(p); gone = all.filter(u => !p.rematch?.[u] && isGone(m, u, now, timing.gone)); const here = all.filter(u => !gone.includes(u)); waiting = here.filter(u => !p.rematch?.[u]);
      if (gone.length && here.length < 2) { go = 'alone'; return undefined; } if (waiting.length || (m.srv.making && now - m.srv.making < 10e3)) return undefined; go = 'make'; m.srv.making = now; return m;
    });
    if (next) return { status: 'started', matchId: next }; const p = r.value?.pub, names = gone.map(u => p.players[u].name).join(' and ');
    if (go === 'alone') fail('opponent-left', `${names} ${gone.length > 1 ? 'have' : 'has'} left, so there is nobody to rematch.`, { gone });
    if (go !== 'make' || !r.committed) return { status: 'waiting', waiting: waiting.length };
    try {
      const humans = await Promise.all(humansOf(p).filter(u => !gone.includes(u)).map(async u => ({ ...(await me(u)), team: p.players[u].team }))), bots = Object.entries(p.players).filter(e => e[1].bot).map(([bid, b]) => ({ id: bid, name: b.name, equip: b.equip, team: b.team, bot: true }));
      const matchId = await createMatch({ mode: p.mode, players: [...humans, ...bots], room: r.value.srv.room || null, prev: id, notice: gone.length ? `${names} left. A bot is digging in their place.` : null }); return { status: 'started', matchId };
    } catch (e) { await store.update({ [`matches/${id}/srv/making`]: null, [`matches/${id}/pub/rematch`]: null, [`matches/${id}/pub/rematchError`]: { code: e.code || 'internal', message: e instanceof RefError ? e.message : 'The rematch could not start. Please try again.' } }); throw e; }
  }

  // Gentle per-player speed limit: plenty for fast typing, useless for guessing by script.
  // Clock ticks have their own allowance, so background traffic can never block a real answer.
  const pace = new Map(), beat = new Map();
  function take(map, uid) {
    const now = clock(); let b = map.get(uid); if (!b) { if (map.size > 5000) map.clear(); map.set(uid, b = { n: 30, t: now }); }
    b.n = Math.min(30, b.n + (now - b.t) / 125); b.t = now; if (b.n < 1) return false; b.n--; return true;
  }
  return {
    actions: Object.keys(actions),
    async handle(uid, action, data) {
      if (!uid) fail('signed-out', 'Please sign in first.'); if (typeof action !== 'string' || !Object.hasOwn(actions, action)) fail('bad-request', 'Unknown action.');
      if (action === 'tick') { if (!take(beat, uid)) return { ok: true, skipped: true }; } else if (!take(pace, uid)) fail('slow-down', 'Too fast! Take a breath and try again.');
      return actions[action](uid, data && typeof data === 'object' && !Array.isArray(data) ? data : {});
    },
  };
}
