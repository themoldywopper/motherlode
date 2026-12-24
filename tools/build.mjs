// Prepares the site for hosting. Runs by itself before every deploy (see firebase.json); needs no installs.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { openArchive, encodePack, writeArchive } from './mlp.mjs'; import { loadFixes, fixPack } from './fixes.mjs';
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url))), lib = path.join(root, 'library'), data = path.join(root, 'public/data'), only = process.argv[2];
const stamp = path.join(data, '.stamp'), files = fs.readdirSync(lib).filter(f => f.endsWith('.mlp') || f === 'words.bin' || f === 'stats.json' || f === 'rota.json').sort(), fixes = loadFixes(path.join(lib, 'fixes.json')), sig = files.map(f => { const s = fs.statSync(path.join(lib, f)); return f + s.size; }).join() + JSON.stringify([...(fixes || [])]);
const rota = fs.existsSync(path.join(lib, 'rota.json')) ? JSON.parse(fs.readFileSync(path.join(lib, 'rota.json'))) : {};
const bytes = (a, id) => { if (!fixes) return a.raw(id); const p = a.get(id); return fixPack(p, fixes, (...m) => console.log(...m)) ? encodePack(p) : a.raw(id); };
const parts = name => files.filter(f => new RegExp(`^${name}-\\d+\\.mlp$`).test(f)).sort((a, b) => parseInt(a.split('-')[1]) - parseInt(b.split('-')[1]));
// 1. shared engine for the referee
fs.mkdirSync(path.join(root, 'functions/engine'), { recursive: true });
for (const f of ['normalize.js', 'match.js', 'tiers.js', 'packs.js']) fs.copyFileSync(path.join(root, 'public/js/engine', f), path.join(root, 'functions/engine', f));
fs.writeFileSync(path.join(root, 'functions/engine/mlp.js'), fs.readFileSync(path.join(root, 'tools/mlp.mjs'), 'utf8').replace('../public/js/engine/packs.js', './packs.js'));
// 2. question files for the website
if (only !== 'functions' && (!fs.existsSync(stamp) || fs.readFileSync(stamp, 'utf8') !== sig)) {
  fs.rmSync(data, { recursive: true, force: true }); const stats = JSON.parse(fs.readFileSync(path.join(lib, 'stats.json'))), count = {};
  for (const m of ['solo', 'daily']) { fs.mkdirSync(path.join(data, m), { recursive: true }); count[m] = 0; for (const f of parts(m)) { const a = openArchive(path.join(lib, f)); for (const id of a.ids) { fs.writeFileSync(path.join(data, m, id.slice(1) + '.bin'), bytes(a, id)); count[m]++; } a.close(); } }
  fs.copyFileSync(path.join(lib, 'words.bin'), path.join(data, 'words.bin'));
  fs.writeFileSync(path.join(data, 'manifest.json'), JSON.stringify({ version: 1, built: stats.built, dailyStart: stats.dailyStart, solo: count.solo, daily: count.daily, arena: parts('arena').reduce((s, f) => { const a = openArchive(path.join(lib, f)); a.close(); return s + a.count; }, 0), total: stats.total, rota: { solo: rota.solo } }));
  
  fs.writeFileSync(stamp, sig); console.log('Questions unpacked:', count);
}
// 3. multiplayer questions stay on the server
if (only !== 'hosting') { const d = path.join(root, 'functions/data'); fs.mkdirSync(d, { recursive: true }); for (const f of fs.readdirSync(d)) if (/^arena.*\.mlp$/.test(f)) fs.unlinkSync(path.join(d, f)); for (const f of parts('arena')) { if (!fixes) { fs.copyFileSync(path.join(lib, f), path.join(d, f)); continue; } const a = openArchive(path.join(lib, f)); writeArchive(path.join(d, f), a.ids.map(id => ({ id, data: Buffer.from(bytes(a, id)) }))); a.close(); } fs.copyFileSync(path.join(lib, 'words.bin'), path.join(d, 'words.bin')); fs.writeFileSync(path.join(d, 'rota.json'), JSON.stringify(rota.arena || {})); }
// 4. database rules carry the shop prices
if (fs.existsSync(path.join(root, 'tools/make-rules.mjs'))) await import('./make-rules.mjs');
console.log('Build ready.');
