// Loads question packs and the real-word filter in the browser.
import { scramble } from './packs.js';
import { WordFilter } from './match.js';
const base = new URL('../../data/', import.meta.url);
let manifest = null, words = null; const packs = new Map();
async function get(path, type) {
  let err; for (let i = 0; i < 3; i++) { try { const r = await fetch(new URL(path, base)); if (r.ok) return type === 'json' ? r.json() : new Uint8Array(await r.arrayBuffer()); err = new Error('HTTP ' + r.status); if (r.status === 404) break; } catch (e) { err = e; } await new Promise(s => setTimeout(s, 400 * (i + 1))); }
  err.code = 'load-failed'; throw err;
}
export async function inflate(bytes) { const s = new Blob([scramble(bytes)]).stream().pipeThrough(new DecompressionStream('deflate-raw')); return JSON.parse(await new Response(s).text()); }
export const loadManifest = () => manifest ||= get('manifest.json', 'json').catch(e => { manifest = null; throw e; });
export const loadWords = () => words ||= get('words.bin').then(b => new WordFilter(b)).catch(() => { words = null; return null; });
/** id like "s12" (solo) or "d3" (daily). */
export function loadPack(id) {
  if (!packs.has(id)) { packs.set(id, get(`${id[0] === 'd' ? 'daily' : 'solo'}/${id.slice(1)}.bin`).then(inflate).catch(e => { packs.delete(id); throw e; })); if (packs.size > 6) packs.delete(packs.keys().next().value); }
  return packs.get(id);
}
