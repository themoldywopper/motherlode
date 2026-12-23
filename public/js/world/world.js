// The underground world: flat colours and square blocks on one canvas.
// Everything is measured in "art pixels" (one art pixel = `u` device pixels), so the picture stays crisp on every screen.
import { LAYERS, TIERS, layerAt, tierInfo } from '../engine/tiers.js';
import { ITEMS, cleanLoadout } from '../cosmetics/catalog.js'; import { sprite, gem } from '../cosmetics/sprites.js'; import { Bits, burst } from './bits.js';

const PPM = 1.15;            // art pixels per metre
const TILE = 128, FOOT = 14; // size of a ground tile; height of the digger above its drill
const SKY = ['#b9d5e2', '#c9dfe8'], GRASS = ['#6fae52', '#5c9643', '#83c064'];
// base colour, darker specks, lighter specks, shaft colour, dust colours
const GROUND = [
  { base: '#8a6446', dark: '#7a573c', lite: '#997253', hole: '#4b3626', dust: ['#a57d5b', '#7a573c'] },
  { base: '#a4684a', dark: '#93593d', lite: '#b47757', hole: '#57352a', dust: ['#c08663', '#8d5439'] },
  { base: '#686b72', dark: '#5a5d64', lite: '#777a82', hole: '#35373c', dust: ['#8d9098', '#55585e'] },
  { base: '#8c8268', dark: '#7b7259', lite: '#9b9177', hole: '#48422f', dust: ['#aba188', '#746b53'] },
  { base: '#3d5a62', dark: '#334d55', lite: '#48676f', hole: '#1c2b30', dust: ['#5f8089', '#2f474e'] },
  { base: '#4d437c', dark: '#41386b', lite: '#5a508c', hole: '#241f3f', dust: ['#7a6fb4', '#3d3465'] },
  { base: '#5b2b27', dark: '#4b221f', lite: '#6b3530', hole: '#2a1110', dust: ['#e8703a', '#7a3a33'] },
  { base: '#2d1a26', dark: '#24141f', lite: '#3a2331', hole: '#130a10', dust: ['#f2c230', '#4a2d3e'] },
];
const DRILL_TIME = [0.9, 1.15, 1.45, 1.8, 2.2, 2.9], SHOW = [0.7, 0.9, 1.15, 1.45, 1.9, 3.4], BITS = [10, 18, 28, 44, 64, 110];
const mix = h => { h = Math.imul(h ^ (h >>> 16), 0x85ebca6b); h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35); return h ^ (h >>> 16); };
const hash = (a, b = 0, c = 0) => (mix(mix(mix((a | 0) + 0x9e3779b9) + (b | 0)) + (c | 0)) >>> 0) / 4294967296;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, ease = k => k < 0.5 ? 2 * k * k : 1 - (2 - 2 * k) * (2 - 2 * k) / 2;
const layerIndex = d => { let i = 0; while (i < LAYERS.length - 1 && d >= LAYERS[i + 1].at) i++; return i; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };

