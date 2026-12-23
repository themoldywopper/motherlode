// Practice partners. Always flagged bot:true so nobody mistakes them for a person.
import fs from 'node:fs'; import { tierOf } from '../engine/tiers.js';
const NAMES = ['Pebble', 'Gus Gravel', 'Clinker', 'Marla Marl', 'Shaley', 'Bolt', 'Cobble', 'Slatey', 'Nugget', 'Old Flint', 'Dusty Dell', 'Rubble', 'Quartzy', 'Miss Mica', 'Tuffy', 'Grit', 'Basalt Bo', 'Chalky', 'Loam', 'Ringo Schist'];
let looks = { digger: ['d_mole'], skin: ['s_classic'], trail: ['t_dust'], reveal: ['r_spark'] };
try { looks = JSON.parse(fs.readFileSync(new URL('./looks.json', import.meta.url), 'utf8')); } catch { /* default look */ }
const pick = (a, random) => a[Math.floor(random() * a.length)];

export function makeBot(id, taken, random = Math.random) {
  const free = NAMES.filter(n => !taken.includes(n));
  return { id, name: free.length ? pick(free, random) : 'Bot ' + id.slice(-3), bot: true, equip: { digger: pick(looks.digger, random), skin: pick(looks.skin, random), trail: pick(looks.trail, random), reveal: pick(looks.reveal, random) } };
}
// Chance of a miss, then of tiers 0–5: a decent human player who sometimes shines.
const ODDS = [0.09, 0.22, 0.25, 0.21, 0.14, 0.07, 0.02];
const firstOf = (t, n) => { let lo = 0, hi = n; while (lo < hi) { const m = (lo + hi) >> 1; if (tierOf(m, n) >= t) hi = m; else lo = m + 1; } return lo; };
/** What a bot will do this round: {at, i} (i = answer index) or {at: 0} for a dry hole. */
export function planBot(question, start, length, random = Math.random) {
  let r = random(), t = -1; for (const p of ODDS) { if (r < p) break; r -= p; t++; } if (t < 0) return { at: 0 };
  const n = question.a.length; let lo = firstOf(t, n), hi = firstOf(t + 1, n); while (hi <= lo && t > 0) { t--; lo = firstOf(t, n); hi = firstOf(t + 1, n); }
  const i = Math.min(n - 1, lo + Math.floor(random() * Math.max(1, hi - lo))), slow = 0.16 + 0.5 * (random() + random()) / 2 + 0.03 * t;
  return { at: Math.round(start + length * slow), i };
}
