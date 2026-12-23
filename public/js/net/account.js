// Accounts, profile, shop, saved digs, seen question sets, daily board and reports. Works on Firebase's free plan: the
// database rules (database.rules.json) check every write, so there is no server code here.
import { NetError, friendly, isDenied, within, sleep } from './errors.js'; import { ITEMS, DEFAULTS, ALL_ITEMS, TYPES } from '../cosmetics/catalog.js'; import { coinsForDig, TIERS as LEVELS } from '../engine/tiers.js';

const TIERS = [0, 1, 2, 3, 4, 5], MODES = ['1v1', '2v2', '3v3', '1v1v1'], CAP = 20000, GAP = 40000, int = x => Math.max(0, Math.floor(Number(x) || 0));
export const zeroStats = () => ({ digs: 0, best: 0, totalDepth: 0, motherlodes: 0, tiers: { 0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 }, streak: 0, lastDaily: 0, mpGames: 0 });
export function shapeProfile(p) { if (!p) return null; const s = p.stats || {}, z = zeroStats(); return { ...p, name: p.name || 'Digger', coins: p.coins || 0, owned: p.owned || {}, equip: { ...DEFAULTS, ...(p.equip || {}) }, stats: { ...z, wins: {}, losses: {}, ...s, tiers: { ...z.tiers, ...(s.tiers || {}) } } }; }
export function cleanName(name) { const n = String(name == null ? '' : name).replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff]/g, '').replace(/\s+/g, ' ').trim().slice(0, 20).trim(); if (n.length < 2) throw new NetError('bad-name', 'Please choose a name with 2 to 20 characters.'); return n; }