/** One repeating square of ground, drawn once per layer. */
function groundTile(i) {
  const c = canvas(TILE, TILE), g = c.getContext('2d'), G = GROUND[i], r = (x, y, w, h, col) => { g.fillStyle = col; for (const ox of [0, -TILE]) for (const oy of [0, -TILE]) g.fillRect(x + ox, y + oy, w, h); };
  g.fillStyle = G.base; g.fillRect(0, 0, TILE, TILE);
  for (let k = 0; k < 46; k++) { const x = Math.floor(hash(k, i, 1) * 32) * 4, y = Math.floor(hash(k, i, 2) * 32) * 4, col = hash(k, i, 3) < 0.6 ? G.dark : G.lite; r(x, y, 4 + 4 * Math.floor(hash(k, i, 4) * 3), 4, col); if (hash(k, i, 5) < 0.35) r(x + 4, y + 4, 4, 4, col); }
  const at = n => [Math.floor(hash(n, i, 6) * 28) * 4 + 4, Math.floor(hash(n, i, 7) * 28) * 4 + 4];
  if (i === 2) for (let n = 0; n < 4; n++) { const [x, y] = at(n); r(x, y, 12, 8, G.dark); r(x, y, 8, 4, G.lite); }
  if (i === 3) for (let n = 0; n < 2; n++) { const [x, y] = at(n), b = '#d9d0b4'; r(x + 2, y + 2, 12, 2, b); r(x, y, 3, 3, b); r(x, y + 3, 3, 3, b); r(x + 13, y, 3, 3, b); r(x + 13, y + 3, 3, 3, b); }
  if (i === 3) { const [x, y] = at(9), b = '#cdc4a6'; r(x, y, 10, 2, b); r(x + 8, y + 2, 2, 8, b); r(x + 2, y + 8, 6, 2, b); r(x + 2, y + 4, 2, 4, b); r(x + 4, y + 4, 2, 2, b); }
  if (i === 4) for (let n = 0; n < 2; n++) { const [x, y] = at(n); r(x + 4, y, 24, 4, G.hole); r(x, y + 4, 32, 8, G.hole); r(x + 4, y + 12, 20, 4, G.hole); r(x + 8, y + 4, 2, 4, G.dark); r(x + 20, y + 4, 2, 6, G.dark); }
  if (i === 5) for (let n = 0; n < 5; n++) { const [x, y] = at(n), b = ['#a58be8', '#7fc4e8', '#d48be0'][n % 3]; r(x, y + 2, 2, 6, b); r(x + 2, y, 2, 8, '#e6dcff'); r(x + 4, y + 3, 2, 5, b); }
  if (i === 6) for (let n = 0; n < 5; n++) { const [x, y] = at(n); r(x, y, 16, 4, '#e8622c'); r(x + 12, y + 4, 4, 8, '#e8622c'); r(x + 4, y, 4, 4, '#ffb03a'); }
  if (i === 7) for (let n = 0; n < 7; n++) { const [x, y] = at(n); r(x, y, 4, 4, '#f2c230'); r(x + 4, y + 4, 4, 4, '#c99a1c'); }
  return c;
}

export class World {
  constructor(cv, { reducedMotion = false, quality = 'high' } = {}) {
    this.cv = cv; this.g = cv.getContext('2d', { alpha: false }); this.cbs = {}; this.reduced = reducedMotion; this.quality = quality; this.mode = 'menu'; this._d = 0; this.y = 0; this.cam = 0; this.t = 0; this.tension = 0; this.shakeA = 0; this.turn = 0; this.drilling = 0; this.bits = new Bits(); this.trail = new Bits(120); this.rivals = []; this.look = cleanLoadout(); this.tiles = []; this.cracks = []; this.ores = []; this.pop = null; this.glow = null; this.jb = null;
    this.loop = now => { this.raf = requestAnimationFrame(this.loop); const dt = Math.min(0.05, (now - (this.last || now)) / 1000); this.last = now; if (this.quality === 'low' && (this.odd = !this.odd) && !this.jb) { this.held = (this.held || 0) + dt; return; } this.step(dt + (this.held || 0)); this.held = 0; this.draw(); };
    this.resize(); addEventListener('resize', () => this.resize());
  }
  get depth() { return this._d; }
  on(e, cb) { (this.cbs[e] ||= new Set()).add(cb); return () => this.cbs[e].delete(cb); }
  emit(e, data) { for (const f of this.cbs[e] || []) try { f(data || {}); } catch (x) { console.error(x); } }
  start() { if (!this.raf) { this.last = 0; this.raf = requestAnimationFrame(this.loop); } }
  stop() { cancelAnimationFrame(this.raf); this.raf = 0; this.finish(); }
  resize() {
    const w = innerWidth, h = Math.max(innerHeight, this.cv.clientHeight || 0), dpr = Math.min(this.quality === 'low' ? 1 : 2, devicePixelRatio || 1), css = w < 700 ? 3 : w < 1500 ? 4 : 5; this.u = Math.max(1, Math.round(css * dpr)); this.cv.width = Math.ceil(w * dpr); this.cv.height = Math.ceil(h * dpr); this.vw = this.cv.width / this.u; this.vh = this.cv.height / this.u; this.lanes();
  }
  setReducedMotion(b) { this.reduced = !!b; if (b) this.shakeA = 0; }
  setQuality(q) { if (q !== this.quality) { this.quality = q; this.resize(); } }
  setLoadout(l) { this.look = cleanLoadout({ ...this.look, ...l }); }
  setMode(m) { if (m === this.mode) return; this.mode = m; if (m === 'menu') { this.reset(0); this.rivals = []; } }
  reset(depth = 0) { this.finish(); this._d = Math.max(0, +depth || 0); this.y = this.cam = this._d * PPM; this.shakeA = this.drilling = this.tension = 0; this.cracks = []; this.ores = []; this.pop = this.glow = null; this.bits.clear(); this.trail.clear(); for (const r of this.rivals) { r.d = r.to = this._d; } }
  setTension(x) { this.tension = clamp(+x || 0); }

