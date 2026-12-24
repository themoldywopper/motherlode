// Things written on the rock: the depth ruler, the lines of the six finds, your record, and true facts about the real underground.
import { TIERS } from '../engine/tiers.js';
const { round, floor, max, min, ceil } = Math;
/** Every fact is about real depths or heights, in metres. */
export const FACTS = [
  [20, 'Paris catacombs: 20 m down'], [46, 'the Statue of Liberty would be buried here'], [60, 'deepest swimming pool: 60 m'], [93, 'Big Ben, upside down: 96 m'], [105, 'one of the deepest metro stations: 105 m'], [120, 'a wild fig’s roots once reached this deep'], [139, 'the Great Pyramid would fit above you'],
  [240, 'the Seikan rail tunnel: 240 m below the sea'], [290, 'giant crystals grow here in Mexico'], [330, 'the Eiffel Tower, upside down: 330 m'], [390, 'deepest well ever dug by hand: 390 m'], [443, 'the Empire State Building would be buried'], [600, 'a bunker under Cheyenne Mountain'], [700, '33 Chilean miners were rescued from here'], [828, 'the Burj Khalifa, upside down: 828 m'],
  [1000, 'a neutrino detector hides under Japan here'], [1345, 'Ben Nevis would fit above you'], [1642, 'as deep as Lake Baikal'], [1857, 'as deep as the Grand Canyon'], [2070, 'Canada’s SNOLAB listens for dark matter'], [2212, 'deepest known cave: about 2,200 m'], [2256, 'a dinosaur bone was once drilled up from here'], [2695, 'Anamudi, upside down: 2,695 m'],
  [3000, 'the rock is about 75°C warmer here'], [3600, 'devil worms can live this deep'], [3776, 'Mount Fuji, upside down: 3,776 m'], [4000, 'the deepest gold mines stop here'], [4478, 'the Matterhorn would be buried'], [4806, 'Mont Blanc, upside down: 4,806 m'], [5895, 'Kilimanjaro, upside down: 5,895 m'], [6190, 'Denali would be buried'], [6961, 'Aconcagua, upside down: 6,961 m'], [7816, 'Nanda Devi would be buried'], [8250, 'the deepest hole ever drilled: 12,262 m'],
];
/** The best thing to compare a finished dig with. */
export const landmark = d => { const L = [[93, 'Big Ben is tall'], [139, 'the Great Pyramid is tall'], [330, 'the Eiffel Tower is tall'], [443, 'the Empire State Building is tall'], [828, 'the Burj Khalifa is tall'], [1345, 'Ben Nevis is high'], [1642, 'Lake Baikal is deep'], [1857, 'the Grand Canyon is deep'], [2212, 'the deepest known cave'], [2695, 'Anamudi is high'], [3776, 'Mount Fuji is high'], [4000, 'the deepest gold mines'], [4806, 'Mont Blanc is high'], [5895, 'Kilimanjaro is high'], [6961, 'Aconcagua is high'], [7816, 'Nanda Devi is high']]; let r = null; for (const x of L) if (d > x[0]) r = x; return r && r[1]; };
const FONT = '9px Minecraft, monospace';
/** Small crisp text: k = 0.5 puts one font pixel on half an art pixel. */
export function write(g, s, x, y, c, { align = 'left', k = 0.5, alpha = 1 } = {}) { g.save(); g.globalAlpha = alpha; g.translate(round(x), round(y)); g.scale(k, k); g.font = FONT; g.textAlign = align; g.fillStyle = c; g.fillText(s, 0, 0); g.restore(); }
const wrap = new Map();
function lines(g, s, width) { const key = s + '|' + width; let r = wrap.get(key); if (r) return r; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.font = FONT; r = ['']; for (let w of s.replace(/(\d) m\b/g, '$1~m').split(' ')) { w = w.replace('~', ' '); const t = r[r.length - 1] ? r[r.length - 1] + ' ' + w : w; if (g.measureText(t).width / 2 > width && r[r.length - 1]) r.push(w); else r[r.length - 1] = t; } g.restore(); if (wrap.size > 200) wrap.clear(); wrap.set(key, r); return r; }
export function facts(g, view, ppm, near) {
  const room = min(78, view.right - 26), narrow = view.right < 90; if (room < 26) return; let last = -99, n = 0;
  for (const [d, s] of FACTS) { const y = d * ppm; if (y - last < (narrow ? 46 : 24)) continue; last = y; n++; if (y < view.top - 40 || y > view.bot + 30) continue; const side = !narrow && n % 2 ? 1 : -1, x = side > 0 ? 24 : view.left + 6, a = 0.55 * max(0.2, 1 - Math.abs(y - near) / 150); g.globalAlpha = a; g.fillStyle = '#f3f0ea'; g.fillRect(x, round(y), 5, 1); g.globalAlpha = 1; lines(g, s, room - 10).forEach((l, i) => write(g, l, x + 7, y + 2 + i * 6, '#f3f0ea', { alpha: a })); }
}
/** Marks every 10 m down the right-hand edge, and where you are. */
export function ruler(g, view, ppm, depth) {
  const x = view.right - 3, a = max(0, floor(view.top / ppm / 10) * 10), b = ceil(view.bot / ppm); g.fillStyle = 'rgba(243,240,234,.45)'; g.fillRect(x, max(view.top, 0), 1, view.bot - max(view.top, 0));
  for (let d = a; d <= b; d += 10) { const big = d % 100 === 0, y = round(d * ppm); g.fillStyle = big ? 'rgba(243,240,234,.8)' : 'rgba(243,240,234,.4)'; const w = big ? 6 : d % 50 === 0 ? 4 : 2; g.fillRect(x - w, y, w, 1); if (big && d && Math.abs(d - depth) * ppm > 7) write(g, d.toLocaleString('en-US'), x - 8, y + 2, '#f3f0ea', { align: 'right', alpha: 0.6 }); }
  const y = round(max(0, depth) * ppm); g.fillStyle = '#83c064'; for (let i = 0; i < 4; i++) g.fillRect(x - 2 + i, y - i, 1, i * 2 + 1); write(g, 'YOU', x - 4, y + 2, '#83c064', { align: 'right' });
}
/** Dashed lines where each kind of find begins, counted from where this dig started. They light up as you break through. */
export function tierLines(g, view, ppm, marks, t) {
  for (const m of marks) { const y = round(m.d * ppm); if (y < view.top || y > view.bot) continue; const hot = m.hit ? max(0, 1 - (t - m.hit) / 0.9) : 0, T = TIERS[m.id], w = min(-view.left, view.right) - 22; g.globalAlpha = m.hit ? 0.35 + 0.65 * hot : 0.4; g.fillStyle = m.hit ? (hot > 0.7 ? '#ffffff' : T.color) : '#cfc7bd'; for (let x = -w; x < w; x += 6) g.fillRect(x, y, 4, 1); if (hot > 0) { g.globalAlpha = hot * 0.35; g.fillStyle = T.color; g.fillRect(-w, y - 1, w * 2, 3); g.globalAlpha = hot * 0.18; g.fillRect(-w, y - 3, w * 2, 7); } g.globalAlpha = 1; write(g, T.name.toUpperCase(), w - 2, y - 2, m.hit ? T.color : '#cfc7bd', { align: 'right', alpha: m.hit ? 1 : 0.65 }); }
}
export function bestLine(g, view, ppm, d, passed) { const y = round(d * ppm); if (y < view.top || y > view.bot) return; const w = min(-view.left, view.right) - 22; g.globalAlpha = passed ? 0.3 : 0.9; g.fillStyle = '#f2c230'; for (let x = -w; x < w; x += 4) g.fillRect(x, y, 2, 1); g.globalAlpha = 1; write(g, 'YOUR BEST', -w + 2, y - 2, '#f2c230', { alpha: passed ? 0.4 : 1 }); }
