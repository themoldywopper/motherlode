// Builds the library archives from checked question files.
//   node tools/library/assemble.mjs --in <folder with *.jsonl> [--dict words.txt] [--out library] [--daily 730] [--reserve 0.08]
import fs from 'node:fs'; import path from 'node:path'; import readline from 'node:readline';
import { clean, signature, Uniqueness, composePacks, rng } from './core.mjs';
import { derive } from './derive.mjs';
import { encodePack, writeArchive } from '../mlp.mjs';
import { WordFilter } from '../../public/js/engine/match.js';
import { strictKey, looseKey, fold } from '../../public/js/engine/normalize.js';

const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const IN = arg('in', '/home/claude/build/questions'), OUT = arg('out', 'library'), DAILY = +arg('daily', 730), RESERVE = +arg('reserve', 0.08), DERIVE = +arg('derive', 5000), MINQ = +arg('minq', 2), dry = process.argv.includes('--dry');
const t0 = Date.now(), log = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(1) + 's', ...a);
const files = fs.readdirSync(IN).filter(f => f.endsWith('.jsonl')).sort((a, b) => (b.startsWith('curated') - a.startsWith('curated')) || a.localeCompare(b));
const errors = {}, samples = {}, pool = []; let read = 0;
const spool = path.join(OUT, '.spool'); fs.mkdirSync(OUT, { recursive: true }); const fd = fs.openSync(spool, 'w+'); let off = 0;
const put = o => { const b = Buffer.from(JSON.stringify(o)); fs.writeSync(fd, b, 0, b.length, off); const r = [off, b.length]; off += b.length; return r; };
const get = r => { const b = Buffer.alloc(r[1]); fs.readSync(fd, b, 0, r[1], r[0]); return JSON.parse(b.toString()); };
const real = new Map(); // short names seen in answers → best rank, for the real-word filter
function take(raw, src) {
  const r = clean(raw); if (r.error) { errors[r.error] = (errors[r.error] || 0) + 1; (samples[r.error] ||= []).length < 6 && samples[r.error].push(src + ': ' + String(raw && raw.p).slice(0, 80)); return; }
  if (r.meta.q < MINQ) { errors.obscure = (errors.obscure || 0) + 1; return; }
  if (!r.q.word) for (let i = 0; i < Math.min(300, r.q.a.length); i++) { const n = r.q.a[i].split('|')[0]; if (n.length <= 16 && !n.includes(' ')) real.set(looseKey(n), 1); }
  const it = { at: put(r.q), id: r.q.id, p: r.q.p, c: r.q.c, word: r.q.word, sig: signature(r.keys), src, ...r.meta }; pool.push(it); return it;
}
// Hand-written lists are typed in lower case. Lists made of proper names ("Albert einstein") get their capitals back.
const proper = new Set(), ACR = 'tv dvd cd ecg mri usb atm gps led pc uv bbq diy ac hiv aids ivf bmw kfc nasa bbc uk usa us ufo vr ai lol omg brb btw lmao rofl fomo yolo tbh imo smh dm ttyl idk nsfw gif jpg pdf sms cctv suv hgv mp3 pe it ict'.split(' ');
for (const f of files.filter(f => /^(places-(people-(occupation|nation|country)|city|listed)|culture-(books|media))\.jsonl$/.test(f))) { const rl = readline.createInterface({ input: fs.createReadStream(path.join(IN, f)), crlfDelay: Infinity }); for await (const l of rl) { const o = JSON.parse(l); if (f === 'culture-media.jsonl' && !/^(char|band|car|tv|org)\./.test(o.fam)) continue; for (const a of o.a) { const n = a.split('|')[0]; if (/^\S+ .*[A-Z]/.test(n)) proper.add(n.toLowerCase()); } } }
const SMALLW = new Set(['of', 'the', 'and', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'de', 'da', 'del', 'la', 'le', 'van', 'von', 'bin', 'with', 'by']);
const title = n => n.split(' ').map((w, i) => i && SMALLW.has(w) ? w : w.replace(/^(\W*)(\w)/, (m, x, y) => x + y.toUpperCase()).replace(/-(\w)/g, (m, x) => '-' + x.toUpperCase())).join(' ');
function capitals(o) {
  const names = o.a.map(a => a.split('|')[0]), multi = names.filter(n => n.includes(' ')), known = multi.filter(n => proper.has(n.toLowerCase())).length, fix = multi.length >= 6 && known / multi.length >= 0.4 || /^Name (a character|an? (\w+ )?festival|a fairy tale|a nursery rhyme|a (famous|well-known) (landmark|person|building|painting))/.test(o.p);
  o.a = o.a.map(a => { const i = a.indexOf('|'); let n = i < 0 ? a : a.slice(0, i); if (fix) n = title(n); n = n.replace(/[A-Za-z0-9]+/g, w => /^[A-Z]?[a-z0-9]+$/.test(w) && ACR.includes(w.toLowerCase()) && !['it', 'us', 'led', 'pe', 'ai', 'ac'].includes(w.toLowerCase()) ? w.toUpperCase() : w); return i < 0 ? n : n + a.slice(i); }); if (fix) capitals.n = (capitals.n || 0) + 1; return o;
}
for (const f of files) {
  const src = f.split('-')[0]; let n = 0; const rl = readline.createInterface({ input: fs.createReadStream(path.join(IN, f)), crlfDelay: Infinity });
  for await (const line of rl) { if (!line.trim()) continue; read++; n++; let o; try { o = JSON.parse(line); } catch { errors.json = (errors.json || 0) + 1; continue; } take(src === 'curated' ? capitals(o) : o, src); }
  log(f, n);
}
log('proper names', proper.size, 'lists given capitals', capitals.n); log('read', read, 'usable', pool.length, 'errors', errors); if (process.argv.includes('--show')) console.log(samples);
const rand = rng(20261224), uniq = new Uniqueness(), kept = [], why = {};
const rank = { curated: 0.6 };
pool.forEach(it => { it.o = it.q + (rank[it.src] || 0) + rand() * 0.3; }); pool.sort((a, b) => b.o - a.o || b.n - a.n);
for (const it of pool) { const w = uniq.why(it, it.id, it.p, it.word, it.sig); if (w) { why[w] = (why[w] || 0) + 1; continue; } uniq.add(it, it.id, it.p, it.word, it.sig); kept.push(it); }
log('distinct', kept.length, 'rejected', why);
if (DERIVE > 0) { // widen with letter versions of the strongest lists
  let made = 0; const perCat = {}; const seeds = kept.filter(k => !k.word && k.n >= 150 && k.q >= 3).sort((a, b) => b.o - a.o);
  for (const s of seeds) { if (made >= DERIVE) break; if ((perCat[s.c] || 0) > DERIVE / 7) continue; const q = get(s.at); let one = 0;
    for (const d of derive(q, s)) { if (one >= 14) break; const r = clean(d); if (r.error) continue; const sig = signature(r.keys), m = { ...r.meta }; const w = uniq.why(m, r.q.id, r.q.p, 0, sig); if (w) continue; uniq.add(m, r.q.id, r.q.p, 0, sig); kept.push({ at: put(r.q), id: r.q.id, p: r.q.p, c: r.q.c, sig, src: 'derived', o: r.meta.q + rand() * 0.3 - 0.25, ...m }); made++; one++; perCat[s.c] = (perCat[s.c] || 0) + 1; } }
  log('derived', made, perCat);
}
const by = (f) => kept.reduce((m, k) => (m[f(k)] = (m[f(k)] || 0) + 1, m), {});
log('total distinct', kept.length, 'answers', kept.reduce((s, k) => s + k.n, 0), 'aliases', kept.reduce((s, k) => s + k.aliases, 0)); console.log('by category', by(k => k.c)); console.log('by quality', by(k => k.q)); console.log('by source', by(k => k.src));
if (dry) { fs.closeSync(fd); fs.unlinkSync(spool); process.exit(0); }
// Split into three separate vaults so no mode can ever repeat another mode's question.
kept.sort((a, b) => b.o - a.o); const reserveN = Math.floor(kept.length * RESERVE), live = kept.slice(0, kept.length - reserveN), reserve = kept.slice(kept.length - reserveN);
const dailyN = Math.min(DAILY * 7, Math.floor(live.length * 0.2)), good = live.filter(k => k.q >= 3), step = Math.max(1, good.length / dailyN), daily = new Set(); for (let i = 0; daily.size < dailyN && i < good.length; i += step) daily.add(good[Math.floor(i)]);
const rest = live.filter(k => !daily.has(k)), solo = [], arena = []; rest.forEach((k, i) => (i % 5 < 3 ? solo : arena).push(k));
const stats = { built: new Date().toISOString().slice(0, 10), modes: {} };
function vault(name, prefix, items, split) {
  const packs = composePacks(items.map(k => ({ ref: k, c: k.c, fam: k.fam, q: k.o })), rng(prefix.charCodeAt(0))), entries = packs.map((p, i) => ({ id: prefix + (i + 1), data: encodePack({ id: prefix + (i + 1), q: p.map(k => get(k.at)) }) }));
  for (const f of fs.readdirSync(OUT)) if (new RegExp(`^${name}(-\\d+)?\\.mlp$`).test(f)) fs.unlinkSync(path.join(OUT, f));
  let part = [], size = 0, no = 1; const flush = () => { if (part.length) writeArchive(path.join(OUT, split ? `${name}-${no++}.mlp` : `${name}.mlp`), part); part = []; size = 0; };
  for (const e of entries) { part.push(e); size += e.data.length; if (split && size > 18e6) flush(); } flush();
  const used = packs.flat(); stats.modes[name] = { packs: packs.length, questions: used.length, answers: used.reduce((s, k) => s + k.n, 0), aliases: used.reduce((s, k) => s + k.aliases, 0), bytes: entries.reduce((s, e) => s + e.data.length, 0) }; log(name, stats.modes[name]); return used;
}
const used = [...vault('solo', 's', solo, true), ...vault('daily', 'd', [...daily].sort((a, b) => b.o - a.o), true), ...vault('arena', 'a', arena, true)], usedSet = new Set(used), spare = kept.filter(k => !usedSet.has(k));
{ const list = spare.map(k => { const q = get(k.at); return { id: 'r' + k.id, data: encodePack({ q, meta: { key: k.key, fam: k.fam, q: k.q, alt: k.alt, n: k.n, aliases: k.aliases } }) }; }); let part = [], size = 0, no = 1; for (const f of fs.readdirSync(OUT)) if (/^reserve-\d+\.mlp$/.test(f)) fs.unlinkSync(path.join(OUT, f)); for (const e of list) { part.push(e); size += e.data.length; if (size > 18e6) { writeArchive(path.join(OUT, `reserve-${no++}.mlp`), part); part = []; size = 0; } } if (part.length) writeArchive(path.join(OUT, `reserve-${no}.mlp`), part); stats.reserve = { questions: spare.length }; log('reserve', spare.length); }
// index of every published concept, so later additions can never repeat one
fs.writeFileSync(path.join(OUT, 'concepts.json'), JSON.stringify(used.map(k => [k.id, k.key, k.fam, k.q])));
// real-word filter
const dict = arg('dict', path.join(OUT, 'dictionary.txt')); const words = fs.existsSync(dict) ? fs.readFileSync(dict, 'utf8').split('\n').map(strictKey).filter(w => w.length > 2) : []; for (const w of words) real.set(w, 1);
const wf = new WordFilter(new Uint8Array(Math.ceil(real.size * 9.6 / 8))); for (const w of real.keys()) wf.add(w); fs.writeFileSync(path.join(OUT, 'words.bin'), wf.b); log('real words', real.size, 'filter bytes', wf.b.length);
stats.total = { questions: used.length, withReserve: kept.length, answers: used.reduce((s, k) => s + k.n, 0), aliases: used.reduce((s, k) => s + k.aliases, 0), distinctPrompts: new Set(used.map(k => k.p)).size };
stats.byCategory = used.reduce((m, k) => (m[k.c] = (m[k.c] || 0) + 1, m), {}); stats.byQuality = used.reduce((m, k) => (m[k.q] = (m[k.q] || 0) + 1, m), {}); stats.dailyStart = '2026-12-23';
fs.writeFileSync(path.join(OUT, 'stats.json'), JSON.stringify(stats, null, 1)); fs.closeSync(fd); fs.unlinkSync(spool); log('done', stats.total);