export function createAccount(cx) {
  const { fb, db, auth, storage } = cx, at = p => fb.ref(db, p), now = () => fb.serverTimestamp(), read = async p => (await within(fb.get(at(p)))).val(), uidOf = () => { const u = auth.currentUser; if (!u) throw new NetError('signed-out', 'Please sign in first.'); return u.uid; };
  const push = () => fb.push(at('reports')).key, write = map => within(fb.update(at('/'), map));

  // ---- sign up, sign in ------------------------------------------------------------------------------------------
  const listeners = new Set(); let hold = 0, known = false;
  const view = u => u ? { uid: u.uid, name: u.displayName || null, email: u.email || null, guest: u.isAnonymous } : null;
  const emit = () => { if (!known || hold) return; const v = view(auth.currentUser); for (const cb of [...listeners]) try { cb(v); } catch (e) { console.error(e); } };
  fb.onAuthStateChanged(auth, async u => { known = true; if (!hold) { emit(); if (u && !u.isAnonymous) ensureProfile(u.displayName).then(flush).catch(() => {}); } });
  const held = async fn => { hold++; try { return await fn(); } catch (e) { throw friendly(e); } finally { hold--; emit(); } };

  /** Creates users/<me> if it is not there yet. */
  async function ensureProfile(name, guest = false) {
    const uid = uidOf(); if (await read(`users/${uid}/createdAt`)) return false; let n; try { n = cleanName(name); } catch { n = guest ? 'Guest ' + (1000 + Math.floor(Math.random() * 9000)) : 'Digger'; }
    const b = `users/${uid}/`; try { await write({ [b + 'name']: n, [b + 'createdAt']: now(), [b + 'coins']: 0, [b + 'equip']: { ...DEFAULTS }, [b + 'stats']: zeroStats() }); } catch (e) { if (!isDenied(e) || !await read(`users/${uid}/createdAt`)) throw e; } return true;
  }
  const authApi = {
    onChange(cb) { listeners.add(cb); if (known && !hold) queueMicrotask(() => listeners.has(cb) && cb(view(auth.currentUser))); return () => listeners.delete(cb); },
    get user() { return view(auth.currentUser); },
    signUp({ name, email, password } = {}) {
      return held(async () => {
        const n = cleanName(name); email = String(email || '').trim(); const me = auth.currentUser; let user;
        if (me && me.isAnonymous) { user = (await fb.linkWithCredential(me, fb.EmailAuthProvider.credential(email, String(password || '')))).user; await user.getIdToken(true); } else { if (!password) throw { code: 'auth/missing-password' }; user = (await fb.createUserWithEmailAndPassword(auth, email, String(password))).user; }
        await fb.updateProfile(user, { displayName: n }); if (!await ensureProfile(n)) await write({ [`users/${user.uid}/name`]: n }); return view(auth.currentUser);
      });
    },
    signIn({ email, password } = {}) {
      return held(async () => {
        const me = auth.currentUser, carry = me && me.isAnonymous ? await loadSeen().catch(() => new Set()) : new Set(); // question sets this guest already used in multiplayer
        const { user } = await fb.signInWithEmailAndPassword(auth, String(email || '').trim(), String(password || '')); await ensureProfile(user.displayName); if (carry.size) await mergeSeen(carry); return view(user);
      });
    },
    async signOut() { try { await fb.signOut(auth); } catch (e) { throw friendly(e); } },
    async resetPassword(email) { try { await fb.sendPasswordResetEmail(auth, String(email || '').trim()); return true; } catch (e) { const f = friendly(e); if (f.code === 'wrong-password') return true; throw f; } }, // never tells strangers who has an account
    /** Anonymous account for guests who want multiplayer. Follow it with profile.importGuest(local): from then on it is their profile, and signing up keeps all of it. */
    ensureGuest(look) { const u = auth.currentUser; if (u) return Promise.resolve(view(u)); return held(async () => { const { user } = await fb.signInAnonymously(auth); await ensureProfile(look && look.name, true); return view(user); }); },
  };

  // ---- profile, shop, digs ---------------------------------------------------------------------------------------
  const explain = async fn => { try { return await fn(); } catch (e) { throw friendly(e); } };
  const profile = {
    /** Live profile of whoever is signed in; null when nobody is. */
    watch(cb) {
      let stop = null, uid = null; const follow = () => { const u = auth.currentUser, id = u ? u.uid : null; if (id === uid) return; if (stop) stop(); stop = null; uid = id; if (!id) return cb(null); stop = fb.onValue(at('users/' + id), s => cb(shapeProfile(s.val())), () => cb(null)); };
      const off = fb.onAuthStateChanged(auth, follow); return () => { off(); if (stop) stop(); stop = null; };
    },
    get: async () => explain(async () => shapeProfile(await read('users/' + uidOf()))),
    buy: id => explain(async () => {
      const uid = uidOf(), it = ITEMS[id]; if (!it) throw new NetError('no-item', 'That item does not exist.'); if (!it.price) return true; const b = `users/${uid}/`;
      for (let i = 0; i < 3; i++) {
        const p = shapeProfile(await read('users/' + uid)); if (!p) { await ensureProfile(auth.currentUser.displayName); continue; } if (p.owned[id]) throw new NetError('already-owned', 'You already own this.'); if (p.coins < it.price) throw new NetError('coins', `You need ${it.price - p.coins} more coins.`);
        try { await write({ [b + 'coins']: fb.increment(-it.price), [b + 'owned/' + id]: true, [b + 'lastBuy']: { id, ts: now(), price: { [id]: it.price } } }); return true; } catch (e) { if (!isDenied(e) || i === 2) throw e; await sleep(200); }
      }
      throw new NetError('busy', 'The shop is busy. Please try again.');
    }),
    equip: (type, id) => explain(async () => { if (!TYPES.includes(type) || !ITEMS[id] || ITEMS[id].type !== type) throw new NetError('no-item', 'That item does not exist.'); try { await within(fb.set(at(`users/${uidOf()}/equip/${type}`), id)); } catch (e) { throw isDenied(e) ? new NetError('not-owned', 'You need to buy this first.') : e; } return true; }),
    setName: name => explain(async () => { const n = cleanName(name); await within(fb.set(at(`users/${uidOf()}/name`), n)); await fb.updateProfile(auth.currentUser, { displayName: n }).catch(() => {}); return n; }),
    /** Saves a finished dig: coins, stats and history in one step. Kept on this device until the database has confirmed it. */
    recordDig: dig => explain(async () => {
      const uid = uidOf(), tiers = (Array.isArray(dig.tiers) ? dig.tiers : String(dig.tiers).split('').map(c => c === '-' ? -1 : +c)), mode = dig.mode === 'daily' ? 'daily' : 'solo', id = String(dig.packId); // one history entry (and one payout) per question set
      const entry = { id, uid, mode, packId: id, depth: int(dig.depth), tiers: tiers.map(t => t < 0 ? '-' : t).join(''), coins: coinsForDig(tiers, mode), ...(mode === 'daily' ? { day: dig.day || int(String(dig.packId).slice(1)) } : {}) };
      const box = storage.get('outbox', []).filter(x => x.id !== id || x.uid !== uid); box.push(entry); storage.set('outbox', box.slice(-20));
      const kept = () => new NetError('queued', 'No connection. This dig is kept on your device and will be added to your account when you are back online.');
      const r = await within(flush(id), 10000, kept).catch(e => { throw friendly(e).code === 'offline' ? kept() : e; }); if (r === 'waiting') throw new NetError('queued', 'This dig will be added to your account in a moment.'); if (r === 'refused') throw new NetError('refused', 'This dig could not be saved.');
      return { saved: true, id, coins: entry.coins };
    }),
    /** Newest first: solo, daily and multiplayer. */
    history: (limit = 50) => explain(async () => { const out = []; (await within(fb.get(fb.query(at('history/' + uidOf()), fb.orderByChild('ts'), fb.limitToLast(limit))))).forEach(s => { out.push({ id: s.key, ...s.val() }); }); return out.reverse(); }),
    flush: () => flush(),
    /** Moves guest progress into a new account (once), or just the used question sets into an existing one. */
    importGuest: local => explain(async () => {
      const uid = uidOf(), b = `users/${uid}/`; await ensureProfile(auth.currentUser.displayName || local.name); const seen = await mergeSeen(local.seen || []), cur = await read('users/' + uid), s = local.stats || {}, digs = Math.min(2000, int(s.digs));
      if (!cur || cur.imported || int(cur.stats && cur.stats.digs) || cur.lastBuy || !digs) return { merged: 'seen', seen };
      const room = Math.min(CAP, digs * 700), owned = {}, spent = Object.fromEntries(TYPES.map(t => [t, 0])); let used = 0;
      for (const it of ALL_ITEMS) if (it.price > 0 && local.owned && local.owned[it.id] && !(cur.owned && cur.owned[it.id]) && used + it.price <= room) { owned[it.id] = true; used += it.price; spent[it.type] += it.price; }
      const coins = Math.min(int(local.coins), room - used), tiers = Object.fromEntries(TIERS.map(t => [t, Math.min(digs * 7, int(s.tiers && s.tiers[t]))])), small = o => Object.fromEntries(MODES.filter(m => o && int(o[m])).map(m => [m, Math.min(digs, int(o[m]))]));
      const up = { [b + 'coins']: (cur.coins || 0) + coins, [b + 'imported']: { ts: now(), digs, coins, spent }, [b + 'stats']: { digs, best: Math.min(8400, int(s.best)), totalDepth: Math.min(digs * 8400, int(s.totalDepth)), motherlodes: Math.min(digs * 7, int(s.motherlodes)), tiers, streak: Math.min(digs, int(s.streak)), lastDaily: int(s.lastDaily), mpGames: Math.min(digs, int(s.mpGames)), wins: small(s.wins), losses: small(s.losses) } };
      for (const id of Object.keys(owned)) up[b + 'owned/' + id] = true; for (const t of TYPES) { const id = local.equip && local.equip[t]; if (id && (id === DEFAULTS[t] || owned[id])) up[b + 'equip/' + t] = id; }
      const fits = h => { let lo = 0, hi = 0; for (const c of h.tiers) if (c !== '-') { lo += LEVELS[c].lo; hi += LEVELS[c].hi; } return h.depth >= lo && h.depth <= hi; };
      for (const h of (local.history || []).slice(0, 60)) if (h && /^[sd]\d{1,8}$/.test(h.packId) && /^[-0-5]{7}$/.test(String(h.tiers)) && fits(h)) up[`history/${uid}/${h.packId}`] = { mode: h.mode === 'daily' ? 'daily' : 'solo', packId: h.packId, depth: Math.min(8400, int(h.depth)), tiers: String(h.tiers), coins: Math.min(700, int(h.coins)), ts: Math.min(int(h.ts) || 1, cx.serverNow() - 1000), old: true };
      await write(up); return { merged: 'all', seen, coins, items: Object.keys(owned).length };
    }),
  };

  // ---- the outbox: digs that still have to reach the database ----------------------------------------------------
  let flushing = null, later = null;
  function flush(watchId) { const run = (flushing || Promise.resolve()).catch(() => {}).then(() => drain(watchId)); flushing = run; return run; }
  async function drain(watchId) {
    const u = auth.currentUser; let result = 'saved'; if (!u) return 'waiting';
    for (const d of storage.get('outbox', []).filter(d => d.uid === u.uid)) {
      const r = await saveDig(d); if (r !== 'waiting') storage.set('outbox', storage.get('outbox', []).filter(x => x.id !== d.id || x.uid !== d.uid)); if (d.id === watchId) result = r;
      if (r === 'waiting') { if (watchId && d.id !== watchId) result = 'waiting'; clearTimeout(later); later = setTimeout(() => flush().catch(() => {}), GAP + 1500); break; }
    }
    return result;
  }
  async function saveDig(d) {
    const b = `users/${d.uid}/`, count = t => d.tiers.split(String(t)).length - 1;
    for (let i = 0; i < 3; i++) {
      const cur = shapeProfile(await read('users/' + d.uid)); if (!cur) { await ensureProfile(auth.currentUser.displayName); continue; } if (await read(`history/${d.uid}/${d.id}/ts`)) return 'saved';
      const s = cur.stats, up = { [`history/${d.uid}/${d.id}`]: { mode: d.mode, packId: d.packId, depth: d.depth, tiers: d.tiers, coins: d.coins, ts: now(), ...(d.day ? { day: d.day } : {}) }, [b + 'coins']: fb.increment(d.coins), [b + 'lastDig']: { id: d.id, ts: now() }, [b + 'stats/digs']: fb.increment(1), [b + 'stats/totalDepth']: fb.increment(d.depth), [b + 'stats/best']: Math.max(s.best, d.depth) };
      if (count(5)) up[b + 'stats/motherlodes'] = fb.increment(count(5)); for (const t of TIERS) if (count(t)) up[`${b}stats/tiers/${t}`] = fb.increment(count(t));
      if (d.mode === 'daily') { up[b + 'stats/streak'] = s.lastDaily === d.day - 1 ? s.streak + 1 : 1; up[b + 'stats/lastDaily'] = d.day; }
      try { await fb.update(at('/'), up); if (d.mode === 'daily') await submitDaily({ day: d.day, depth: d.depth, dig: d.id, name: cur.name }).catch(() => {}); return 'saved'; } catch (e) {
        if (!isDenied(e)) throw e; if (await read(`history/${d.uid}/${d.id}/ts`)) return 'saved'; if (cur.lastDig && cx.serverNow() - cur.lastDig.ts < GAP) return 'waiting';
        if (!await read(`seen/${d.uid}/${d.packId}`)) await reserve(d.packId).catch(() => {}); await sleep(250);
      }
    }
    return 'refused';
  }
  cx.onOnline = () => { if (auth.currentUser && storage.get('outbox', []).length) flush().catch(() => {}); };

  // ---- question sets this account has used -----------------------------------------------------------------------
  async function loadSeen() { return new Set(Object.keys(await read('seen/' + uidOf()) || {})); }
  async function mergeSeen(ids) {
    for (let i = 0; i < 4; i++) { const have = await loadSeen(), todo = [...new Set(ids)].filter(p => /^[A-Za-z0-9_-]{1,40}$/.test(p) && !have.has(p)); if (!todo.length) return i ? ids.length || 0 : 0; const uid = uidOf(); try { for (let k = 0; k < todo.length; k += 400) await write(Object.fromEntries(todo.slice(k, k + 400).map(p => [`seen/${uid}/${p}`, now()]))); return todo.length; } catch (e) { if (!isDenied(e)) throw e; } } return 0;
  }
  /** Books a question set before its first prompt is shown. The rules only allow this once per account, on any device. */
  async function reserve(packId, used) {
    const ok = await book(packId); if (ok && used && /^s\d/.test(packId)) read('usage/solo').then(n => used > (n || 0) ? fb.set(at('usage/solo'), (n || 0) + 1) : null).catch(() => {}); return ok; // lets the question generator know how much is left
  }
  async function book(packId) {
    const path = `seen/${uidOf()}/${packId}`; if (await read(path)) return false; try { await within(fb.set(at(path), now())); return true; } catch (e) { if (isDenied(e) && await read(path)) return false; throw e; }
  }
  const seen = { load: () => explain(loadSeen), reserve: (id, used) => explain(() => reserve(id, used)), merge: ids => explain(() => mergeSeen(ids)) };

  // ---- daily board and reports -----------------------------------------------------------------------------------
  async function submitDaily({ day, depth, dig, name }) {
    const uid = uidOf(); if (await read(`daily/${day}/${uid}/ts`)) return false; if (!dig) { const mine = (await profile.history(100)).find(h => h.packId === 'd' + day); if (!mine) return false; dig = mine.id; depth = mine.depth; }
    if (!name) name = await read(`users/${uid}/name`); await write({ [`daily/${day}/${uid}`]: { name, depth, dig, ts: now() } }); return true;
  }
  const board = {
    daily: day => explain(async () => { const out = []; (await within(fb.get(fb.query(at('daily/' + int(day)), fb.orderByChild('depth'), fb.limitToLast(50))))).forEach(s => { const v = s.val(); out.push({ uid: s.key, name: v.name, depth: v.depth, ts: v.ts }); }); return out.sort((a, b) => b.depth - a.depth || a.ts - b.ts); }),
    submitDaily: d => explain(() => submitDaily(typeof d === 'object' ? d : { day: d })),
  };
  const report = r => explain(async () => { if (!auth.currentUser) await authApi.ensureGuest(); const cut = (s, n) => String(s == null ? '' : s).slice(0, n) || '-'; await write({ ['reports/' + push()]: { uid: uidOf(), ts: now(), packId: cut(r.packId, 40), qid: cut(r.qid, 80), prompt: cut(r.prompt, 160), text: cut(r.text, 90) } }); return true; });
  return { auth: authApi, profile, seen, board, report, mergeSeen };
}
