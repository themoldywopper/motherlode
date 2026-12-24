// The underground world: flat colours and square blocks on one canvas.
// Everything is measured in "art pixels" (one art pixel = `u` device pixels), so the picture stays crisp on every screen.
import { LAYERS, TIERS, layerAt, tierInfo } from '../engine/tiers.js';
import { ITEMS, cleanLoadout } from '../cosmetics/catalog.js'; import { sprite } from '../cosmetics/sprites.js'; import { Bits, burst } from './bits.js';
import { Light } from './light.js'; import { things, shadows, motes, camp, Pip } from './life.js'; import { facts, ruler, tierLines, bestLine } from './guide.js';

const PPM = 1.15;            // art pixels per metre
const TILE = 128, FOOT = 14; // size of a ground tile; height of the digger above its drill
// the sky follows the player's own clock: top, middle, horizon, far hills, near hills, clouds
const SKIES = { day: ['#7fb6d6', '#a5cfe2', '#cfe6ea', '#8fb8a6', '#6fa37c', '#eef6f8'], dusk: ['#4a3f78', '#b0597c', '#f0a060', '#6b4a72', '#4a3a58', '#f4c49a'], night: ['#0e1430', '#1a2450', '#33407a', '#1c2a4a', '#152036', '#3a4676'] };
export const skyNow = (h = new Date().getHours()) => h >= 7 && h < 17 ? 'day' : (h >= 17 && h < 19) || (h >= 5 && h < 7) ? 'dusk' : 'night';
const GRASS = ['#6fae52', '#5c9643', '#83c064'];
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
const DRILL_TIME = [1.15, 1.6, 2.1, 2.7, 3.3, 4.3], SHOW = [0.7, 0.9, 1.15, 1.45, 1.9, 3.4], BITS = [14, 24, 38, 60, 84, 130], POCKET = [0, 0, 16, 24, 32, 46];
// a quick start, then a long slow finish: will it reach the next line?
const plunge = k => 1 - Math.pow(1 - Math.pow(k, 1.3), 2.5);
const mix = h => { h = Math.imul(h ^ (h >>> 16), 0x85ebca6b); h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35); return h ^ (h >>> 16); };
const hash = (a, b = 0, c = 0) => (mix(mix(mix((a | 0) + 0x9e3779b9) + (b | 0)) + (c | 0)) >>> 0) / 4294967296;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, ease = k => k < 0.5 ? 2 * k * k : 1 - (2 - 2 * k) * (2 - 2 * k) / 2;
const layerIndex = d => { let i = 0; while (i < LAYERS.length - 1 && d >= LAYERS[i + 1].at) i++; return i; };
const tones = new Map(), blend = (a, b, k) => { const key = a + b + k; let c = tones.get(key); if (!c) { const p = x => [1, 3, 5].map(i => parseInt(x.slice(i, i + 2), 16)), A = p(a), B = p(b); tones.set(key, c = `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * k)).join()})`); } return c; };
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
    this.cv = cv; this.g = cv.getContext('2d', { alpha: false }); this.cbs = {}; this.reduced = reducedMotion; this.quality = quality; this.mode = 'menu'; this._d = 0; this.y = 0; this.cam = 0; this.t = 0; this.tension = 0; this.shakeA = 0; this.turn = 0; this.drilling = 0; this.bits = new Bits(); this.trail = new Bits(120); this.rivals = []; this.look = cleanLoadout(); this.tiles = []; this.cracks = []; this.ores = []; this.glow = null; this.jb = null; this.light = new Light(); this.pip = new Pip(); this.marks = []; this.best = 0; this.fly = []; this.rings = []; this.pocket = null; this.view = 'dig'; this.anc = 0.46; this.ax = 0.5; this.sky = skyNow(); this.sparks = new Bits(260);
    this.loop = now => { this.raf = requestAnimationFrame(this.loop); const dt = Math.min(0.05, (now - (this.last || now)) / 1000); this.last = now; if (this.quality === 'low' && (this.odd = !this.odd) && !this.jb) { this.held = (this.held || 0) + dt; return; } this.step(dt + (this.held || 0)); this.held = 0; this.draw(); if (!this.lean && !document.hidden) { this.pace = (this.pace || 0.016) * 0.98 + dt * 0.02; if (this.t > 4 && this.pace > 0.03) this.lean = true; } }; // a slow device quietly gets fewer extras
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
  setMode(m) { if (m === this.mode) return; this.mode = m; if (m === 'menu') { this.reset(0); this.rivals = []; this.sky = skyNow(); } }
  reset(depth = 0) { this.finish(); this._d = Math.max(0, +depth || 0); this.y = this.cam = this._d * PPM; this.shakeA = this.drilling = this.tension = 0; this.cracks = []; this.ores = []; this.glow = this.pocket = null; this.view = 'dig'; this.fly = []; this.rings = []; this.marks = []; this.best = 0; this.passed = false; this.bits.clear(); this.trail.clear(); this.sparks.clear(); this.pip.mood = 'idle'; this.pip.jump(26, this.y - 30); for (const r of this.rivals) { r.d = r.to = this._d; } }
  /** 'dig' keeps the digger high with room below; 'card' lowers it so the find can be shown above. */
  setView(v) { this.view = v; if (v === 'dig') { this.pip.mood = 'idle'; } }
  /** Lines for the six kinds of find, measured from where this dig starts. */
  setMarks(list) { this.marks = list.map(m => ({ ...m, hit: 0 })); }
  setBest(d) { this.best = d > 60 ? d : 0; this.passed = this._d >= this.best; }
  /** Where something in the world is on the page, in CSS pixels inside the canvas. */
