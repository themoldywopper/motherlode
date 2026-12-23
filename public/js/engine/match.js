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

/**
 * judge(question, text, {realWords}) → {status:'ok'|'near'|'no'|'empty', index, answer, how}
 * realWords: optional filter with has(word); stops a different real word from being accepted as a typo.
 */
export function judge(q, text, opts = {}) {
  text = String(text == null ? '' : text).slice(0, 90);
  const ix = indexQuestion(q), ok = (i, how) => ({ status: 'ok', index: i, answer: ix.names[i], how });
  const strict = strictKey(text); if (!strict) return { status: 'empty' };
  if (q.word) { const i = ix.map.get(strict); return i === undefined ? { status: 'no' } : ok(i, 'exact'); }
  const k = looseKey(text) || strict;
  for (const c of [k, strict]) { const i = ix.map.get(c); if (i !== undefined) return ok(i, 'exact'); }
  // "it's a …", "kind of …" and similar lead-ins
  const lead = fold(text).replace(/^(its |it is |i think |maybe |um |uh )+/, '').replace(/^(some|my|your|kind of|type of) /, '');
  if (lead !== fold(text)) { const i = ix.map.get(looseKey(lead)); if (i !== undefined) return ok(i, 'exact'); }
  // plurals, both directions
  if (ix.weak.has(k)) return ok(ix.weak.get(k), 'plural');
  for (const s of singulars(k)) { const i = ix.map.get(s) ?? ix.weak.get(s); if (i !== undefined) return ok(i, 'plural'); }
  // British/American spelling and doubled letters, unless the text is a different real word
  const real = opts.realWords, isReal = w => real ? real.has(w) : false, single = !fold(text).includes(' ');
  const b = spellingKey(k), known = k.length > 2 && isReal(k);
  if (ix.spell.has(b) && (!known || !single)) return ok(ix.spell.get(b), 'spelling');
  // small typos
  const L = k.length; if (L < 4) return { status: 'no' };
  const max = L <= 8 ? 1 : L <= 14 ? 2 : 3;
  if (!ix.keys) { ix.keys = []; for (const [key, i] of ix.map) if (key.length > 3) ix.keys.push([key, i, maskOf(key)]); }
  const m = maskOf(k); let best = max + 2, at = -1, atKey = '';
  for (const [key, i, km] of ix.keys) {
    const d0 = Math.abs(key.length - L); if (d0 > max + 1 || d0 >= best + 1 || bits(m ^ km) > 2 * Math.min(best, max + 1)) continue;
    if (L <= 5 && key.charCodeAt(0) !== k.charCodeAt(0)) continue;
    const d = distance(k, key, Math.min(best, max + 1)); if (d < best || (d === best && i < at)) { best = d; at = i; atKey = key; }
  }
  if (at < 0) return { status: 'no' };
  if (best <= max) {
    if (known) return { status: 'no' };
    if (!single && real) { // a multi-word answer whose changed word is itself a real word is a different answer
      const tw = fold(text).split(' '), nw = fold(q.a[at].split('|').find(f => looseKey(f) === atKey) || ix.names[at]).split(' ');
      if (tw.length === nw.length && tw.some((w, j) => w !== nw[j] && w.length > 2 && isReal(w))) return { status: 'no' };
    }
    if (/\d/.test(k) && k.replace(/\D/g, '') !== atKey.replace(/\D/g, '')) return { status: 'no' }; // never "fix" numbers
    return ok(at, 'typo');
  }
  return best === max + 1 && L > 5 && !known ? { status: 'near' } : { status: 'no' };
}

/** Compact real-word filter (Bloom filter). */
export class WordFilter {
  constructor(bytes, k = 5) { this.b = bytes; this.m = bytes.length * 8; this.k = k; }
  has(w) { const a = hash32(w, 7), d = hash32(w, 77) | 1; for (let i = 0; i < this.k; i++) { const p = ((a + Math.imul(i, d)) >>> 0) % this.m; if (!(this.b[p >> 3] & (1 << (p & 7)))) return false; } return true; }
  add(w) { const a = hash32(w, 7), d = hash32(w, 77) | 1; for (let i = 0; i < this.k; i++) { const p = ((a + Math.imul(i, d)) >>> 0) % this.m; this.b[p >> 3] |= 1 << (p & 7); } }
}
