// Makes new, already-checked questions out of large verified lists: "Name an animal" → "Name an animal (starts with B)".
// Every derived answer list is a subset of a checked one, so the answers stay true and keep their popularity order.
import { fold } from '../../public/js/engine/normalize.js';
const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const firstOf = s => fold(s.split('|')[0]).replace(/^(the|a|an) /, '')[0];
const lastOf = s => fold(s.split('|')[0]).slice(-1);
const wordsIn = s => fold(s.split('|')[0]).replace(/^(the|a|an) /, '').split(' ').length;
const strip = (s, ok) => { const f = s.split('|'), n = f[0]; return [n, ...f.slice(1).filter(ok)].join('|'); };
export function* derive(q, meta, { min = 20 } = {}) {
  if (q.word || q.a.length < 60 || /start|begin|end|contain|letter|rhym|whose name|called/i.test(q.p)) return;
  const by = new Map(), end = new Map(), multi = [], single = [];
  for (const s of q.a) { const f = firstOf(s), l = lastOf(s); if (f >= 'a' && f <= 'z') (by.get(f) || by.set(f, []).get(f)).push(strip(s, x => firstOf(x) === f)); if (l >= 'a' && l <= 'z') (end.get(l) || end.set(l, []).get(l)).push(strip(s, x => lastOf(x) === l)); const n = wordsIn(s); if (n === 2) multi.push(strip(s, x => wordsIn(x) === 2)); else if (n === 1) single.push(s); }
  const make = (k, p, a, d) => ({ key: meta.key + '|' + k, p, c: q.c, fam: (meta.fam || 'x') + '.' + k.split('=')[0], q: Math.max(1, meta.q - d), a });
  for (const L of letters) { const l = L.toLowerCase(), a = by.get(l); if (a && a.length >= min && a.length < q.a.length * 0.6) yield make('first=' + L, `${q.p} (starts with ${L})`, a, a.length > 60 ? 0 : 1); }
  for (const L of letters) { const l = L.toLowerCase(), a = end.get(l); if (a && a.length >= min && a.length < q.a.length * 0.5) yield make('last=' + L, `${q.p} (ends with ${L})`, a, 1); }
  if (multi.length >= min && multi.length < q.a.length * 0.6 && single.length >= min) yield make('words=2', `${q.p} (two words)`, multi, 1);
}
