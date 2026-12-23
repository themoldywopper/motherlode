// Library archive (.mlp): "MLP1" + uint32 index length + JSON index [[id,offset,length],…] + scrambled deflate members.
import fs from 'node:fs'; import zlib from 'node:zlib';
import { scramble } from '../public/js/engine/packs.js';
export const encodePack = pack => Buffer.from(scramble(zlib.deflateRawSync(Buffer.from(JSON.stringify(pack)), { level: 9 })));
export const decodePack = buf => JSON.parse(zlib.inflateRawSync(Buffer.from(scramble(buf))).toString('utf8'));
export function writeArchive(path, entries) { // entries: [{id, data:Buffer}]
  let off = 0; const index = entries.map(e => { const r = [e.id, off, e.data.length]; off += e.data.length; return r; });
  const head = Buffer.from(JSON.stringify(index)), len = Buffer.alloc(4); len.writeUInt32LE(head.length);
  const fd = fs.openSync(path, 'w'); fs.writeSync(fd, Buffer.concat([Buffer.from('MLP1'), len, head])); for (const e of entries) fs.writeSync(fd, e.data); fs.closeSync(fd);
}
export function openArchive(path) {
  const fd = fs.openSync(path, 'r'), h = Buffer.alloc(8); fs.readSync(fd, h, 0, 8, 0); if (h.toString('latin1', 0, 4) !== 'MLP1') throw new Error('Not a library file: ' + path);
  const n = h.readUInt32LE(4), ib = Buffer.alloc(n); fs.readSync(fd, ib, 0, n, 8); const index = JSON.parse(ib.toString('utf8')), at = new Map(index.map(r => [r[0], r])), base = 8 + n;
  const raw = id => { const r = at.get(id); if (!r) return null; const b = Buffer.alloc(r[2]); fs.readSync(fd, b, 0, r[2], base + r[1]); return b; };
  return { ids: index.map(r => r[0]), count: index.length, has: id => at.has(id), raw, get: id => { const b = raw(id); return b && decodePack(b); }, close: () => fs.closeSync(fd) };
}
export const readPack = (path, i) => { const a = openArchive(path); try { return a.get(typeof i === 'number' ? a.ids[i] : i); } finally { a.close(); } };
