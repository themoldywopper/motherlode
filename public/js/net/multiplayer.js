// Multiplayer client: talks to the referee (Cloud Function or standalone server) and mirrors rooms and matches live.
// The referee decides everything; this file only shows what it says and nudges it when a timer has run out.
import { NetError, friendly, within, sleep } from './errors.js';

const AWAY = 6000, GONE = 20000;
export function createMultiplayer(cx) {
  const { fb, db, auth, config, storage } = cx, at = p => fb.ref(db, p), me = () => auth.currentUser && auth.currentUser.uid, now = () => cx.serverNow();
  const base = config.refereeUrl ? config.refereeUrl.replace(/\/+$/, '') + (/\/api$/.test(config.refereeUrl.replace(/\/+$/, '')) ? '' : '/api') : `https://${config.region || 'asia-southeast1'}-${config.firebase.projectId}.cloudfunctions.net/api`;
  const ONCE = new Set(['addBot', 'createRoom']);

  async function call(action, data = {}) {
    const user = auth.currentUser; if (!user) throw new NetError('signed-out', 'Please sign in first.');
    let fresh = false;
    for (let i = 0; ; i++) {
      let res, body = null;
      try {
        const token = await user.getIdToken(fresh), stop = new AbortController(), t = setTimeout(() => stop.abort(), 15000);
        try { res = await fetch(base, { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token }, body: JSON.stringify({ data: { action, data } }), signal: stop.signal }); body = await res.json().catch(() => null); } finally { clearTimeout(t); }
      } catch (e) {
        if (String(e && e.code).startsWith('auth/')) throw friendly(e); if (i < 2 && !ONCE.has(action)) { await sleep(350 * (i + 1)); continue; }
        throw cx.online ? new NetError('mp-unreachable', 'The multiplayer referee cannot be reached. (Site owner: check that the "api" function is deployed and that the region in public/config.js is right.)') : new NetError('offline', 'No connection. Check your internet and try again.');
      }
      if (res.ok && body && 'result' in body) { const r = body.result; if (i && action === 'submit' && r && r.status === 'locked') r.status = 'ok'; return r; }
      const err = body && body.error, d = err && err.details; if (res.status === 401 && !fresh) { fresh = true; continue; }
      if (d && d.code && d.code !== 'internal') { const { code, ...rest } = d; throw new NetError(code, err.message, rest); }
      if (res.status === 404) throw new NetError('mp-not-deployed', 'Multiplayer is not switched on yet. (Site owner: deploy the "api" function, see the guide.)');
      if ((res.status >= 500 || res.status === 429) && i < 2 && !ONCE.has(action)) { await sleep(500 * (i + 1)); continue; }
      throw new NetError('internal', (err && err.message) || 'Something went wrong in the mine. Please try again.');
    }
  }

  // ---- "I am here": the only thing a player writes into a room or match ------------------------------------------
  const here = new Map();
  function presence(path) {
    let p = here.get(path); const uid = me();
    if (!p) {
      const on = at(`${path}/online/${uid}`), away = at(`${path}/away/${uid}`); let last = 0;
      const say = async () => { if (p.closed || Date.now() - last < 700) return; last = Date.now(); try { await Promise.all([fb.onDisconnect(on).set(false), fb.onDisconnect(away).set(fb.serverTimestamp())]); if (!p.closed) await fb.update(at(path), { [`online/${uid}`]: true, [`away/${uid}`]: null }); } catch { /* no longer a member */ } };
      p = { n: 0, closed: false, say, off: () => {}, async stop() { p.closed = true; p.off(); here.delete(path); try { await Promise.all([fb.onDisconnect(on).cancel(), fb.onDisconnect(away).cancel()]); if (me() === uid) await fb.update(at(path), { [`online/${uid}`]: false, [`away/${uid}`]: fb.serverTimestamp() }); } catch { /* already gone */ } } };
      here.set(path, p); p.off = fb.onValue(at('.info/connected'), s => { if (s.val() === true) { last = 0; say(); } });
    }
    p.n++; let done = false; return { check: online => { if (cx.online && !p.closed && !(online && online[uid] === true)) p.say(); }, release: () => { if (done) return; done = true; if (--p.n <= 0) p.stop(); } };
  }

  // ---- rooms -----------------------------------------------------------------------------------------------------
  const shapeRoom = r => ({ players: {}, online: {}, away: {}, ...r, me: me(), isHost: r.host === me() });
  const cleanCode = c => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
  function watchRoom(code, cb) {
    code = cleanCode(code); const path = 'rooms/' + code, pres = presence(path); let t = null, open = true;
    const stop = fb.onValue(at(path), s => {
      const v = s.val(); if (!v) return cb(null); const r = shapeRoom(v); pres.check(r.online); cb(r); clearTimeout(t);
      const lost = Object.keys(r.players).filter(u => !r.players[u].bot && u !== me() && r.online[u] !== true); if (lost.length && r.status !== 'playing') t = setTimeout(() => open && call('tidyRoom', { code }).catch(() => {}), GONE + 1500 + Math.random() * 2500);
    }, () => cb(null));
    return () => { open = false; clearTimeout(t); stop(); pres.release(); };
  }

  // ---- matches ---------------------------------------------------------------------------------------------------
  const RESULT = { winner: null, coins: {} };
  /** Fills in what the database leaves out (it does not store empty lists), so screens never have to check. */
  function shapeMatch(m) {
    const uid = me(), players = m.players || {}, fix = rv => rv ? Object.fromEntries(Object.keys(players).map(u => [u, { text: '', answer: '', tier: -1, metres: 0, dup: false, ...(rv[u] || {}) }])) : null, log = []; for (let i = 0; i < (m.rounds || 7); i++) if (m.log && m.log[i]) log[i] = fix(m.log[i]);
    return { ...m, me: uid, players, teams: m.teams || ['A', 'B'], locked: m.locked || {}, online: m.online || {}, away: m.away || {}, left: m.left || {}, rematch: m.rematch || {}, examples: m.examples || [], reveal: m.phase === 'question' || m.phase === 'intro' ? null : fix(m.reveal), log, depth: { ...Object.fromEntries(Object.keys(players).map(u => [u, 0])), ...(m.depth || {}) }, teamDepth: { ...Object.fromEntries((m.teams || []).map(t => [t, 0])), ...(m.teamDepth || {}) }, result: m.result ? { ...RESULT, ...m.result, coins: m.result.coins || {} } : null };
  }
  function watchMatch(id, cb) {
    const path = `matches/${id}/pub`, pres = presence(path); let last = null, timer = null, tries = 0, open = true, stamp = '';
    /** When the referee next has something to do. Players take turns nudging so it is not called by everyone at once. */
    const due = m => {
      if (m.phase === 'done') return m.rematch[m.me] && !m.next && Object.keys(m.players).some(u => !m.players[u].bot && !m.rematch[u] && m.online[u] !== true) ? Math.max(...Object.keys(m.players).filter(u => !m.players[u].bot && !m.rematch[u] && m.online[u] !== true).map(u => m.away[u] || 0)) + GONE + 500 : Infinity;
      let t = m.wake || m.until; if (m.phase === 'question') { const open = Object.keys(m.players).filter(u => !m.players[u].bot && !m.locked[u] && !m.left[u]); if (open.length && open.every(u => m.online[u] !== true)) t = Math.min(t, Math.max(...open.map(u => m.away[u] || 0)) + AWAY); } return t;
    };
    const plan = () => {
      clearTimeout(timer); const m = last; if (!open || !m || m.phase === 'dead') return; const t = due(m); if (t === Infinity) return;
      const awake = Object.keys(m.players).filter(u => !m.players[u].bot && !m.left[u] && (m.online[u] === true || u === m.me)).sort(), turn = Math.max(0, awake.indexOf(m.me));
      timer = setTimeout(async () => { const s = stamp; try { m.phase === 'done' ? await call('rematch', { matchId: id }) : await call('tick', { matchId: id }); } catch { /* the next try or another player will do it */ } if (open && s === stamp) { tries++; plan(); } }, Math.max(0, t - now()) + 40 + turn * (cx.step || 450) + Math.min(6000, tries * (cx.step || 700)));
    };
    const stop = fb.onValue(at(path), s => { const v = s.val(); if (!v) { clearTimeout(timer); last = null; return cb(null); } last = shapeMatch(v); tries = 0; stamp = `${last.phase}:${last.round}:${last.wake}:${Object.keys(last.online).filter(u => last.online[u]).length}:${Object.keys(last.locked).length}`; if (last.pack) remember(last.pack); if (last.phase !== 'dead') pres.check(last.online); plan(); try { cb(last); } catch (e) { console.error(e); } }, () => { clearTimeout(timer); last = null; cb(null); });
    const wake = () => { if (typeof document !== 'undefined' && document.visibilityState === 'visible') plan(); }; if (typeof document !== 'undefined') document.addEventListener('visibilitychange', wake);
    return () => { open = false; clearTimeout(timer); stop(); if (typeof document !== 'undefined') document.removeEventListener('visibilitychange', wake); pres.release(); };
  }

  // ---- question sets used on this device, whoever was signed in --------------------------------------------------
  function remember(pack) { const a = storage.get('arena', []); if (!a.includes(pack)) { a.push(pack); storage.set('arena', a); } }
  let told = '';
  async function guestSeen(set) { const ids = new Set([...(set || [])].concat(storage.get('arena', [])).filter(p => /^a\d+$/.test(p))), key = me() + ':' + ids.size; if (!ids.size || told === key) return 0; const n = await cx.mergeSeen([...ids]); told = key; return n; }
  const ready = async () => { if (!me()) throw new NetError('signed-out', 'Please sign in first, or play as a guest.'); await guestSeen().catch(() => {}); };

  // ---- matchmaking -----------------------------------------------------------------------------------------------
  const qSubs = new Set(); let q = null, qState = { status: 'idle' };
  const tell = s => { qState = s; for (const cb of [...qSubs]) try { cb(s); } catch (e) { console.error(e); } };
  function endQueue() { if (!q) return; clearTimeout(q.t); q.stop(); q.off(); q = null; }
  async function queue(mode, { fill = true } = {}) {
    endQueue(); await ready(); const uid = me(), mine = q = { mode, since: now(), t: null, stop: () => {}, off: () => {} };
    const found = matchId => { if (q !== mine) return; endQueue(); tell({ status: 'matched', mode, matchId }); };
    const pulse = async () => { const r = await call('queue', { mode, fill }); if (q !== mine) return r; if (r.status === 'matched') found(r.matchId); else { tell({ status: 'waiting', mode, waiting: r.waiting, since: mine.since }); mine.t = setTimeout(() => pulse().catch(e => { if (q !== mine) return; if (e.code === 'offline' || e.code === 'internal' || e.code === 'mp-unreachable') { mine.t = setTimeout(() => pulse().catch(() => {}), 4000); return; } endQueue(); tell({ status: 'error', mode, error: e }); }), cx.pulse || 4000); } return r; };
    try {
      mine.off = fb.onValue(at('.info/connected'), s => { if (s.val() === true) fb.onDisconnect(at(`queue/${mode}/${uid}`)).remove().catch(() => {}); });
      const r = await pulse(); if (r.status === 'matched') return r; mine.stop = fb.onValue(at('active/' + uid), s => { const id = s.val(); if (id) found(id); }, () => {}); return { status: 'waiting', waiting: r.waiting };
    } catch (e) { if (q === mine) endQueue(); tell({ status: 'error', mode, error: friendly(e) }); throw friendly(e); }
  }
  async function cancelQueue() { const had = q; endQueue(); if (had) tell({ status: 'idle' }); if (!me()) return null; const r = await call('cancelQueue'); return r.matchId || null; }

  return {
    available: () => true, serverNow: now, guestSeen, watchRoom, watchMatch, queue, cancelQueue, call,
    onQueue(cb) { qSubs.add(cb); queueMicrotask(() => qSubs.has(cb) && cb(qState)); return () => qSubs.delete(cb); },
    /** Is the referee deployed and does it have questions? */
    check: async () => { try { const r = await call('ping'); return { ok: r.packs > 0, ...r }; } catch (e) { return { ok: false, code: e.code, message: e.message }; } },
    createRoom: async ({ mode }) => { await ready(); return call('createRoom', { mode }); }, joinRoom: async code => { await ready(); return call('joinRoom', { code: cleanCode(code) }); }, leaveRoom: code => call('leaveRoom', { code: cleanCode(code) }),
    setTeam: (code, team) => call('setTeam', { code: cleanCode(code), team }), addBot: (code, team) => call('addBot', { code: cleanCode(code), team }), removeBot: (code, id) => call('removeBot', { code: cleanCode(code), id }), startRoom: code => call('startRoom', { code: cleanCode(code) }),
    submit: ({ matchId, round, text, last }) => call('submit', { matchId, round, text, ...(last ? { last: true } : {}) }), tick: matchId => call('tick', { matchId }), rematch: matchId => call('rematch', { matchId }), leaveMatch: matchId => call('leaveMatch', { matchId }),
    /** The match this player can still return to, or null. */
    async activeMatch() { const uid = me(); if (!uid) return null; const id = (await within(fb.get(at('active/' + uid)))).val(); if (!id) return null; const p = await within(fb.get(at(`matches/${id}/pub`))).then(s => s.val(), () => null); return p && p.phase !== 'done' && p.phase !== 'dead' && !(p.left && p.left[uid]) && now() < p.until + 60000 ? id : null; },
    dispose() { endQueue(); for (const p of [...here.values()]) p.stop(); },
  };
}
