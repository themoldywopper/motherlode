// The multiplayer questions. They live only on the server; files are opened once and packs are decoded one at a time.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { openArchive } from '../engine/mlp.js'; import { WordFilter } from '../engine/match.js';

const defaultDir = path.join(path.dirname(fileURLToPath(import.meta.url)), '../data');
export function openLibrary(dir = process.env.MOTHERLODE_DATA || defaultDir) {
  const files = fs.existsSync(dir) ? fs.readdirSync(dir).filter(f => /^arena-\d+\.mlp$/.test(f)).sort((a, b) => parseInt(a.slice(6)) - parseInt(b.slice(6))) : [];
  const archives = files.map(f => openArchive(path.join(dir, f))), ids = archives.flatMap(a => a.ids), home = new Map(), cache = new Map();
  for (const a of archives) for (const id of a.ids) home.set(id, a);
  const wordsFile = path.join(dir, 'words.bin');
  const realWords = fs.existsSync(wordsFile) ? new WordFilter(new Uint8Array(fs.readFileSync(wordsFile))) : null;
  return {
    ids, realWords, fresh: archives.length > 2 ? archives[archives.length - 1].ids.slice(0, 70) : [], // the first digs of the latest additions
    pack(id) {
      let p = cache.get(id); if (p) { cache.delete(id); cache.set(id, p); return p; }
      const a = home.get(id); if (!a) return null; p = a.get(id); cache.set(id, p); if (cache.size > 40) cache.delete(cache.keys().next().value); return p;
    },
  };
}
