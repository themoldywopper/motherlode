// Shared parts of the library builder: cleaning, checking, duplicate detection and pack composition.
import { looseKey, strictKey, fold, hash32 } from '../../public/js/engine/normalize.js';

export const CATS = ['places', 'people', 'sport', 'film', 'music', 'books', 'games', 'food', 'nature', 'science', 'body', 'words', 'everyday', 'history', 'brands', 'culture'];
export const MIN_ANSWERS = 12;
// Whole answers that never belong in a family game, and slurs that are dropped anywhere they appear as a word.
const BLOCK = new Set('fuck fucking fucker motherfucker shit bullshit shitty cunt cock cocks dick dicks dickhead prick pussy twat wank wanker slut sluts whore whores bitch bitches bastard bastards arsehole asshole assholes blowjob handjob dildo cum cumshot jizz orgasm porn porno pornography hentai incest rape rapist raping molest molester pedophile paedophile bestiality masturbate masturbation ejaculate anal anus penis vagina clitoris boner boob boobs tits titties titty nipple nipples horny erotica fetish bukkake gangbang threesome milf tranny shemale fag fags faggot faggots dyke dykes homo queer nigger niggers nigga niggas nigra coon coons darkie spic spics wetback beaner chink chinks gook gooks jap japs paki pakis kike kikes yid gyppo pikey wog wogs raghead towelhead sandnigger redskin squaw halfbreed mongoloid retard retards retarded spastic cripple tard negro negroes negress kaffir kaffirs golliwog'.split(' '));
const SLUR = new Set('nigger niggers nigga niggas faggot faggots fag fags kike kikes spic spics chink chinks gook gooks wetback paki pakis tranny coon coons darkie raghead towelhead kaffir kaffirs golliwog cunt cunts fuck fucking fucker motherfucker shit bullshit cumshot blowjob gangbang'.split(' '));
export function blocked(name) { const f = fold(name); return BLOCK.has(f.replace(/ /g, '')) || f.split(' ').some(w => SLUR.has(w)); }

