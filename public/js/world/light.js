// Darkness and lamplight, drawn in chunky blocks so it matches the pixel art. Units are art pixels.
const make = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, w); c.height = Math.max(1, h); return c; };
const DARK = ['20,12,8', '22,10,7', '9,10,15', '16,13,7', '4,12,17', '11,6,24', '24,6,4', '16,8,10'];
/** Round glow in hard steps: bright middle, a few rings, nothing outside. */
function disc(rgb, levels) { const c = make(48, 48), g = c.getContext('2d'); for (let y = 0; y < 48; y++) for (let x = 0; x < 48; x++) { const d = Math.hypot(x - 23.5, y - 23.5) / 24; for (const [r, a] of levels) if (d <= r) { g.fillStyle = `rgba(${rgb},${a})`; g.fillRect(x, y, 1, 1); break; } } return c; }
const HOLE = Array.from({ length: 13 }, (_, i) => [0.3 + i * 0.0584, Math.pow(1 - i / 13, 1.35)]), GLOW = [[0.2, 0.34], [0.36, 0.22], [0.54, 0.13], [0.76, 0.07], [1, 0.03]];
const rgbOf = hex => { const n = parseInt(hex.slice(1), 16); return `${n >> 16},${(n >> 8) & 255},${n & 255}`; };
let hole = null; const glows = new Map();
export class Light {
  constructor() { this.list = []; this.c = make(1, 1); }
  /** r = how far it reaches, a = strength 0–1, colour = optional tint. */
  add(x, y, r, a = 1, colour = null) { this.list.push(x, y, r, a, colour); }
  /** dark(y) gives the darkness at a height, 0–1. */
  draw(g, left, top, vw, vh, dark, layer, step = 3, day = false) {
    const w = Math.ceil(vw / step) + 2, h = Math.ceil(vh / step) + 2, L = this.list, x0 = Math.floor(left / step) * step, y0 = Math.floor(top / step) * step; if (this.c.width !== w || this.c.height !== h) { this.c = make(w, h); } hole ||= disc('0,0,0', HOLE);
    const q = this.c.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'copy'; const f = q.createLinearGradient(0, 0, 0, h); for (let i = 0; i <= 8; i++) f.addColorStop(i / 8, `rgba(${DARK[layer]},${dark(y0 + (i / 8) * h * step).toFixed(3)})`); q.fillStyle = f; q.fillRect(0, 0, w, h);
    q.globalCompositeOperation = 'destination-out'; q.imageSmoothingEnabled = false;
    for (let i = 0; i < L.length; i += 5) { const r = L[i + 2] / step; q.globalAlpha = Math.min(1, L[i + 3]); q.drawImage(hole, Math.round((L[i] - x0) / step - r), Math.round((L[i + 1] - y0) / step - r), Math.round(r * 2), Math.round(r * 2)); }
    q.globalAlpha = 1; g.imageSmoothingEnabled = false; g.drawImage(this.c, x0, y0, w * step, h * step);
    g.globalCompositeOperation = 'lighter'; for (let i = 0; i < L.length; i += 5) { const col = L[i + 4]; if (!col) continue; let s = glows.get(col); if (!s) glows.set(col, s = disc(rgbOf(col), GLOW)); const r = L[i + 2] * 0.8; g.globalAlpha = Math.min(1, L[i + 3]) * (day && L[i + 1] < 4 ? 0.2 : 1); g.drawImage(s, Math.round(L[i] - r), Math.round(L[i + 1] - r), Math.round(r * 2), Math.round(r * 2)); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; L.length = 0;
  }
}