  // One animation at a time; a safety timer finishes it if the tab is hidden and frames stop.
  job(sec, step, end) { this.finish(); return new Promise(res => { const j = { t: 0, sec, step, end, res }; j.timer = setTimeout(() => { if (this.jb === j) this.finish(); }, sec * 1000 + 1200); this.jb = j; }); }
  finish() { const j = this.jb; if (!j) return; this.jb = null; clearTimeout(j.timer); try { j.end && j.end(); } finally { j.res(); } }
  shake(a) { if (!this.reduced) this.shakeA = Math.max(this.shakeA, a); }
  dust(n, x, y, up = 30) { const C = GROUND[layerIndex(this._d)].dust; if (this.reduced) n = Math.ceil(n / 3); for (let i = 0; i < n; i++) this.bits.add({ x: x + (Math.random() - 0.5) * 14, y, vx: (Math.random() - 0.5) * 56, vy: -Math.random() * up - 6, g: 120, life: 0.4 + Math.random() * 0.4, s: Math.random() < 0.4 ? 2 : 1, c: C[Math.random() * 2 | 0] }); }

  /** The held breath before a reveal: the ground cracks and trembles. */
  suspense(ms = 900) {
    let next = 0; this.cracks = []; return this.job(ms / 1000, (k, dt) => { next -= dt; this.drilling = 0.25 + k * 0.4; this.shake(0.35 + k * 0.5); if (next <= 0 && this.cracks.length < 7) { next = ms / 7000; this.crack(); this.dust(2, 0, this.y + 6, 18); } }, () => { this.drilling = 0; });
  }
  crack() { const n = this.cracks.length, dir = [-1, 1, 0][n % 3], p = [[dir * 3, 6]]; for (let i = 0; i < 5; i++) { const [x, y] = p[p.length - 1]; p.push([x + dir * (1 + Math.random() * 3 | 0) + (dir ? 0 : (Math.random() * 5 | 0) - 2), y + 1 + (Math.random() * 3 | 0)]); } this.cracks.push(p); this.emit('crack'); }
  /** Drills to a new depth and lands with a thump. */
  drillTo(depth, { tier = 0 } = {}) {
    const a = this._d, b = Math.max(a, +depth || 0), sec = Math.max(0.35, (DRILL_TIME[clamp(tier | 0, 0, 5)]) * (this.reduced ? 0.75 : 1)); let li = layerIndex(a), acc = 0; this.cracks = []; if (a === 0) this.breakTurf();
    return this.job(sec, (k, dt) => {
      this._d = a + (b - a) * ease(k); this.y = this._d * PPM; this.drilling = 1; this.shake(0.4); acc += dt * (this.reduced ? 14 : 46); while (acc > 1) { acc--; this.dust(1, 0, this.y + 5, 46); const C = ITEMS[this.look.trail].c; if (Math.random() < 0.5) this.trail.add({ x: (Math.random() - 0.5) * 14, y: this.y - FOOT, vx: (Math.random() - 0.5) * 4, vy: -4 - Math.random() * 10, g: 0, life: 0.9 + Math.random() * 0.8, s: 1 + (Math.random() < 0.35), c: C[Math.random() * C.length | 0] }); }
      const n = layerIndex(this._d); if (n !== li) { li = n; this.shake(1.2); this.dust(16, 0, this.y + 4, 60); this.emit('layer', { name: LAYERS[n].name, index: n }); }
    }, () => { this._d = b; this.y = b * PPM; this.drilling = 0; if (b > a) { this.shake(1 + tier * 0.4); this.dust(8 + tier * 4, 0, this.y + 5, 60); this.emit('impact', { tier }); } });
  }
  breakTurf() { for (let i = 0; i < 14; i++) this.bits.add({ x: (Math.random() - 0.5) * 18, y: 0, vx: (Math.random() - 0.5) * 70, vy: -30 - Math.random() * 40, g: 150, life: 0.7, s: 2, c: GRASS[i % 3] }); }
  /** Shows the find. Each tier is a bigger version of the same calm language: a gem, a burst of blocks, then ore in the walls. */
  reveal(tier) {
    const T = clamp(tier | 0, 0, 5), color = tierInfo(T).color, item = ITEMS[this.look.reveal], n = Math.ceil(BITS[T] * (this.reduced ? 0.3 : this.quality === 'low' ? 0.5 : 1)); this.pop = { c: color, t: 0, big: T >= 4, tier: T }; burst(this.bits, item, 0, this.y - 18, color, n, 0.5 + T * 0.13);
    if (T >= 3) { this.ores = Array.from({ length: [0, 0, 0, 8, 14, 34][T] }, (_, i) => ({ x: (i % 2 ? 1 : -1) * (14 + Math.floor(hash(i, this._d, 8) * (T === 5 ? 60 : 28))), y: this.y - 34 + Math.floor(hash(i, this._d, 9) * 62), at: i * 0.03, c: color })); this.glow = { c: color, t: 0, a: T === 5 ? 0.3 : 0.14 }; } this.shake(0.4 + T * 0.45); let next = 0.5;
    return this.job(SHOW[T], (k, dt) => { next -= dt; if (T === 5 && next <= 0) { next = 0.45; this.shake(1.4); burst(this.bits, k > 0.3 ? { shape: 'rain', c: ['#ffd447', '#fff2b0', '#e0a52a'] } : item, 0, this.y - 18, color, this.reduced ? 8 : 34, 1.1); } }, () => { this.glow = null; });
  }
  miss() { this.dust(10, 0, this.y + 5, 26); return this.job(0.5, k => { this.drilling = k < 0.5 ? 0.2 : 0; }, () => { this.drilling = 0; }); }

