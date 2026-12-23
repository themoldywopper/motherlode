// Reads every published question back out of the archives.
import fs from 'node:fs'; import path from 'node:path'; import { openArchive } from '../mlp.mjs';
export function archives(dir, name) { return fs.readdirSync(dir).filter(f => new RegExp(`^${name}-\\d+\\.mlp$`).test(f)).sort((a, b) => parseInt(a.split('-')[1]) - parseInt(b.split('-')[1])).map(f => path.join(dir, f)); }
export function* published(dir = 'library', modes = ['solo', 'daily', 'arena']) { for (const mode of modes) for (const f of archives(dir, mode)) { const a = openArchive(f); for (const id of a.ids) { const p = a.get(id); for (const q of p.q) yield { mode, pack: id, q }; } a.close(); } }
export function* reserve(dir = 'library') { for (const f of archives(dir, 'reserve')) { const a = openArchive(f); for (const id of a.ids) yield { id, ...a.get(id) }; a.close(); } }
