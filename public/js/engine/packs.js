// Pack files: 7 questions each, compressed and scrambled so answers cannot simply be read in the network tab.
const KEY = [77, 48, 116, 104, 51, 114, 108, 111, 100, 51, 33, 91, 7, 201, 154, 63, 18, 240, 99, 171, 5, 137];
export function scramble(bytes) { const out = new Uint8Array(bytes.length); for (let i = 0; i < bytes.length; i++) out[i] = bytes[i] ^ KEY[i % KEY.length] ^ ((i * 31) & 255); return out; }
/** Day number of the daily dig for a local calendar date; day 1 is manifest.dailyStart. */
export function dayNumber(date, start) {
  const [y, m, d] = start.split('-').map(Number), a = Date.UTC(y, m - 1, d), b = Date.UTC(date.getFullYear(), date.getMonth(), date.getDate());
  return Math.round((b - a) / 864e5) + 1;
}
/** Picks a pack nobody in `seenSets` has had. Earlier packs are the most fun, so choose among the first unseen ones. Returns null when none is left. */
export function pickUnseen(prefix, count, seenSets, random = Math.random, window = 24) {
  const free = [];
  for (let i = 1; i <= count && free.length < window; i++) { const id = prefix + i; let ok = true; for (const s of seenSets) if (s.has(id)) { ok = false; break; } if (ok) free.push(id); }
  return free.length ? free[Math.floor(random() * free.length)] : null;
}
export function countUnseen(prefix, count, seen) { let n = 0; for (let i = 1; i <= count; i++) if (!seen.has(prefix + i)) n++; return n; }