  // ---- other players ----
  setRivals(list = []) { this.rivals = list.map(o => ({ ...o, look: cleanLoadout(o), d: 0, to: 0, online: true })); this.lanes(); }
  lanes() { if (!this.rivals.length) return; const n = Math.ceil(this.rivals.length / 2), w = Math.max(18, Math.min(34, (this.vw / 2 - 20) / n)); this.rivals.forEach((r, i) => { r.x = (i % 2 ? 1 : -1) * (12 + w * (Math.floor(i / 2) + 0.55)); }); }
  rivalTo(id, d) { const r = this.rivals.find(x => x.id === id); if (r) { r.to = Math.max(0, +d || 0); if (r.to < r.d) r.d = r.to; r.speed = Math.max(60, (r.to - r.d) / 1.6); } }
  setRivalOnline(id, on) { const r = this.rivals.find(x => x.id === id); if (r) r.online = !!on; }

  step(dt) {
    this.t += dt; const j = this.jb; if (j) { j.t += dt; j.step && j.step(clamp(j.t / j.sec), dt); if (this.jb === j && j.t >= j.sec) this.finish(); }
    for (const r of this.rivals) if (r.d < r.to) r.d = Math.min(r.to, r.d + r.speed * dt);
    this.turn += dt * (this.drilling ? 10 + this.drilling * 16 : 0); const target = this.y + this.drilling * 6; this.cam += (target - this.cam) * (1 - Math.exp(-dt * 9)); this.cam = clamp(this.cam, target - 16, target + 16); // follows softly, never loses the digger
    this.shakeA *= Math.exp(-dt * 7); if (this.shakeA < 0.05) this.shakeA = 0; if (this.pop) this.pop.t += dt; if (this.glow) this.glow.t += dt; for (const o of this.ores) o.at -= dt; this.bits.step(dt); this.trail.step(dt);
  }
  tile(i) { return this.tiles[i] ||= groundTile(i); }
  /** Edge between two layers, a little uneven. */
  edge(i, col) { return Math.round(LAYERS[i].at * PPM) + Math.floor(hash(col, i, 11) * 4) * 2 - 3; }
  draw() {
    const g = this.g, u = this.u, vw = this.vw, vh = this.vh, anchor = this.mode === 'menu' ? Math.round(vh * 0.46) : Math.round(vh * 0.38), sh = this.shakeA + (this.reduced ? 0 : this.tension * 0.25);
    g.setTransform(1, 0, 0, 1, 0, 0); g.imageSmoothingEnabled = false; const jx = sh > 0.3 ? Math.round((Math.random() - 0.5) * 2 * sh) : 0, jy = sh > 0.3 ? Math.round((Math.random() - 0.5) * 2 * sh) : 0, camY = Math.round(this.cam * u) / u, ox = Math.round(this.cv.width / 2 / u) + jx, oy = anchor - camY + jy, top = -oy - 2, bot = top + vh + 4, left = -ox - 2, right = left + vw + 4;
    g.setTransform(u, 0, 0, u, ox * u, Math.round(oy * u));
    if (top < 6) this.surface(g, top, left, right, camY);
    // ground, one tile pattern per layer
    for (let i = 0; i < LAYERS.length; i++) {
      const y0 = i ? LAYERS[i].at * PPM : 0, y1 = LAYERS[i + 1] ? LAYERS[i + 1].at * PPM : 1e6; if (y1 < top - 8 || y0 > bot + 8) continue; const T = this.tile(i), from = Math.max(y0, top), to = Math.min(y1, bot);
      g.save(); g.beginPath(); g.rect(left, Math.floor(from), right - left, Math.ceil(to - from) + 1); g.clip(); for (let ty = Math.floor(from / TILE) * TILE; ty < to; ty += TILE) for (let tx = Math.floor(left / TILE) * TILE; tx < right; tx += TILE) g.drawImage(T, tx, ty);
      this.far(g, i, from, to, left, right, camY); g.restore();
      if (i && y0 > top - 8 && y0 < bot + 8) for (let c = Math.floor(left / 4); c * 4 < right; c++) { const e = this.edge(i, c), b = Math.round(y0); if (e > b) { g.fillStyle = GROUND[i - 1].base; g.fillRect(c * 4, b, 4, e - b); } else if (e < b) { g.fillStyle = GROUND[i].base; g.fillRect(c * 4, e, 4, b - e); } }
    }
    if (top < 6) { for (let c = Math.floor(left / 4); c * 4 < right; c++) { g.fillStyle = GRASS[hash(c, 1) < 0.5 ? 0 : 1]; g.fillRect(c * 4, 0, 4, 5 + Math.floor(hash(c, 2) * 3) * 2); if (hash(c, 3) < 0.28) { g.fillStyle = GRASS[2]; g.fillRect(c * 4 + 1, -2, 1, 2); } } }
    for (const r of this.rivals) if (r.d > 0) this.shaft(g, r.x, r.d, 9, top, bot, 3);
    if (this._d > 0) this.shaft(g, 0, this._d, 11, top, bot, 0);
    for (const o of this.ores) if (o.at <= 0) { g.fillStyle = o.c; g.fillRect(o.x, o.y, 4, 4); g.fillStyle = 'rgba(255,255,255,.55)'; g.fillRect(o.x, o.y, 2, 2); }
    this.trail.draw(g); const groundY = this._d > 0 ? this.y : -6;
    if (this.cracks.length) { g.fillStyle = GROUND[layerIndex(this._d)].hole; const cy = this._d > 0 ? this.y : -4; for (const p of this.cracks) for (let i = 0; i < p.length - 1; i++) { const [x, y] = p[i], [x2, y2] = p[i + 1]; g.fillRect(Math.min(x, x2), Math.round(cy + y), Math.abs(x2 - x) + 1, 1); g.fillRect(x2, Math.round(cy + y), 1, y2 - y + 1); } }
    for (const r of this.rivals) this.rival(g, r, top, bot);
    this.body(g, 0, groundY, this.look, this.drilling, this.t, this._d === 0 && !this.drilling);
    this.bits.draw(g); this.gem(g);
    if (this.glow && !this.reduced) { const k = Math.min(1, this.glow.t * 5) * Math.exp(-this.glow.t * 1.4); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = this.glow.a * k; g.fillStyle = this.glow.c; g.fillRect(0, 0, this.cv.width, this.cv.height); g.globalAlpha = 1; }
    if (this.tension > 0) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = this.tension * 0.5; g.fillStyle = '#c8402e'; const w = Math.round(u * 2); g.fillRect(0, 0, this.cv.width, w); g.fillRect(0, 0, w, this.cv.height); g.fillRect(this.cv.width - w, 0, w, this.cv.height); g.globalAlpha = 1; }
  }
  surface(g, top, left, right, camY) {
    g.fillStyle = SKY[0]; g.fillRect(left, top, right - left, -top + 1); g.fillStyle = SKY[1]; g.fillRect(left, Math.max(top, -34 + camY * 0.5), right - left, 40);
    const hill = (k, h, col, seed) => { g.fillStyle = col; const s = camY * k; for (let c = Math.floor(left / 8); c * 8 < right; c++) { const y = Math.round((Math.sin(c * 0.21 + seed) + Math.sin(c * 0.09 + seed * 2)) * h / 4 / 2) * 2 - h; g.fillRect(c * 8, y + Math.round(s), 8, 200); } }; hill(0.45, 26, '#a5c4b4', 1.3); hill(0.25, 14, '#8ab58f', 4.1);
    const drift = this.reduced ? 0 : this.t * 1.5; for (let i = 0; i < 4; i++) { const span = right - left + 60, x = Math.round(((hash(i, 5) * span + drift * (0.6 + i * 0.2)) % span) + left - 30), y = Math.round(-54 - hash(i, 6) * 60 + camY * 0.6); g.fillStyle = '#e6f0f3'; g.fillRect(x, y, 24, 4); g.fillRect(x + 4, y - 4, 12, 4); }
  }
  /** A faint second set of blocks that moves more slowly than the ground, for depth. */
  far(g, i, y0, y1, left, right, camY) { const G = GROUND[i], s = camY * 0.45, step = 48; g.fillStyle = G.dark; g.globalAlpha = 0.45; for (let r = Math.floor((y0 - s) / step) - 1; r * step + s < y1; r++) for (let c = Math.floor(left / step); c * step < right; c++) { if (hash(c, r, 21) > 0.4) continue; const x = c * step + Math.floor(hash(c, r, 22) * 8) * 4, y = Math.round(r * step + s + hash(c, r, 23) * 30); g.fillRect(x, y, 16, 8); g.fillRect(x + 4, y + 8, 8, 4); } g.globalAlpha = 1; }
  shaft(g, x, depth, half, top, bot, seed) {
    const end = depth * PPM + 5, from = Math.max(0, top), to = Math.min(end, bot); if (from >= to) return;
    for (let i = layerIndex(Math.max(0, from / PPM)); i < LAYERS.length; i++) { const a = Math.max(from, LAYERS[i].at * PPM), b = Math.min(to, LAYERS[i + 1] ? LAYERS[i + 1].at * PPM : 1e9); if (a >= to) break; g.fillStyle = GROUND[i].hole; g.fillRect(x - half, Math.floor(a), half * 2, Math.ceil(b) - Math.floor(a)); }
    for (let r = Math.floor(from / 4); r * 4 < to; r++) { g.fillStyle = GROUND[layerIndex(r * 4 / PPM)].hole; const a = Math.floor(hash(r, seed, 31) * 3), b = Math.floor(hash(r, seed, 32) * 3), h = Math.min(4, to - r * 4); g.fillRect(x - half - a, r * 4, a, h); g.fillRect(x + half, r * 4, b, h); }
  }
  body(g, x, y, look, power, t, idle) {
    const hop = idle && !this.reduced ? Math.round(Math.max(0, Math.sin(t * 3)) * 1) : 0, wob = power && !this.reduced ? Math.round(Math.sin(t * 60) * 0.6 * power) : 0; g.drawImage(sprite(look.digger, look.skin, Math.floor(this.turn) % 2, t % 3.6 > 3.45), Math.round(x) - 8 + wob, Math.round(y) - FOOT - hop);
  }
  rival(g, r, top, bot) {
    const y = r.d > 0 ? r.d * PPM : -6; g.font = '9px Minecraft, monospace'; g.textAlign = 'center'; const name = r.name.length > 9 ? r.name.slice(0, 8) + '.' : r.name, tag = (ty, arrow) => { const k = 0.5, w = (g.measureText(name).width + (arrow ? 8 : 0)) * k + 4; g.fillStyle = 'rgba(29,27,26,.82)'; g.fillRect(Math.round(r.x - w / 2), ty - 5, Math.round(w), 7); g.save(); g.translate(Math.round(r.x), ty); g.scale(k, k); g.fillStyle = r.color; g.fillText((arrow || '') + name, 0, 0); g.restore(); };
    if (y - FOOT > bot - 6) return tag(Math.round(bot - 8), '↓ '); if (y < top + 14) return tag(Math.round(top + 62), '↑ ');
    g.globalAlpha = r.online ? 1 : 0.4; const mv = r.d < r.to; g.drawImage(sprite(r.look.digger, r.look.skin, mv ? Math.floor(this.t * 20) % 2 : 0, false), Math.round(r.x) - 8, Math.round(y) - FOOT); g.globalAlpha = 1; tag(Math.round(y) - FOOT - 4);
  }
  gem(g) { const p = this.pop; if (!p) return; const k = p.t; if (k > SHOW[p.tier] + 0.5) { this.pop = null; return; } const im = gem(p.c, p.big), rise = Math.min(1, k * 4), y = this.y - FOOT - 6 - rise * 10 - (this.reduced ? 0 : Math.round(Math.sin(k * 5))), s = p.tier === 5 ? 2 : 1; g.drawImage(im, Math.round(-im.width * s / 2), Math.round(y - im.height * s), im.width * s, im.height * s); }
}
