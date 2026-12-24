// Pack files: 7 questions each, compressed and scrambled so answers cannot simply be read in the network tab.
const KEY = [77, 48, 116, 104, 51, 114, 108, 111, 100, 51, 33, 91, 7, 201, 154, 63, 18, 240, 99, 171, 5, 137];
export function scramble(bytes) { const out = new Uint8Array(bytes.length); for (let i = 0; i < bytes.length; i++) out[i] = bytes[i] ^ KEY[i % KEY.length] ^ ((i * 31) & 255); return out; }
/** Day number of the daily dig for a local calendar date; day 1 is manifest.dailyStart. */
export function dayNumber(date, start) {
  const [y, m, d] = start.split('-').map(Number), a = Date.UTC(y, m - 1, d), b = Date.UTC(date.getFullYear(), date.getMonth(), date.getDate());
  return Math.round((b - a) / 864e5) + 1;
}
/** Which packs may be picked, and in what order. rota = {first: [from, to], off: [[from, to], …], from: {pack: [older packs]}}:
 *  the everyday digs in `first` come before all others; packs in `off` are retired (their best questions moved into new digs);
 *  a new dig is skipped for anyone who has already had one of the older digs its questions came from. */
function open(prefix, i, seenSets, rota) {
  if (rota && rota.off && rota.off.some(r => i >= r[0] && i <= r[1])) return false; const id = prefix + i, old = rota && rota.from && rota.from[id];
  for (const s of seenSets) if (s.has(id) || (old && old.some(n => s.has(prefix + n)))) return false; return true;
}
/** Picks a pack nobody in `seenSets` has had, among the first `window` unseen ones. Returns null when none is left. */
export function pickUnseen(prefix, count, seenSets, random = Math.random, window = 24, rota = null) {
  const look = (a, b) => { const free = []; for (let i = a; i <= b && free.length < window; i++) if (open(prefix, i, seenSets, rota)) free.push(prefix + i); return free; };
  let free = rota && rota.first ? look(rota.first[0], Math.min(count, rota.first[1])) : []; if (!free.length) free = look(1, count);
  return free.length ? free[Math.floor(random() * free.length)] : null;
}
export function countUnseen(prefix, count, seen, rota = null) { let n = 0; for (let i = 1; i <= count; i++) if (open(prefix, i, [seen], rota)) n++; return n; }