const AN_OK = /\ban (hour|heir|honest|honou?r|herb|[AEFHILMNORSX]\b|[AEFHILMNORSX][A-Z0-9-]+\b|F1\b|8|11\b|18\b|80)/, A_OK = /\ba (uni|use|usu|uk|us\b|u-|u\.|euro|eu\b|eul|one|once|ut[ie]|ufo|ub?iq|ur[aiu]|usa\b|usb|uto|ew|ouija|u [a-z])/i;
export function promptProblem(p) {
  if (!/^Name (a|an|any|another|one|someone|somebody|something|somewhere|two|the|[A-Z0-9“"'])/.test(p)) return 'start';
  if (p.length < 9 || p.length > 96) return 'length'; if (/[.|_{}<>[\]]$|\||\s{2,}|undefined|null|NaN/.test(p)) return 'chars';
  const an = p.match(/\ban ["“']?[^aeiouAEIOU"“'\s]/); if (an && !AN_OK.test(p)) return 'article-an';
  const a = p.match(/\ba ["“']?[aeiouAEIO]/); if (a && !A_OK.test(p)) return 'article-a';
  return null;
}
/** Cleans one raw question. Returns {q} or {error}. */
export function clean(r) {
  if (!r || typeof r.p !== 'string' || !Array.isArray(r.a) || !r.key) return { error: 'shape' };
  const p = r.p.replace(/\s+/g, ' ').trim().replace(/\.$/, ''), bad = promptProblem(p); if (bad) return { error: bad };
  const word = !!r.word, K = word ? strictKey : looseKey, mains = new Map(), rows = [];
  for (const s of r.a) {
    if (typeof s !== 'string') continue;
    const forms = s.split('|').map(x => x.replace(/\s+/g, ' ').trim()).filter(Boolean); if (!forms.length) continue;
    let name = forms[0].replace(/\s*\([^)]*\)\s*$/, '').trim() || forms[0]; if (name.length > 72 || blocked(name)) continue;
    const k = K(name); if (!k) continue;
    if (mains.has(k)) { rows[mains.get(k)].al.push(...forms.slice(1)); continue; }
    mains.set(k, rows.length); rows.push({ name, k, al: forms.slice(1) });
  }
  const owner = new Map(mains); let aliases = 0; const a = [];
  rows.forEach((row, i) => {
    const keep = []; for (const x of row.al) { if (keep.length >= 14 || x.length > 72 || blocked(x)) continue; const k = K(x); if (!k || owner.has(k)) continue; owner.set(k, i); keep.push(x); }
    aliases += keep.length; a.push(keep.length ? row.name + '|' + keep.join('|') : row.name);
  });
  if (a.length < MIN_ANSWERS) return { error: 'few' };
  const c = CATS.includes(r.c) ? r.c : 'culture', q = Math.max(1, Math.min(5, Math.round(r.q || 3)));
  const o = { id: idOf(r.key), p, c, a }; if (word) o.word = 1; else if (r.loose) o.h = 1;
  return { q: o, meta: { key: r.key, fam: r.fam || r.key.split('|')[0], q, n: a.length, aliases, alt: (r.alt || []).filter(x => typeof x === 'string') }, keys: [...mains.keys()] };
}
export const idOf = key => hash32(key, 11).toString(36) + (hash32(key, 23) % 46656).toString(36).padStart(3, '0');
const STOP = new Set('name a an the of in that which is are was were kind type sort any one famous another something someone word or and to for from by with on at you it whose who has have had letter letters'.split(' '));
/** Same wording in a different order or with filler words gives the same text key. */
export function promptKey(p, word) {
  let t = fold(p.replace(/&/g, ' and ')).split(' '); if (word || /start|begin|end|contain|letter|rhym/i.test(p)) return t.map(w => ({ begins: 'starts', beginning: 'starts', starting: 'starts', begin: 'starts', ending: 'ends', finishes: 'ends', containing: 'contains', including: 'contains' })[w] || w).filter(w => !['name', 'a', 'an', 'the', 'that', 'word', 'which', 'letter', 'letters'].includes(w)).join(' ');
  return t.filter(w => !STOP.has(w)).map(w => w.length > 3 ? w.replace(/(es|s)$/, '') : w).sort().join(' ');
}
const H = 48, A = new Uint32Array(H), B = new Uint32Array(H); for (let i = 0; i < H; i++) { A[i] = (hash32('a' + i, 3) | 1) >>> 0; B[i] = hash32('b' + i, 5); }
export function signature(keys) { const s = new Uint32Array(H).fill(0xffffffff); for (const k of keys) { const h = hash32(k, 1); for (let i = 0; i < H; i++) { const v = (Math.imul(h, A[i]) + B[i]) >>> 0; if (v < s[i]) s[i] = v; } } return s; }
export const similarity = (x, y) => { let n = 0; for (let i = 0; i < H; i++) if (x[i] === y[i]) n++; return n / H; };
/** Remembers accepted questions and rejects repeats: same concept, same wording, or nearly the same answers. */
export class Uniqueness {
  constructor(limit = 0.7) { this.limit = limit; this.keys = new Set(); this.ids = new Set(); this.texts = new Map(); this.bands = new Map(); this.sigs = []; }
  why(m, id, p, word, sig) {
    if (this.keys.has(m.key)) return 'same-concept'; if (this.ids.has(id)) return 'id-clash';
    for (const t of [p, ...m.alt]) if (this.texts.has(promptKey(t, word))) return 'same-wording';
    const seen = new Set(); for (let b = 0; b < 12; b++) { const L = this.bands.get(b + ':' + sig.slice(b * 4, b * 4 + 4).join()); if (L) for (const j of L) if (!seen.has(j)) { seen.add(j); if (similarity(sig, this.sigs[j]) >= this.limit) return 'same-answers'; } }
    return null;
  }
  add(m, id, p, word, sig) { this.keys.add(m.key); this.ids.add(id); for (const t of [p, ...m.alt]) this.texts.set(promptKey(t, word), id); const j = this.sigs.push(sig) - 1; for (let b = 0; b < 12; b++) { const k = b + ':' + sig.slice(b * 4, b * 4 + 4).join(); const L = this.bands.get(k); if (L) L.push(j); else this.bands.set(k, [j]); } }
}
export function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
/**
 * Groups questions into digs of 7: no two prompts from one family, a spread of categories, easier prompts first,
 * and the most fun questions in the earliest digs. items: [{ref, c, fam, q}] → [[ref ×7], …]
 */
export function composePacks(items, random = rng(7)) {
  const sorted = [...items].sort((x, y) => y.q - x.q), queues = new Map(); for (const it of sorted) { if (!queues.has(it.c)) queues.set(it.c, []); queues.get(it.c).push(it); }
  const packs = [], n = Math.floor(sorted.length / 7);
  for (let p = 0; p < n; p++) {
    const chosen = [], fams = new Set(), used = new Map(), bar = sorted[Math.min(sorted.length - 1, p * 7 + 6)].q - 0.02; // how good this dig's prompts should be
    for (let step = 0; chosen.length < 7 && step < 90; step++) {
      const slack = step < 14 ? step * 0.06 : step < 40 ? 1 + step * 0.06 : 9, room = step < 40 ? 2 : step < 60 ? 4 : 7; let best = null, bs = -1, bi = 0;
      for (const [c, l] of queues) {
        const u = used.get(c) || 0; if (!l.length || u >= room) continue; let k = -1; for (let i = 0; i < l.length && i < 500; i++) { if (l[i].q < bar - slack) break; if (step > 75 || !fams.has(l[i].fam)) { k = i; break; } } if (k < 0) continue;
        const score = (Math.sqrt(l.length) * (0.4 + random())) / (1 + u * 2.5); if (score > bs) { bs = score; best = c; bi = k; }
      }
      if (!best) continue; const it = queues.get(best).splice(bi, 1)[0]; chosen.push(it); fams.add(it.fam); used.set(best, (used.get(best) || 0) + 1);
    }
    if (chosen.length < 7) break; packs.push(chosen.sort((x, y) => Math.round(y.q) - Math.round(x.q) || random() - 0.5).map(x => x.ref));
  }
  return packs;
}