at(x, y) { const css = this.cv.clientWidth / this.vw || 1; return [(this.vw * this.ax + x) * css, (Math.round(this.vh * this.anc) + y - this.cam) * css]; }
  /** The other way round: a point on the page to art pixels in the world. */
  from(cx, cy) { const b = this.cv.getBoundingClientRect(), css = b.width / this.vw || 1; return [(cx - b.left) / css - this.vw * this.ax, (cy - b.top) / css - Math.round(this.vh * this.anc) + this.cam]; }
  /** Little chips of rock at a point on the page: typing, taps, buttons. */
  puff(cx, cy, n = 4, colours = null, spread = 10) { if (this.reduced) n = Math.min(n, 1); const [x, y] = this.from(cx, cy), C = colours || GROUND[layerIndex(this._d)].dust; for (let i = 0; i < n; i++) this.sparks.add({ x: x + (Math.random() - 0.5) * spread, y, vx: (Math.random() - 0.5) * 34, vy: -14 - Math.random() * 34, g: 70, life: 0.5 + Math.random() * 0.5, s: Math.random() < 0.3 ? 2 : 1, c: C[Math.random() * C.length | 0] }); }
  /** Coins that fly from the find to a point on the page. each() runs as every coin arrives. */
  coins(n, cx, cy, each, sx, sy) { if (this.reduced) { for (let i = 0; i < n; i++) setTimeout(each, i * 40); return; } for (let i = 0; i < n; i++) this.fly.push({ sx, sy, t: -0.05 * i, a: Math.random() * 6.28, r: 10 + Math.random() * 16, cx, cy, each }); }
  /** Pip looks towards a point on the page (null = back to wandering). */
  lure(cx, cy) { this.pip.near = cx == null ? null : this.from(cx, cy); }
  ring(y, colour, size = 1) { if (!this.reduced) this.rings.push({ y, c: colour, t: 0, k: size }); }
  setTension(x) { this.tension = clamp(+x || 0); }

  // One animation at a time; a safety timer finishes it if the tab is hidden and frames stop.
  job(sec, step, end) { this.finish(); return new Promise(res => { const j = { t: 0, sec, step, end, res }; j.timer = setTimeout(() => { if (this.jb === j) this.finish(); }, sec * 1000 + 1200); this.jb = j; }); }
  finish() { const j = this.jb; if (!j) return; this.jb = null; clearTimeout(j.timer); try { j.end && j.end(); } finally { j.res(); } }
  shake(a) { if (!this.reduced) this.shakeA = Math.max(this.shakeA, a); }
  dust(n, x, y, up = 30) { const C = GROUND[layerIndex(this._d)].dust; if (this.reduced) n = Math.ceil(n / 3); for (let i = 0; i < n; i++) this.bits.add({ x: x + (Math.random() - 0.5) * 14, y, vx: (Math.random() - 0.5) * 56, vy: -Math.random() * up - 6, g: 120, life: 0.4 + Math.random() * 0.4, s: Math.random() < 0.4 ? 2 : 1, c: C[Math.random() * 2 | 0] }); }

  /** The held breath before a reveal: the ground cracks and trembles. */
  suspense(ms = 900) {
    let next = 0; this.cracks = []; this.setView('dig'); this.pocket = null; this.pip.mood = 'race'; return this.job(ms / 1000, (k, dt) => { next -= dt; this.drilling = 0.25 + k * 0.4; this.shake(0.35 + k * 0.5); if (next <= 0 && this.cracks.length < 7) { next = ms / 7000; this.crack(); this.dust(2, 0, this.y + 6, 18); } }, () => { this.drilling = 0; });
  }
  crack() { const n = this.cracks.length, dir = [-1, 1, 0][n % 3], p = [[dir * 3, 6]]; for (let i = 0; i < 5; i++) { const [x, y] = p[p.length - 1]; p.push([x + dir * (1 + Math.random() * 3 | 0) + (dir ? 0 : (Math.random() * 5 | 0) - 2), y + 1 + (Math.random() * 3 | 0)]); } this.cracks.push(p); this.emit('crack'); }
  /** Drills to a new depth and lands with a thump. */
  drillTo(depth, { tier = 0, pace = 1 } = {}) {
    const a = this._d, b = Math.max(a, +depth || 0), T = clamp(tier | 0, 0, 5), sec = Math.max(0.35, DRILL_TIME[T] * pace * (this.reduced ? 0.75 : 1)); let li = layerIndex(a), acc = 0; this.cracks = []; this.pocket = null; this.setView('dig'); this.pip.mood = 'race'; if (a === 0) this.breakTurf();
    const pass = () => { for (const m of this.marks) if (!m.hit && this._d >= m.d - 0.5) { m.hit = this.t; this.shake(0.7 + m.id * 0.2); const n = this.reduced ? 4 : 10 + m.id * 5; for (let i = 0; i < n; i++) this.sparks.add({ x: (Math.random() - 0.5) * 60, y: m.d * PPM, vx: (Math.random() - 0.5) * 90, vy: -20 - Math.random() * 46, g: 90, life: 0.5 + Math.random() * 0.5, s: Math.random() < 0.4 ? 2 : 1, c: Math.random() < 0.3 ? '#ffffff' : tierInfo(m.id).color }); this.emit('mark', { id: m.id }); } if (this.best && !this.passed && this._d > this.best) { this.passed = true; this.ring(this.best * PPM, '#f2c230', 1.4); burst(this.sparks, { shape: 'burst', c: ['#f2c230', '#fff2b0', '#ffffff'] }, 0, this.best * PPM, '#f2c230', this.reduced ? 8 : 40, 1); this.emit('best', { d: this.best }); } };
    return this.job(sec, (k, dt) => {
      const was = this._d; this._d = a + (b - a) * plunge(k); this.y = this._d * PPM; const speed = clamp((this._d - was) / Math.max(dt, 0.001) / 260, 0.12, 1); this.drilling = 0.35 + speed * 0.65; this.shake(0.15 + speed * 0.4); acc += dt * (this.reduced ? 14 : 20 + speed * 60); while (acc > 1) { acc--; this.dust(1, 0, this.y + 5, 46); const C = ITEMS[this.look.trail].c; if (Math.random() < 0.6) this.trail.add({ x: (Math.random() - 0.5) * 14, y: this.y - FOOT, vx: (Math.random() - 0.5) * 4, vy: -4 - Math.random() * 10, g: 0, life: 0.9 + Math.random() * 0.8, s: 1 + (Math.random() < 0.35), c: C[Math.random() * C.length | 0] }); }
      if (Math.random() < speed * dt * 14 && !this.reduced) this.sparks.add({ x: (Math.random() < 0.5 ? -1 : 1) * 11, y: this.y - 2, vx: (Math.random() - 0.5) * 60, vy: -30 - Math.random() * 50, g: 60, life: 0.35, s: 1, c: Math.random() < 0.5 ? '#ffd95a' : '#ff9a3c' });
      pass(); this.emit('speed', { v: speed, k }); const n = layerIndex(this._d); if (n !== li) { li = n; this.shake(1.6); this.dust(24, 0, this.y + 4, 70); this.ring(this.y, GROUND[n].lite, 1.1); this.emit('layer', { name: LAYERS[n].name, index: n }); }
    }, () => { this._d = b; this.y = b * PPM; this.drilling = 0; if (b > a) { pass(); this.shake(1.2 + T * 0.5); this.dust(12 + T * 5, 0, this.y + 5, 70); this.emit('impact', { tier: T }); } });
  }
  breakTurf() { for (let i = 0; i < 14; i++) this.bits.add({ x: (Math.random() - 0.5) * 18, y: 0, vx: (Math.random() - 0.5) * 70, vy: -30 - Math.random() * 40, g: 150, life: 0.7, s: 2, c: GRASS[i % 3] }); }
  /** Shows the find: a flash, a ring, a burst of blocks, a hollow lined with ore, then more of everything the rarer it is. */
  reveal(tier) {
    const T = clamp(tier | 0, 0, 5), color = tierInfo(T).color, item = ITEMS[this.look.reveal], n = Math.ceil(BITS[T] * (this.reduced ? 0.3 : this.quality === 'low' ? 0.5 : 1)), y = this.y - 10; this.setView('card'); this.pip.mood = T >= 2 ? 'joy' : 'idle'; this.pip.c = color; burst(this.sparks, item, 0, y, color, n, 0.6 + T * 0.14); this.ring(y, color, 0.8 + T * 0.25); if (T >= 3) setTimeout(() => this.ring(y, '#ffffff', 0.7 + T * 0.3), 140);
    this.glow = { c: color, t: 0, a: [0.1, 0.14, 0.2, 0.28, 0.34, 0.5][T] }; if (POCKET[T]) this.pocket = { y: Math.round(y), r: POCKET[T], c: color, t: 0, T };
    if (T >= 3) this.ores = Array.from({ length: [0, 0, 0, 10, 18, 40][T] }, (_, i) => ({ x: (i % 2 ? 1 : -1) * (POCKET[T] + 4 + Math.floor(hash(i, this._d, 8) * (T === 5 ? 60 : 30))), y: this.y - 44 + Math.floor(hash(i, this._d, 9) * 70), at: 0.15 + i * 0.03, c: color })); this.shake(0.5 + T * 0.5); let next = 0.45;
    return this.job(SHOW[T], (k, dt) => { next -= dt; if (T >= 4 && next <= 0) { next = T === 5 ? 0.38 : 0.6; this.shake(T === 5 ? 1.5 : 0.8); if (T === 5) this.ring(y, '#ffe58a', 1 + k); burst(this.sparks, T === 5 && k > 0.2 ? { shape: 'rain', c: ['#ffd447', '#fff2b0', '#e0a52a'] } : item, 0, y - (T === 5 ? 20 : 0), color, this.reduced ? 8 : T === 5 ? 40 : 18, 1.1); } }, () => {});
  }
  miss() { this.setView('card'); this.pip.mood = 'idle'; this.dust(16, 0, this.y + 5, 30); return this.job(0.5, k => { this.drilling = k < 0.5 ? 0.2 : 0; }, () => { this.drilling = 0; }); }

  // ---- other players ----
  setRivals(list = []) { this.rivals = list.map(o => ({ ...o, look: cleanLoadout(o), d: 0, to: 0, online: true })); this.lanes(); }
  lanes() { if (!this.rivals.length) return; const n = Math.ceil(this.rivals.length / 2), w = Math.max(18, Math.min(34, (this.vw / 2 - 20) / n)); this.rivals.forEach((r, i) => { r.x = (i % 2 ? 1 : -1) * (12 + w * (Math.floor(i / 2) + 0.55)); }); }
  rivalTo(id, d) { const r = this.rivals.find(x => x.id === id); if (r) { r.to = Math.max(0, +d || 0); if (r.to < r.d) r.d = r.to; r.speed = Math.max(60, (r.to - r.d) / 1.6); } }
  setRivalOnline(id, on) { const r = this.rivals.find(x => x.id === id); if (r) r.online = !!on; }

  step(dt) {
    this.t += dt; const j = this.jb; if (j) { j.t += dt; j.step && j.step(clamp(j.t / j.sec), dt); if (this.jb === j && j.t >= j.sec) this.finish(); }
    for (const r of this.rivals) if (r.d < r.to) r.d = Math.min(r.to, r.d + r.speed * dt);
    this.turn += dt * (this.drilling ? 10 + this.drilling * 16 : 0); const target = this.y + this.drilling * 6; this.cam += (target - this.cam) * (1 - Math.exp(-dt * 9)); this.cam = clamp(this.cam, target - 16, target + 16); // follows softly, never loses the digger
this.shakeA *= Math.exp(-dt * 7); if (this.shakeA < 0.05) this.shakeA = 0; if (this.glow) { this.glow.t += dt; if (this.glow.t > 1.6) this.glow = null; } if (this.pocket) this.pocket.t += dt; for (const o of this.ores) o.at -= dt; this.bits.step(dt); this.trail.step(dt); this.sparks.step(dt);
    const wide = this.view === 'card' && !this.rivals.length && this.vw > this.vh * 1.15, side = wide ? 0.2 : 0.5, goal = this.mode === 'menu' ? 0.46 : wide ? 0.58 : this.view === 'card' ? 0.7 : 0.38; this.ax += (side - this.ax) * (1 - Math.exp(-dt * 5)); if (Math.abs(side - this.ax) < 0.002) this.ax = side; this.anc += (goal - this.anc) * (1 - Math.exp(-dt * 5)); if (Math.abs(goal - this.anc) < 0.002) this.anc = goal;
    for (const r of this.rings) r.t += dt; this.rings = this.rings.filter(r => r.t < 0.7); this.pip.step(this.reduced ? dt * 0.4 : dt, this.t, this.y - 6);
    if (this.fly.length) { let done = 0; for (const f of this.fly) { f.t += dt * 1.5; if (f.t >= 1 && !f.gone) { f.gone = true; done++; f.each && f.each(); } } if (done) this.fly = this.fly.filter(f => !f.gone); }
  }
  tile(i) { return this.tiles[i] ||= groundTile(i); }
  /** Edge between two layers, a little uneven. */
  edge(i, col) { return Math.round(LAYERS[i].at * PPM) + Math.floor(hash(col, i, 11) * 4) * 2 - 3; }
  draw() {
    const g = this.g, u = this.u, vw = this.vw, vh = this.vh, t = this.reduced ? this.t * 0.35 : this.t, low = this.quality === 'low' || !!this.lean, anchor = Math.round(vh * this.anc), sh = this.reduced ? 0 : this.shakeA + this.tension * 0.25;
    g.setTransform(1, 0, 0, 1, 0, 0); g.imageSmoothingEnabled = false; const jx = sh > 0.3 ? Math.round((Math.random() - 0.5) * 2 * sh) : 0, jy = sh > 0.3 ? Math.round((Math.random() - 0.5) * 2 * sh) : 0, camY = Math.round(this.cam * u) / u, ox = Math.round(vw * this.ax) + jx, oy = anchor - camY + jy, top = -oy - 2, bot = top + vh + 4, left = -ox - 2, right = left + vw + 4, view = { top, bot, left, right }, depthAt = y => layerIndex(y / PPM), light = this.light, mid = layerIndex(Math.max(0, camY) / PPM);
    g.setTransform(u, 0, 0, u, ox * u, Math.round(oy * u));
    if (top < 6) this.surface(g, top, left, right, camY, t);
    // ground, one tile pattern per layer
    for (let i = 0; i < LAYERS.length; i++) {
      const y0 = i ? LAYERS[i].at * PPM : 0, y1 = LAYERS[i + 1] ? LAYERS[i + 1].at * PPM : 1e6; if (y1 < top - 8 || y0 > bot + 8) continue; const T = this.tile(i), from = Math.max(y0, top), to = Math.min(y1, bot);
      g.save(); g.beginPath(); g.rect(left, Math.floor(from), right - left, Math.ceil(to - from) + 1); g.clip(); for (let ty = Math.floor(from / TILE) * TILE; ty < to; ty += TILE) for (let tx = Math.floor(left / TILE) * TILE; tx < right; tx += TILE) g.drawImage(T, tx, ty);
      this.far(g, i, from, to, left, right, camY); g.restore();
      if (i && y0 > top - 8 && y0 < bot + 8) for (let c = Math.floor(left / 4); c * 4 < right; c++) { const e = this.edge(i, c), b = Math.round(y0); if (e > b) { g.fillStyle = GROUND[i - 1].base; g.fillRect(c * 4, b, 4, e - b); } else if (e < b) { g.fillStyle = GROUND[i].base; g.fillRect(c * 4, e, 4, b - e); } }
    }
    if (!low) shadows(g, t, view, camY, depthAt, i => GROUND[i].dark);
    if (top < 6) { for (let c = Math.floor(left / 4); c * 4 < right; c++) { g.fillStyle = GRASS[hash(c, 1) < 0.5 ? 0 : 1]; g.fillRect(c * 4, 0, 4, 5 + Math.floor(hash(c, 2) * 3) * 2); if (hash(c, 3) < 0.4) { const sway = this.reduced ? 0 : Math.round(Math.sin(t * 1.6 + c * 0.7) * 0.7); g.fillStyle = GRASS[2]; g.fillRect(c * 4 + 1, -1, 1, 2); g.fillRect(c * 4 + 1 + sway, -3, 1, 2); } } }
    if (this.rivals.length < 4) things(g, light, t, view, depthAt, i => GROUND[i].hole, low);
    if (top < 6) camp(g, light, t, view, this.sky !== 'day');
    for (const r of this.rivals) if (r.d > 0) { this.shaft(g, r.x, r.d, 9, top, bot, 3); light.add(r.x, r.d * PPM - 6, 26, 0.9); }
    if (this._d > 0) this.shaft(g, 0, this._d, 11, top, bot, 0);
    if (this.pocket) this.hollow(g, this.pocket, t, light);
    for (const o of this.ores) if (o.at <= 0) { const p = Math.min(1, -o.at * 6), s = Math.ceil(4 * p); g.fillStyle = o.c; g.fillRect(o.x, o.y, s, s); g.fillStyle = 'rgba(255,255,255,.6)'; g.fillRect(o.x, o.y, Math.ceil(s / 2), Math.ceil(s / 2)); if (!low) light.add(o.x + 2, o.y + 2, 9, 0.7 + 0.3 * Math.sin(t * 5 + o.x), o.c); }
    this.trail.draw(g); const groundY = this._d > 0 ? this.y : -6;
    if (this.cracks.length) { g.fillStyle = GROUND[layerIndex(this._d)].hole; const cy = this._d > 0 ? this.y : -4; for (const p of this.cracks) for (let i = 0; i < p.length - 1; i++) { const [x, y] = p[i], [x2, y2] = p[i + 1]; g.fillRect(Math.min(x, x2), Math.round(cy + y), Math.abs(x2 - x) + 1, 1); g.fillRect(x2, Math.round(cy + y), 1, y2 - y + 1); } }
    for (const r of this.rivals) this.rival(g, r, top, bot, false);
    this.body(g, 0, groundY, this.look, this.drilling, this.t, !this.drilling);
    this.bits.draw(g);
    // lamplight: bright by the digger, darker the deeper you are
    if (bot > 10) { const flick = this.reduced ? 0 : Math.sin(this.t * 13) * 1.2 + Math.sin(this.t * 7.3), lamp = 70 + this.drilling * 14 + flick; light.add(0, groundY - 4, lamp, 1); if (this.drilling) light.add(0, groundY + 4, 26 + flick * 2, 0.8, '#ffb45a'); light.add(this.pip.x, this.pip.y, 20, 0.85, this.pip.c); light.draw(g, left, top, vw + 6, vh + 6, y => y <= 0 ? 0 : clamp(0.16 + y / 260, 0, 0.8), mid, low ? 5 : 3, this.sky === 'day'); } else light.list.length = 0;
    // written on the rock, and everything that glows
    if (this.mode === 'dig') { const race = this.rivals.length > 0, calm = this.view === 'card'; if (!race && !calm) facts(g, view, PPM, this.y); if (this.marks.length && !calm) tierLines(g, view, PPM, this.marks, this.t); if (this.best && !race && !calm) bestLine(g, view, PPM, this.best, this.passed); if (!race) ruler(g, view, PPM, this._d); }
    if (bot > 10) motes(g, t, view, camY, mid, low ? 14 : Math.min(64, Math.round(vw / 3.2)));
    for (const r of this.rings) { const k = r.t / 0.7, rad = 6 + k * 70 * r.k, n = Math.ceil(rad * 0.9); g.globalAlpha = (1 - k) * 0.9; g.fillStyle = r.c; const s = k < 0.4 ? 3 : 2; for (let i = 0; i < n; i++) { const a = i / n * 6.283; g.fillRect(Math.round(Math.cos(a) * rad), Math.round(r.y + Math.sin(a) * rad), s, s); } } g.globalAlpha = 1;
    this.sparks.draw(g); this.pip.draw(g, light, this.t); for (const r of this.rivals) this.rival(g, r, top, bot, true);
    if (this.fly.length) { for (const f of this.fly) { if (f.t < 0) continue; const [a0, b0] = f.sx ? this.from(f.sx, f.sy) : [0, this.y - 34]; const [x1, y1] = this.from(f.cx, f.cy), k = f.t, e = k * k * (3 - 2 * k), out = Math.sin(Math.min(1, k * 1.6) * 3.14) * f.r, x = a0 + (x1 - a0) * e * e + Math.cos(f.a) * out, y = b0 + (y1 - b0) * e * e + Math.sin(f.a) * out, w = Math.abs(Math.round(Math.cos(this.t * 12 + f.a) * 2)) + 1; g.fillStyle = '#a87812'; g.fillRect(Math.round(x - w / 2), Math.round(y) - 2, w + 1, 5); g.fillStyle = '#ffd95a'; g.fillRect(Math.round(x - w / 2), Math.round(y) - 1, w, 3); } }
    if (this.glow && !this.reduced) { const k = Math.min(1, this.glow.t * 14) * Math.exp(-this.glow.t * 3.2); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = this.glow.a * k; g.fillStyle = this.glow.c; g.fillRect(0, 0, this.cv.width, this.cv.height); g.globalAlpha = 1; }
    if (this.tension > 0) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = this.tension * (this.reduced ? 0.5 : 0.4 + 0.2 * Math.sin(this.t * 6.28)); g.fillStyle = '#c8402e'; const w = Math.round(u * 2); g.fillRect(0, 0, this.cv.width, w); g.fillRect(0, 0, w, this.cv.height); g.fillRect(this.cv.width - w, 0, w, this.cv.height); g.globalAlpha = 1; }
  }
  /** The hollow a rare find breaks into: blocky walls lined with ore. */
  hollow(g, p, t, light) {
    const r = p.r * Math.min(1, 1 - Math.pow(1 - Math.min(1, p.t * 3.2), 3)), H = GROUND[layerIndex(this._d)].hole; if (r < 4) return; const n = Math.ceil(r / 4) + 1;
    for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const d = Math.hypot(i * 4 + 2, (j * 4 + 2) * 1.15) + hash(i, j, p.y) * 4; if (d < r) { g.fillStyle = H; g.fillRect(i * 4, p.y + j * 4, 4, 4); } else if (d < r + 5) { const q = hash(i, j, 77); if (q < 0.7) { g.fillStyle = p.c; g.fillRect(i * 4, p.y + j * 4, 4, 4); if (Math.sin(t * 3 + q * 40) > 0.55) { g.fillStyle = '#ffffff'; g.fillRect(i * 4 + 1, p.y + j * 4 + 1, 2, 2); } } } }
    if (p.T === 5) for (let i = 0; i < 16; i++) { g.fillStyle = i % 3 ? '#f2c230' : '#ffe58a'; g.fillRect(-32 + i * 4, p.y + Math.round(r * 0.72) - Math.round(hash(i, 5) * 3) * 2, 4, 4); } light.add(0, p.y, r * 1.9, 1, p.c);
  }
  surface(g, top, left, right, camY, t) {
    const S = SKIES[this.sky], w = right - left, h = Math.max(90, -top), low = -20 + camY * 0.5, n = 11; // flat bands, each a little closer to the horizon colour
    for (let i = 0; i < n; i++) { const k = i / (n - 1), a = k < 0.5 ? blend(S[0], S[1], k * 2) : blend(S[1], S[2], k * 2 - 1), y0 = Math.round(top + (low - top) * i / n), y1 = i === n - 1 ? 1 : Math.round(top + (low - top) * (i + 1) / n); g.fillStyle = a; g.fillRect(left, y0, w, y1 - y0 + 1); }
    if (this.sky !== 'day') { for (let i = 0; i < 46; i++) { const x = left + hash(i, 8) * w, y = top + hash(i, 9) * h * 0.7; if (Math.sin(t * (0.6 + hash(i, 10)) + i) > -0.5) { g.fillStyle = i % 5 ? '#cfd8ff' : '#fff2c8'; g.fillRect(Math.round(x), Math.round(y), 1, 1); } } const sx = left + w * 0.8, sy = Math.round(top + h * 0.3); if (this.sky === 'night') { g.fillStyle = '#f3efd8'; g.fillRect(Math.round(sx) - 5, sy - 3, 10, 6); g.fillRect(Math.round(sx) - 3, sy - 5, 6, 10); g.fillRect(Math.round(sx) - 4, sy - 4, 8, 8); g.fillStyle = '#cfcab0'; g.fillRect(Math.round(sx) - 2, sy - 2, 2, 2); g.fillRect(Math.round(sx) + 1, sy + 1, 2, 2); const k = (t * 0.13) % 1; if (k < 0.06) { g.fillStyle = '#ffffff'; for (let i = 0; i < 7; i++) g.fillRect(Math.round(left + w * 0.2 + k * 900 - i * 3), Math.round(top + h * 0.12 + k * 380 - i * 1.3), 2, 1); } } }
    const hill = (k, hh, col, seed) => { g.fillStyle = col; const s = camY * k; for (let c = Math.floor(left / 8); c * 8 < right; c++) { const y = Math.round((Math.sin(c * 0.21 + seed) + Math.sin(c * 0.09 + seed * 2)) * hh / 4 / 2) * 2 - hh; g.fillRect(c * 8, y + Math.round(s), 8, 200); } }; hill(0.45, 26, S[3], 1.3); hill(0.25, 14, S[4], 4.1);
    for (let i = 0; i < 5; i++) { const span = w + 60, x = Math.round(((hash(i, 5) * span + t * 1.5 * (0.6 + i * 0.25)) % span) + left - 30), y = Math.round(-54 - hash(i, 6) * 60 + camY * 0.6); g.globalAlpha = 0.8; g.fillStyle = S[5]; g.fillRect(x, y, 24, 4); g.fillRect(x + 4, y - 4, 12, 4); g.globalAlpha = 1; }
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
  rival(g, r, top, bot, label) {
    const y = r.d > 0 ? r.d * PPM : -6; if (!label) { if (y - FOOT > bot - 6 || y < top + 14) return; g.globalAlpha = r.online ? 1 : 0.4; const mv = r.d < r.to; g.drawImage(sprite(r.look.digger, r.look.skin, mv ? Math.floor(this.t * 20) % 2 : 0, false), Math.round(r.x) - 8, Math.round(y) - FOOT); g.globalAlpha = 1; return; }
    g.font = '9px Minecraft, monospace'; g.textAlign = 'center'; const name = r.name.length > 9 ? r.name.slice(0, 8) + '.' : r.name, tag = (ty, arrow) => { const k = 0.5, w = (g.measureText(name).width + (arrow ? 8 : 0)) * k + 4; g.fillStyle = 'rgba(29,27,26,.82)'; g.fillRect(Math.round(r.x - w / 2), ty - 5, Math.round(w), 7); g.save(); g.translate(Math.round(r.x), ty); g.scale(k, k); g.fillStyle = r.color; g.fillText((arrow || '') + name, 0, 0); g.restore(); };
    if (y - FOOT > bot - 6) return tag(Math.round(bot - 8), '↓ '); if (y < top + 14) return tag(Math.round(top + 62), '↑ '); tag(Math.round(y) - FOOT - 4);
  }
}
