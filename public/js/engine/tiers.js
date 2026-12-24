// Rarity tiers, depth and coins. Shared by the website and the referee.
export const TIERS = [
  { id: 0, name: 'Topsoil', short: 'Topsoil', color: '#A9805B', lo: 15, hi: 45, coins: 4, emoji: '🟫', line: 'Everyone digs here' },
  { id: 1, name: 'Pay Dirt', short: 'Pay Dirt', color: '#E09A4A', lo: 80, hi: 150, coins: 8, emoji: '🟧', line: 'Something shiny' },
  { id: 2, name: 'Silver Seam', short: 'Silver', color: '#C9D3DA', lo: 200, hi: 320, coins: 16, emoji: '⬜', line: 'A proper find' },
  { id: 3, name: 'Geode', short: 'Geode', color: '#A58BE8', lo: 420, hi: 600, coins: 30, emoji: '🟪', line: 'Cracked it open' },
  { id: 4, name: 'Fire Opal', short: 'Fire Opal', color: '#F0708A', lo: 750, hi: 950, coins: 50, emoji: '🟥', line: 'Hardly anyone finds this' },
  { id: 5, name: 'Motherlode', short: 'Motherlode', color: '#F2C230', lo: 1200, hi: 1200, coins: 90, emoji: '🌟', line: 'The legend is real' },
];
/** What the game says about a find. Picked at random. */
export const LINES = [
  ['Everyone digs here.', 'The worms have heard that one.', 'Safe. Very safe.', 'First thing anyone would say.'],
  ['Something shiny. Slightly shiny.', 'Worth washing off.', 'A bit deeper than most people bother.'],
  ['A proper find.', 'Now you’re digging.', 'Most people walked right past it.'],
  ['Cracked it open. Beautiful.', 'Where did that come from?', 'Your brain has a basement.'],
  ['Hardly anyone finds this.', 'Somebody frame that answer.', 'The rocks are impressed.'],
  ['The legend is real.', 'They’ll name a mine after you.', 'Drop the pick. Walk away.'],
];
export const DRY_LINES = ['Nothing but gravel this time.', 'The drill hit a stubborn rock.', 'Shake it off. Dig on.'];
/** How rare an answer is, in words. rank 1 = the first thing people think of. */
export const rarity = (rank, of) => rank <= 1 ? 'the most obvious answer' : rank === of ? 'the rarest one there is' : `${(rank - 1).toLocaleString('en-US')} ${rank === 2 ? 'answer is' : 'answers are'} more obvious`;
/** True when a find only just missed the next tier. */
export const almost = (tier, metres) => { const T = TIERS[tier]; return !!T && tier < 5 && metres < T.hi && metres >= T.hi - (T.hi - T.lo) * 0.14; };
export const DRY = { id: -1, name: 'Dry hole', short: 'Dry hole', color: '#a39a90', emoji: '⬛', line: 'Nothing this time' };
export const tierInfo = t => TIERS[t] || DRY;
// Answers are stored from most to least commonly thought of. log(rank)/log(count) gives an even feel for short and long lists.
const CUTS = [0, 0.24, 0.45, 0.63, 0.8, 0.955, 1];
export function tierOf(index, count) {
  if (count < 2 || index <= 0) return 0;
  const x = Math.log(index + 1) / Math.log(count); let t = 0; while (t < 5 && x >= CUTS[t + 1]) t++; return t;
}
export function metresOf(index, count) {
  const t = tierOf(index, count), T = TIERS[t]; if (T.lo === T.hi) return T.lo;
  const x = count < 2 ? 0 : Math.log(index + 1) / Math.log(count), f = Math.max(0, Math.min(1, (x - CUTS[t]) / (CUTS[t + 1] - CUTS[t])));
  return Math.round(T.lo + f * (T.hi - T.lo));
}
export const LAYERS = [
  { at: 0, name: 'Soil' }, { at: 150, name: 'Clay' }, { at: 500, name: 'Bedrock' }, { at: 1200, name: 'Fossil Beds' },
  { at: 2100, name: 'Echo Caves' }, { at: 3300, name: 'Crystal Halls' }, { at: 5000, name: 'Magma Sea' }, { at: 7000, name: 'The Heart' },
];
export const layerAt = d => { let r = LAYERS[0]; for (const l of LAYERS) if (d >= l.at) r = l; return r; };
export const ROUNDS = 7, SECONDS = 25, MAX_DEPTH = 8400;
export const MODES = {
  '1v1': { id: '1v1', name: 'Duel', teams: ['A', 'B'], size: 1, players: 2 },
  '2v2': { id: '2v2', name: 'Pairs', teams: ['A', 'B'], size: 2, players: 4 },
  '3v3': { id: '3v3', name: 'Crews', teams: ['A', 'B'], size: 3, players: 6 },
  '1v1v1': { id: '1v1v1', name: 'Three-way', teams: ['A', 'B', 'C'], size: 1, players: 3 },
};
/** Coins for one dig: up to 700. */
export function coinsForDig(tiers, mode) {
  let c = 0, found = 0; for (const t of tiers) if (t >= 0) { c += TIERS[t].coins; found++; }
  if (found === ROUNDS) c += 20; if (mode === 'daily') c += 50; return Math.min(700, c);
}
export function shareText({ mode, day, depth, tiers, url, result }) {
  const head = mode === 'daily' ? `MOTHERLODE Daily #${day}` : mode === 'solo' ? 'MOTHERLODE' : `MOTHERLODE ${mode}${result ? ' · ' + result : ''}`;
  return `${head}\n⛏️ ${depth.toLocaleString('en-US')} m · ${layerAt(depth).name}\n${tiers.map(t => tierInfo(t).emoji).join('')}${url ? '\n' + url : ''}`;
}
