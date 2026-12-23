// Settings, guest progress and the signed-in player, behind one object the screens can use.
import { DEFAULTS, ITEMS } from './cosmetics/catalog.js';
import { coinsForDig } from './engine/tiers.js';
const mem = {};
export const store = {
  get(k, d) { try { const v = localStorage.getItem('ml.' + k); return v == null ? (k in mem ? mem[k] : d) : JSON.parse(v); } catch { return k in mem ? mem[k] : d; } },
  set(k, v) { mem[k] = v; try { localStorage.setItem('ml.' + k, JSON.stringify(v)); } catch { /* private window: kept in memory */ } },
  del(k) { delete mem[k]; try { localStorage.removeItem('ml.' + k); } catch { /* fine */ } },
};
export const settings = Object.assign({ sound: true, music: true, reduced: matchMedia('(prefers-reduced-motion: reduce)').matches, quality: 'high' }, store.get('settings', {}));
export const saveSettings = () => store.set('settings', settings);
export const blankStats = () => ({ digs: 0, best: 0, totalDepth: 0, motherlodes: 0, tiers: { 0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0 }, streak: 0, lastDaily: 0, wins: {}, losses: {}, mpGames: 0 });
const blank = () => ({ name: 'Guest ' + (1000 + Math.floor(Math.random() * 9000)), coins: 0, owned: {}, equip: { ...DEFAULTS }, stats: blankStats(), createdAt: Date.now() });
export const normalise = p => { const b = blank(), s = { ...blankStats(), ...((p && p.stats) || {}) }; s.tiers = { ...blankStats().tiers, ...(s.tiers || {}) }; return { ...b, ...(p || {}), equip: { ...DEFAULTS, ...((p && p.equip) || {}) }, owned: { ...((p && p.owned) || {}) }, stats: s }; };
export function applyDig(p, dig) {
  const s = p.stats; p.coins += dig.coins; s.digs++; s.best = Math.max(s.best, dig.depth); s.totalDepth += dig.depth; for (const t of dig.tiers) if (t >= 0) s.tiers[t] = (s.tiers[t] || 0) + 1; s.motherlodes = s.tiers[5];
  if (dig.mode === 'daily' && dig.day) { s.streak = s.lastDaily === dig.day - 1 ? s.streak + 1 : s.lastDaily === dig.day ? s.streak : 1; s.lastDaily = dig.day; } return p;
}
class Player {
  constructor() { this.subs = new Set(); this.user = null; this.backend = null; this.ready = Promise.resolve(); const g = store.get('guest', null); this.local = { profile: normalise(g && g.profile), seen: new Set((g && g.seen) || []), history: (g && g.history) || [] }; if (!g) this.saveLocal(); this.profile = this.local.profile; this.seen = new Set(this.local.seen); this.busy = Promise.resolve(); }
  /** Playing without an account. */
  get guest() { return !this.user || this.user.guest; }
  get signedIn() { return !!this.user && !this.user.guest; }
  /** True when progress lives in the database: accounts, and guests who have opened multiplayer. */
  get cloud() { return !!this.user; }
  get key() { return this.user ? this.user.uid : 'g'; }
  on(cb) { this.subs.add(cb); cb(this); return () => this.subs.delete(cb); }
  emit() { for (const cb of [...this.subs]) try { cb(this); } catch (e) { console.error(e); } }
  saveLocal() { store.set('guest', { profile: this.local.profile, seen: [...this.local.seen], history: this.local.history.slice(0, 60) }); }
  attach(backend) { this.backend = backend; if (!backend || backend.mode === 'offline') return; this.ready = new Promise(res => { backend.auth.onChange(u => { this.busy = this.busy.then(() => this.setUser(u)).catch(e => console.error(e)).then(res); }); setTimeout(res, 6000); }); }
  async setUser(user) {
    const same = this.user && user && this.user.uid === user.uid; this.user = user;
    if (same) { this.emit(); return; }
    if (this.unwatch) { this.unwatch(); this.unwatch = null; }
    if (!user) { this.profile = this.local.profile; this.seen = new Set(this.local.seen); this.emit(); return; }
    if (user.guest) await this.moveLocal(); // a guest's own progress comes along the first time they go online
    this.profile = normalise({ name: user.name || this.local.profile.name }); await new Promise(res => { this.unwatch = this.backend.profile.watch(p => { if (p) { this.profile = normalise(p); this.emit(); res(); } }); setTimeout(res, 5000); });
    try { this.seen = new Set([...await this.backend.seen.load(), ...this.local.seen]); } catch { this.seen = new Set(this.local.seen); } this.emit();
  }
  /** Copies local guest progress into the current account: everything for a new account, only the used digs for an existing one. */
  async moveLocal() {
    const uid = this.user.uid; let r; try { r = await this.backend.profile.importGuest({ ...this.local.profile, seen: [...this.local.seen], history: this.local.history }); } catch (e) { console.warn('Could not move guest progress yet', e); return; }
    const d = store.get('daily', {}); for (const k of Object.keys(d)) if (k.startsWith('g:') && !d[uid + k.slice(1)]) d[uid + k.slice(1)] = d[k]; store.set('daily', d);
    if (r && r.merged === 'all') { const name = this.local.profile.name; this.local.profile = normalise({ name }); this.local.history = []; this.saveLocal(); }
  }
  /** Multiplayer and reports need an identity; guests get an anonymous one. */
  async goOnline() { if (!this.user) await this.backend.auth.ensureGuest({ name: this.local.profile.name, equip: this.local.profile.equip }); for (let i = 0; i < 120 && !this.user; i++) await new Promise(r => setTimeout(r, 50)); await this.busy; }
  owns(id) { const it = ITEMS[id]; return !!it && (it.price === 0 || !!this.profile.owned[id]); }
  /** Marks a dig as used before its first prompt is shown. False = another device already used it. */
  async reserve(id) {
    if (this.seen.has(id)) return false;
    if (this.cloud) { let n = 1; for (const x of this.seen) if (x[0] === id[0]) n++; const ok = await this.backend.seen.reserve(id, n); this.seen.add(id); return ok; }
    this.seen.add(id); this.local.seen.add(id); this.saveLocal(); return true;
  }
  allSeen() { return this.seen; }
  async recordDig({ mode, day, packId, depth, tiers }) {
    const dig = { mode, packId, depth, tiers, coins: coinsForDig(tiers, mode) }; if (day) dig.day = day;
    if (mode === 'daily') { const d = store.get('daily', {}); d[this.key + ':' + day] = { depth, tiers }; store.set('daily', d); }
    if (this.cloud) { try { await this.backend.profile.recordDig(dig); dig.saved = true; } catch (e) { dig.saved = false; dig.error = e; } return dig; }
    applyDig(this.local.profile, dig); this.local.history.unshift({ ...dig, tiers: dig.tiers.map(t => t < 0 ? '-' : t).join(''), ts: Date.now() }); this.saveLocal(); dig.saved = true; this.emit(); return dig;
  }
  async history(n = 40) { return this.cloud ? this.backend.profile.history(n) : this.local.history; }
  dailyResult(day) { return store.get('daily', {})[this.key + ':' + day] || null; }
  async buy(id) {
    const it = ITEMS[id]; if (!it || this.owns(id)) return; if (this.profile.coins < it.price) throw Object.assign(new Error(`You need ${it.price - this.profile.coins} more coins.`), { code: 'coins' });
    if (this.cloud) return this.backend.profile.buy(id);
    this.local.profile.coins -= it.price; this.local.profile.owned[id] = true; this.saveLocal(); this.emit();
  }
  async equip(type, id) { if (!this.owns(id) && !this.cloud) return; if (this.cloud) return this.backend.profile.equip(type, id); this.local.profile.equip[type] = id; this.saveLocal(); this.emit(); }
  async setName(name) { name = name.trim().slice(0, 18); if (name.length < 2) throw new Error('Use at least 2 characters.'); if (this.cloud) return this.backend.profile.setName(name); this.local.profile.name = name; this.saveLocal(); this.emit(); }
  async report(r) { const list = store.get('reports', []); list.push({ ...r, ts: Date.now() }); store.set('reports', list.slice(-50)); if (!this.backend || this.backend.mode === 'offline') return; await this.goOnline(); await this.backend.report(r); }
}
export const player = new Player();
