// Square particles, and the shapes they fly in when a find is revealed. Units are art pixels.
export class Bits {
  constructor(max = 320) { this.max = max; this.a = []; }
  add(p) { if (this.a.length >= this.max) this.a.shift(); p.t = 0; this.a.push(p); }
  clear() { this.a.length = 0; }
  step(dt) { let n = 0; for (const p of this.a) { p.t += dt; if (p.t >= p.life) continue; if (p.t < 0) { this.a[n++] = p; continue; } p.vy += (p.g || 0) * dt; if (p.drag) { const k = Math.exp(-p.drag * dt); p.vx *= k; p.vy *= k; } p.x += p.vx * dt; p.y += p.vy * dt; this.a[n++] = p; } this.a.length = n; }
  draw(g) { for (const p of this.a) { if (p.t < 0) continue; const k = p.t / p.life, s = k > 0.75 ? Math.max(1, p.s - 1) : p.s; if (k > 0.9 && (p.t * 30 | 0) & 1) continue; const x = Math.round(p.x), y = Math.round(p.y); g.fillStyle = p.c; if (p.star) { g.fillRect(x - 1, y, 3, 1); g.fillRect(x, y - 1, 1, 3); } else g.fillRect(x, y, s, s); } }
}
const R = Math.random, pick = a => a[Math.floor(R() * a.length)];
/** item = a reveal from the catalogue, n = number of blocks, k = size of the show (1 = full). */
export function burst(bits, item, x, y, color, n, k = 1) {
  const C = (item && item.c) || [color, color, '#ffffff'], shape = (item && item.shape) || 'burst', star = item && item.star;
  for (let i = 0; i < n; i++) {
    const c = pick(C), s = R() < 0.35 ? 2 : 1, u = i / n; let p;
    if (shape === 'rain') p = { x: x + (R() - 0.5) * 80 * k, y: y - (34 + R() * 26) * k, vx: (R() - 0.5) * 8, vy: 14 + R() * 20, g: 18, life: 1.4 + R() * 0.9 };
    else if (shape === 'fountain') p = { x: x + (R() - 0.5) * 6, y, vx: (R() - 0.5) * 40 * k, vy: -(50 + R() * 60) * Math.sqrt(k), g: 110, life: 1 + R() * 0.7 };
    else if (shape === 'spiral') { const a = u * 12.6, v = (26 + 50 * u) * k; p = { x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: 0, drag: 1.6, life: 0.8 + u * 0.7 }; }
    else if (shape === 'wings') { const d = i % 2 ? 1 : -1, a = -0.15 - R() * 1.1, v = (40 + R() * 60) * k; p = { x, y, vx: Math.cos(a) * v * d, vy: Math.sin(a) * v - 8, g: 26, drag: 1.4, life: 0.9 + R() * 0.8 }; }
    else { const a = R() * 6.283, v = (24 + R() * 62) * k; p = { x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 14 * k, g: 70, drag: 1.2, life: 0.6 + R() * 0.7 }; }
    p.c = c; p.s = s; p.star = star; bits.add(p); if (shape === 'rain') p.t = -R() * 0.5;
  }
}
