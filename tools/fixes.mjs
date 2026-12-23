// Applies library/fixes.json (accepted "this should count" reports) while the library is unpacked.
import fs from 'node:fs'; import { looseKey, strictKey } from '../public/js/engine/normalize.js';
export function loadFixes(file) {
  if (!fs.existsSync(file)) return null; let f; try { f = JSON.parse(fs.readFileSync(file, 'utf8')); } catch (e) { throw new Error('library/fixes.json has a typing mistake (' + e.message + '). Check commas and quotes.'); }
  const map = new Map(), at = p => { const k = String(p || '').trim().toLowerCase(); if (!map.has(k)) map.set(k, { add: [], remove: [] }); return map.get(k); };
  for (const x of f.add || []) if (x && x.prompt && x.answer) at(x.prompt).add.push(x); for (const x of f.remove || []) if (x && x.prompt && x.answer) at(x.prompt).remove.push(x); return map.size ? map : null;
}
export function fixPack(pack, fixes, log = () => {}) {
  let changed = false;
  for (const q of pack.q) {
    const f = fixes.get(q.p.toLowerCase()); if (!f) continue; const K = q.word ? strictKey : looseKey, find = n => q.a.findIndex(s => s.split('|').some(x => K(x) === K(n)));
    for (const r of f.remove) { const i = find(r.answer); if (i >= 0) { q.a.splice(i, 1); changed = true; log('removed', r.answer, 'from', q.p); } }
    for (const a of f.add) { const forms = String(a.answer).split('|').map(s => s.trim()).filter(Boolean), have = forms.map(find).find(i => i >= 0); if (have !== undefined) { const old = q.a[have].split('|'), extra = forms.filter(x => !old.some(o => K(o) === K(x))); if (extra.length) { q.a[have] = [...old, ...extra].join('|'); changed = true; log('new spelling for', old[0], 'in', q.p); } continue; } const like = a.like ? find(a.like) : -1; q.a.splice(like >= 0 ? like + 1 : Math.floor(q.a.length * 0.6), 0, forms.join('|')); changed = true; log('added', forms[0], 'to', q.p); }
  }
  return changed;
}
