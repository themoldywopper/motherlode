// Decides whether a typed answer counts, and which library entry it is.
import { fold, looseKey, strictKey, singulars, spellingKey, distance, hash32 } from './normalize.js';

const cache = new WeakMap();
const maskOf = k => { let m = 0; for (let i = 0; i < k.length; i++) { const c = k.charCodeAt(i) - 97; if (c >= 0 && c < 26) m |= 1 << c; } return m; };
const bits = x => { x -= (x >>> 1) & 0x55555555; x = (x & 0x33333333) + ((x >>> 2) & 0x33333333); return Math.imul((x + (x >>> 4)) & 0x0f0f0f0f, 0x01010101) >>> 24; };

/** Lookup tables for one question (built once, then cached). */
export function indexQuestion(q) {
  let ix = cache.get(q); if (ix) return ix;
  const map = new Map(), weak = new Map(), names = new Array(q.a.length), spell = new Map();
  for (let i = 0; i < q.a.length; i++) {
    const forms = q.a[i].split('|'); names[i] = forms[0];
    for (const f of forms) {
      const k = q.word ? strictKey(f) : looseKey(f); if (!k) continue;
      if (!map.has(k)) map.set(k, i);
      if (!q.word) { const s = strictKey(f); if (s !== k && !map.has(s)) map.set(s, i); }
    }
  }
  if (!q.word) for (const [k, i] of map) {
    for (const s of singulars(k)) if (!map.has(s) && !weak.has(s)) weak.set(s, i);
    const b = spellingKey(k); if (!spell.has(b)) spell.set(b, i);
  }
  ix = { map, weak, spell, names, keys: null }; cache.set(q, ix); return ix;
}
export const answerName = (q, i) => { const s = q.a[i], p = s.indexOf('|'); return p < 0 ? s : s.slice(0, p); };

/** How many wrong letters are forgiven. It depends on how much you typed: up to 4 letters none, 5 to 7 one, 8 or more two. */
export const allowance = typed => typed <= 4 ? 0 : typed <= 7 ? 1 : 2;

/**
 * judge(question, text, {realWords}) → {status, index, answer, how}
 *   ok     it counts: the name or an alias, whatever the capitals, spaces, accents, "the", plural or British/American spelling
 *          Part of a name counts too: "James" is the best-known James in the list, "Becker" is Boris Becker.
 *          In everyday questions (q.h) a kind of an answer counts as that answer: "steak knife" is a knife
 *   maybe  a good guess at what you meant (a typo, or part of an ordinary phrase). The player confirms it by digging again
 *   near   just outside what is forgiven
 *   no / empty
 * realWords: optional filter with has(word); a different real word is not treated as a typo.
 */
