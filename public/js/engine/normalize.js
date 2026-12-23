// Turns what a player types into a comparison key. Shared by the website, the referee and the library builder.
const LETTERS = { 'ß': 'ss', 'æ': 'ae', 'œ': 'oe', 'ø': 'o', 'ł': 'l', 'đ': 'd', 'ð': 'd', 'þ': 'th', 'ı': 'i', 'ħ': 'h', 'ŋ': 'ng', 'ə': 'e', 'ɑ': 'a', 'ʔ': '' };
const ABBR = { saint: 'st', sainte: 'st', mount: 'mt', fort: 'ft', doctor: 'dr', mister: 'mr', versus: 'vs', junior: 'jr', senior: 'sr', number: 'no' };
const UNITS = { zero: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17, eighteen: 18, nineteen: 19 };
const TENS = { twenty: 20, thirty: 30, forty: 40, fourty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90 };
const ORD = { first: 1, second: 2, third: 3, fourth: 4, fifth: 5, sixth: 6, seventh: 7, eighth: 8, ninth: 9, tenth: 10, eleventh: 11, twelfth: 12, thirteenth: 13, twentieth: 20 };
const ROMAN = { ii: 2, iii: 3, iv: 4, vi: 6, vii: 7, viii: 8, ix: 9, xi: 11, xii: 12, xiii: 13, xiv: 14, xv: 15, xvi: 16 };
const ROMAN_LAST = { i: 1, v: 5, x: 10 };
const SMALL = new Set(['the', 'a', 'an', 'and']);

/** Lower-case, no accents, no punctuation, single spaces. */
export function fold(s) {
  s = String(s == null ? '' : s).normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  s = s.replace(/[ßæœøłđðþıħŋəɑʔ]/g, c => LETTERS[c]);
  s = s.replace(/['’‘`´ʻʼʿʾ.]/g, '').replace(/&/g, ' and ').replace(/\+/g, ' plus ').replace(/#(?=\s|$)/g, ' sharp ');
  return s.replace(/[^\p{L}\p{N}\p{M}]+/gu, ' ').trim();
}
function numbers(t) { // turns number words into digits: "twenty one" → 21, "one hundred and one" → 101
  const out = []; let i = 0;
  while (i < t.length) {
    let w = t[i];
    if (w in UNITS || w in TENS) {
      let v = w in UNITS ? UNITS[w] : TENS[w]; i++;
      if (w in TENS && t[i] in UNITS && UNITS[t[i]] > 0 && UNITS[t[i]] < 10) { v += UNITS[t[i]]; i++; }
      if (t[i] === 'hundred') { v *= 100; i++; let j = t[i] === 'and' ? i + 1 : i;
        if (t[j] in TENS) { v += TENS[t[j]]; i = j + 1; if (t[i] in UNITS && UNITS[t[i]] < 10) { v += UNITS[t[i]]; i++; } } else if (t[j] in UNITS) { v += UNITS[t[j]]; i = j + 1; } }
      out.push(String(v)); continue;
    }
    if (w in ORD) out.push(String(ORD[w])); else if (/^\d+(st|nd|rd|th)$/.test(w)) out.push(w.replace(/\D+$/, '')); else out.push(w);
    i++;
  }
  return out;
}
/** Loose key: spacing, case, accents, punctuation, a/an/the/and, number words, roman numerals and common short forms folded. */
export function looseKey(s) {
  let t = fold(s).split(' ').filter(Boolean); if (!t.length) return '';
  if (t.length > 1) {
    t = numbers(t);
    const n = t.length;
    t = t.map((w, i) => i > 0 && ROMAN[w] ? String(ROMAN[w]) : i > 0 && i === n - 1 && ROMAN_LAST[w] ? String(ROMAN_LAST[w]) : w);
    const kept = t.filter((w, i) => !(SMALL.has(w) && i < t.length - 1)); if (kept.length) t = kept;
  }
  return t.map(w => ABBR[w] || w).join('');
}
/** Strict key for spelling prompts: letters and digits only. */
export function strictKey(s) { return fold(s).replace(/ /g, ''); }
/** Singular forms a plural key could come from. */
export function singulars(k) {
  if (k.length < 4 || !k.endsWith('s') || k.endsWith('ss')) return [];
  const out = [k.slice(0, -1)];
  if (k.endsWith('ies') && k.length > 4) out.push(k.slice(0, -3) + 'y');
  if (k.endsWith('es')) out.push(k.slice(0, -2));
  if (k.endsWith('ves')) out.push(k.slice(0, -3) + 'f', k.slice(0, -3) + 'fe');
  return out;
}
/** Folds British/American spelling and doubled letters. Used on both sides, only after exact matching fails. */
export function spellingKey(k) {
  return k.replace(/grey/g, 'gray').replace(/our/g, 'or').replace(/(i|y)s(e|a|i)/g, '$1z$2').replace(/ae|oe/g, 'e').replace(/ogue/g, 'og')
    .replace(/tre$/, 'ter').replace(/enc(e|es)$/, 'ens$1').replace(/yre$/, 'ire').replace(/([a-z])\1/g, '$1');
}
/** Damerau–Levenshtein distance with an early exit above max. */
export function distance(a, b, max) {
  const n = a.length, m = b.length; if (Math.abs(n - m) > max) return max + 1;
  let p2 = [], p1 = new Array(m + 1), cur = new Array(m + 1); for (let j = 0; j <= m; j++) p1[j] = j;
  for (let i = 1; i <= n; i++) {
    cur[0] = i; let best = i;
    for (let j = 1; j <= m; j++) {
      const c = a.charCodeAt(i - 1) === b.charCodeAt(j - 1) ? 0 : 1;
      let v = Math.min(p1[j] + 1, cur[j - 1] + 1, p1[j - 1] + c);
      if (i > 1 && j > 1 && a.charCodeAt(i - 1) === b.charCodeAt(j - 2) && a.charCodeAt(i - 2) === b.charCodeAt(j - 1)) v = Math.min(v, p2[j - 2] + 1);
      cur[j] = v; if (v < best) best = v;
    }
    if (best > max) return max + 1;
    const t = p2; p2 = p1; p1 = cur; cur = t.length ? t : new Array(m + 1);
  }
  return p1[m];
}
/** Short stable hash used for question ids and the real-word filter. */
export function hash32(s, seed = 0) {
  let h = 2166136261 ^ seed; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
  h ^= h >>> 15; h = Math.imul(h, 2246822507); h ^= h >>> 13; h = Math.imul(h, 3266489909); h ^= h >>> 16; return h >>> 0;
}
