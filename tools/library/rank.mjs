// Keeps famous answers near the top of the list (a common answer must score like one). Some lists were ordered with data about a different
// thing of the same name: "Iron Man" was scored as an old film nobody remembers. A famous name may never sit deeper than its fame allows.
import fs from 'node:fs'; import path from 'node:path'; import { looseKey } from '../../public/js/engine/normalize.js';
const D = path.join(import.meta.dirname, 'culture/data'), read = f => fs.readFileSync(path.join(D, f), 'utf8').split(/[;\n]/).map(x => x.trim()).filter(Boolean), more = {};
for (const l of fs.readFileSync(path.join(D, 'famous_more.txt'), 'utf8').split('\n')) { const m = /^(song|game|person): (.*)$/.exec(l); if (m) more[m[1]] = m[2].split(';'); }
const table = (...lists) => { const t = new Map(); for (const l of lists) l.forEach((x, i) => { const k = looseKey(x); if (k && !(t.get(k) <= i)) t.set(k, i); }); return t; };
const FILMS = table(read('known_films.txt')), TV = table(read('known_tv.txt')), MUSIC = table(read('known_music.txt')), SONGS = table(more.song), GAMES = table(more.game), PEOPLE = table(read('known_actors.txt'), read('known_music.txt'), more.person);
const tableFor = f => /^film/.test(f) ? FILMS : /^tv/.test(f) ? TV : /^song/.test(f) ? SONGS : /^vgame/.test(f) ? GAMES : /^band/.test(f) ? MUSIC : /^(person|actor)/.test(f) ? PEOPLE : null;
const depth = r => r < 30 ? 0.2 : r < 90 ? 0.38 : r < 250 ? 0.5 : 0.62; // how far down, on the scale used in public/js/engine/tiers.js
/** Reorders q.a in place. Returns the number of answers moved up. */
export function rankFamous(q, fam) {
  const t = tableFor(fam || ''); if (!t || q.word || /Indian|Bollywood|India\b/.test(q.p)) return 0; const n = q.a.length; let moved = 0;
  const rows = q.a.map((s, i) => { const r = t.get(looseKey(s.split('|')[0])); if (r === undefined) return { s, i, k: i, r: 1e9 }; const top = Math.floor(n ** depth(r)) - 1; if (top < i) moved++; return { s, i, k: Math.min(i, top), r }; });
  if (moved) q.a = rows.sort((x, y) => x.k - y.k || x.r - y.r || x.i - y.i).map(x => x.s); return moved;
}