export function judge(q, text, opts = {}) {
  text = String(text == null ? '' : text).slice(0, 90);
  const ix = indexQuestion(q), give = (status, i, how) => ({ status, index: i, answer: ix.names[i], how }), ok = (i, how) => give('ok', i, how);
  const strict = strictKey(text); if (!strict) return { status: 'empty' };
  if (q.word) { const i = ix.map.get(strict); return i === undefined ? { status: 'no' } : ok(i, 'exact'); }
  const k = looseKey(text) || strict;
  for (const c of [k, strict]) { const i = ix.map.get(c); if (i !== undefined) return ok(i, 'exact'); }
  // "it's a …", "kind of …" and similar lead-ins
  const lead = fold(text).replace(/^(its |it is |i think |maybe |um |uh )+/, '').replace(/^(some|my|your|kind of|type of) /, '');
  if (lead !== fold(text)) { const i = ix.map.get(looseKey(lead)); if (i !== undefined) return ok(i, 'exact'); }
  // part of a name: "James" for "LeBron James". When several fit, the best-known one counts.
  if (!ix.keys) { ix.keys = []; for (const [key, i] of ix.map) if (key.length > 3) ix.keys.push([key, i, maskOf(key)]); }
  const hit = k.length >= 3 && !SMALL.has(fold(text)) ? partOf(q, ix, k, fold(text)) : [], name = hit.length ? ix.names[hit[0]] : '';
  if (/ /.test(name) && name.split(' ').every(w => !/^[a-z]/.test(w) || SMALL.has(w))) return ok(hit[0], 'part');
  // plurals, both directions
  if (ix.weak.has(k)) return ok(ix.weak.get(k), 'plural');
  for (const s of singulars(k)) { const i = ix.map.get(s) ?? ix.weak.get(s); if (i !== undefined) return ok(i, 'plural'); }
  // British/American spelling and doubled letters; only a suggestion when the text is a different real word
  const real = opts.realWords, isReal = w => real ? real.has(w) : false, single = !fold(text).includes(' ');
  const b = spellingKey(k), known = k.length > 2 && isReal(k);
  if (ix.spell.has(b)) return give(known && single ? 'maybe' : 'ok', ix.spell.get(b), 'spelling');
  // a kind of something on the list: "steak knife", "red plastic cup"
  if (q.h && !single) { const w = fold(text).split(' '); for (let n = Math.min(3, w.length - 1); n > 0; n--) { const t = looseKey(w.slice(-n).join(' ')); if (t.length < 3 || !w.slice(0, -n).every(x => !real || x.length < 3 || isReal(x))) continue; let i = ix.map.get(t) ?? ix.weak.get(t); for (const s of singulars(t)) i ??= ix.map.get(s); if (i !== undefined) return ok(i, 'kind'); } }
  // part of an ordinary phrase: "armpit" for "Armpit hair"
  if (hit.length && k.length >= 4) { if (hit.length > 1) return ok(hit[0], 'part'); if (k.length >= 0.4 * looseKey(name).length) return give('maybe', hit[0], 'part'); }
  // typos: compared with every name and alias, with and without a final "s". The closest wins, then the best known.
  const L = k.length, max = allowance(L); let near = false;
  if (L >= 5) {
    let best = max + 2, at = -1, atKey = '';
    for (const t of L > 5 && k.endsWith('s') && !k.endsWith('ss') ? [k, k.slice(0, -1)] : [k]) {
      const m = maskOf(t), T = t.length;
      for (const [key, i, km] of ix.keys) {
        const d0 = Math.abs(key.length - T); if (d0 > max + 1 || d0 >= best + 1 || bits(m ^ km) > 2 * Math.min(best, max + 1)) continue;
        if (T <= 5 && key.charCodeAt(0) !== t.charCodeAt(0)) continue;
        const d = distance(t, key, Math.min(best, max + 1)); if (d < best || (d === best && i < at)) { best = d; at = i; atKey = key; }
      }
    }
    if (at >= 0 && best <= max) {
      let fine = !known || (single && L >= 7 && best === 1); // "Columbia" may well mean Colombia: ask. Short real words are left alone.
      if (fine && !single && real) { // a longer answer whose changed word is itself a real word is a different answer
        const tw = fold(text).split(' '), nw = fold(q.a[at].split('|').find(f => looseKey(f) === atKey) || ix.names[at]).split(' ');
        if (tw.length === nw.length && tw.some((w, j) => w !== nw[j] && w.length > 2 && isReal(w) && [...w].sort().join() !== [...nw[j]].sort().join())) fine = false; // swapped letters ("niel") are still a slip
      }
      if (/\d/.test(k) && k.replace(/\D/g, '') !== atKey.replace(/\D/g, '')) fine = false; // never "fix" numbers
      if (fine) return give('maybe', at, 'typo');
    } else if (at >= 0 && best === max + 1 && L > 5 && !known) { if (distance(b, spellingKey(atKey), max) <= max) return give('maybe', at, 'typo'); near = true; } // doubled letters do not use up the allowance
  }
  return { status: near ? 'near' : 'no' };
}
/** Answers in which the typed words are the first or the last whole words: the best known first, two at most. */
const SMALL = new Set('the a an and or of in on at to for with from by this that my your his her its our you it is are was not no new san saint von van der den del los las el la le de da di du al bin ibn mr mrs dr sir'.split(' '));
function partOf(q, ix, k, typed) {
  const found = new Set(), t = typed.replace(/^(the|a|an) /, ''); let looked = 0;
  for (const [key, i] of ix.keys) {
    if (key.length <= k.length || found.has(i) || !(key.startsWith(k) || key.endsWith(k))) continue; if (++looked > 6000 || found.size > 1) break;
    if (q.a[i].split('|').some(f => { const n = fold(f).replace(/^(the|a|an) /, ''); return n.startsWith(t + ' ') || n.endsWith(' ' + t); })) found.add(i);
  }
  return [...found];
}

/** Compact real-word filter (Bloom filter). */
export class WordFilter {
  constructor(bytes, k = 5) { this.b = bytes; this.m = bytes.length * 8; this.k = k; }
  has(w) { const a = hash32(w, 7), d = hash32(w, 77) | 1; for (let i = 0; i < this.k; i++) { const p = ((a + Math.imul(i, d)) >>> 0) % this.m; if (!(this.b[p >> 3] & (1 << (p & 7)))) return false; } return true; }
  add(w) { const a = hash32(w, 7), d = hash32(w, 77) | 1; for (let i = 0; i < this.k; i++) { const p = ((a + Math.imul(i, d)) >>> 0) % this.m; this.b[p >> 3] |= 1 << (p & 7); } }
}
