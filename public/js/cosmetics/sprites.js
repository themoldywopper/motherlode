// Pixel art, drawn for this game. Each digger is the left half of a 16 × 14 picture; the right half is its mirror image.
// Letters: b body, s shade, l light, a accent, m metal, e eye, w white, p nose, . empty
import { ITEMS, DEFAULTS } from './catalog.js';
const ART = {
  d_mole: ['b:#7d6470 s:#5c4854 l:#b89aa0 a:#e09a4a m:#e8dccb', '........|.....bbb|....bbbb|...bbbbb|...bbebb|...bbbbb|...blllp|...bblll|.mmbbbbb|.mmbaaaa|...bblll|...bblll|...sbbbb|....ss..'],
  d_worm: ['b:#e58a98 s:#c46a7b l:#f7c0c6 a:#f2c230 m:#c9c4bb', '....aaaa|...aaaaa|...aaaaa|..aaaaaa|....bbbb|....bebb|....bebb|....bbbb|....bbpp|....bbbb|....ssss|....bbbb|....ssss|....bbbb'],
  d_cat: ['b:#e59a4a s:#bb7430 l:#fbe6c8 a:#5aa9e6 m:#c9c4bb', '...b....|...bb...|...bbbbb|...bbbbs|...bbebb|...bbbbb|...blllp|...bblll|....aaaa|...bbbbb|..bbblll|..bbblll|...bbbbb|....ss..'],
  d_mushroom: ['b:#d3504a s:#a83a36 l:#f4e6d2 a:#f4e6d2 m:#c9c4bb', '....bbbb|..bbbbbb|.bbaabbb|.bbaabbb|bbbbbbba|bbbbbbba|sslllsss|...lllll|...lelll|...lllll|...llllp|...lllll|...lllll|....ll..'],
  d_penguin: ['b:#3d4a63 s:#2b3549 l:#f4f1ea a:#f2a43c m:#c9c4bb', '........|....bbbb|...bbbbb|...bblbb|...bllll|...belll|...bllla|...bblla|..bbblll|..bbllll|..bbllll|..b.blll|....bbbb|....aa..'],
  d_dwarf: ['b:#5b7fa8 s:#42607f l:#e8b48c a:#c9682f m:#c9ced4', '....mmmm|...mmmmm|..mmmmmm|...lllll|...llell|...llllp|...aaaaa|...aaaaa|..baaaaa|..bbaaaa|..bbbaaa|..lbbbaa|...bbbbb|....ss..'],
  d_robot: ['b:#5fa9b5 s:#417f8a l:#d9f1f2 a:#f0605f m:#c2c8cc', '.......a|.......m|...mmmmm|...mbbbb|...mbwbb|...mbebb|...mbbbb|...mmmmm|......mm|..bbbbbb|.mbblllb|.mbblalb|..bbbbbb|...ss...'],
  d_tooth: ['b:#f6f1e4 s:#d5cbb6 l:#ffffff a:#5aa9e6 m:#c9ced4', '........|...bbb..|..bbbbbb|..lbbbbb|..lbbbbb|..bbbebb|..bbbbbb|..bbbbbp|..bbbbbb|..aaaaaa|...bbbbb|...bbbb.|...bbs..|...ss...'],
  d_golem: ['b:#8f93a0 s:#6b6f7c l:#b6bac5 a:#a58be8 m:#c9ced4', '........|...bbbbb|...lbbbb|...babbb|...bbbbb|...sssss|.lbbbbbb|.bbsbbab|.bb.bbaa|.bb.bbba|.ss.bbbb|....bbbb|....bb..|....ss..'],
  d_ghost: ['b:#c9ede4 s:#96cfc3 l:#f2fffb a:#c9ede4 m:#c9ced4', '........|....bbbb|...lbbbb|..lbbbbb|..bbbebb|..bbbebb|..bbbbbb|..bbbbbe|..bbbbbb|..bbbbbb|..bbbbbb|..sbbbbb|..ss.bbs|..s...ss'],
  d_ufo: ['b:#8a93a6 s:#666e80 l:#bfe9ff a:#9fe070 m:#c9ced4', '........|......ll|....llll|....llaa|....laea|....laaa|..bbbbbb|.bbbbbbb|bbabbabb|.sssssss|..mmmmmm|....mmmm|........|........'],
  d_dragon: ['b:#4aa876 s:#33805a l:#d8efb4 a:#f2a43c m:#c9c4bb', '..a.....|...a....|...bbbbb|...bbbbb|...bbebb|...bbbbb|...bllll|...bbllp|a..bbbbb|aa.bblll|.aabblll|..abblll|...bbbbb|....ss..'],
  d_piggy: ['b:#f0a0b2 s:#cc7a8e l:#f9ccd6 a:#f2c230 m:#c9c4bb', '..s....a|..bb...a|..bbbbbb|..bbbbbb|..bbebbb|..bbbbbb|..bbbppp|..bbbpep|..bbbppp|..bbbbbb|..bbllll|..bbllll|...bbbbb|....ss..'],
};
const FIXED = { e: '#231f1d', w: '#ffffff', p: '#d8707f' }, cache = new Map();
export const W = 16, H = 20; // sprite size with the drill, in art pixels
const parse = s => Object.fromEntries(s.split(' ').map(x => x.split(':')));
export function colours(digger, skin) { const base = parse((ART[digger] || ART[DEFAULTS.digger])[0]), it = ITEMS[skin]; return { ...FIXED, ...base, ...((it && it.pal) || {}) }; }
/** A small canvas holding one frame of a digger: 1 canvas pixel = 1 art pixel. blink closes the eyes; turn moves the drill. */
export function sprite(digger, skin, turn = 0, blink = false) {
  if (!ART[digger]) digger = DEFAULTS.digger; const key = digger + '|' + skin + '|' + turn + (blink ? 'b' : ''); let c = cache.get(key); if (c) return c;
  c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'), P = colours(digger, skin), rows = ART[digger][1].split('|');
  rows.forEach((r, y) => { for (let x = 0; x < 8; x++) { let k = r[x]; if (k === '.') continue; if (k === 'e' && blink) k = 's'; g.fillStyle = P[k] || P.b; g.fillRect(x, y, 1, 1); g.fillRect(15 - x, y, 1, 1); } });
  for (let y = 0; y < 6; y++) { const half = [4, 4, 3, 3, 2, 1][y]; for (let x = -half; x < half; x++) { g.fillStyle = ((x + y * 2 + turn * 2) % 4 + 4) % 4 < 2 ? P.m : '#6e6a68'; g.fillRect(8 + x, 14 + y, 1, 1); } }
  cache.set(key, c); return c;
}
/** A gem in any colour: 9 × 8 art pixels. */
export function gem(color, big = false) {
  const key = 'gem' + color + big; let c = cache.get(key); if (c) return c; const rows = big ? ['...hhhhhh...', '..hhccccch..', '.hhcccccccd.', 'hhcccccccccd', 'hccccccccccd', '.hccccccccd.', '..hccccccd..', '...hccccd...', '....hccd....', '.....hd.....'] : ['..hhhh...', '.hcccch..', 'hccccccd.', 'hccccccd.', '.hccccd..', '..hccd...', '...hd....'];
  c = document.createElement('canvas'); c.width = rows[0].length; c.height = rows.length; const g = c.getContext('2d'), m = { c: color, h: '#ffffff', d: 'rgba(0,0,0,.35)' };
  rows.forEach((r, y) => { for (let x = 0; x < r.length; x++) if (m[r[x]]) { if (r[x] === 'd' || r[x] === 'h') { g.fillStyle = color; g.fillRect(x, y, 1, 1); } g.fillStyle = m[r[x]]; g.globalAlpha = r[x] === 'h' ? 0.6 : 1; g.fillRect(x, y, 1, 1); g.globalAlpha = 1; } }); cache.set(key, c); return c;
}

/** Big pictures for the six finds (and the dry hole), left half mirrored, drawn for this game. */
const FIND = [
  ['b:#a9805b d:#7f5c3f h:#c9a27a g:#83c064 G:#5c9643', '.....g..|....ggg.|....gggG|......gG|.......G|....hhhG|..hhbbbb|.hbbbdbb|.bbbbbbb|hbbdbbbb|bbbbbbdb|bdbbbbbb|bbbbdbbb|.ddddddd'],
  ['b:#e09a4a d:#a9682a h:#ffd99a w:#ffffff', '........|....hhhh|...hwwbb|..hwwbbb|..hwbbbb|.hbbbbbb|.hbbbbdd|hbbbbddb|hbbbbbbb|bbbdbbbb|bbddbbbb|.bddddbb|..dddddd|....dddd'],
  ['b:#c9d3da d:#7f8c96 h:#ffffff m:#a9b6bf', '........|....hhhh|...hbbbb|...hbbbb|..mmmmmm|..dddddd|........|.hhhhhhh|hbbbbbbb|hbbbbbbb|mmmmmmmm|mmmmmmmm|dddddddd|........'],
  ['k:#5a5468 l:#8d86a0 b:#a58be8 d:#7a5fc4 h:#efe6ff w:#ffffff', '....kkkk|..kkkkkk|.kkkllll|.kklbbbb|kklbbdbh|kklbdbhh|kklbbbhw|kklbdhww|kklbbbhw|kklbdbhh|.klbbdbh|.kklbbbb|..kkllll|....kkkk'],
  ['b:#f0708a d:#b83e5c h:#ffd0d8 o:#ffb03a y:#ffe58a', '....hhhh|..hhbbbb|.hbbbboo|hbbbbooy|hbbbooyy|hbbboyyy|.hbbooyy|.dbbbooy|..dbbboo|...dbbbo|....dbbb|.....dbb|......db|.......d'],
  ['y:#f2c230 h:#fff2b0 o:#c98a16 w:#ffffff r:#f0708a', '.......y|.y.....y|..y...yh|...y..yh|.....yyh|y...yyhw|.yy.yhhw|...yyhww|..yyyhhw|yyyyyyhr|...ooyyr|..oooooy|.y..oooo|y.....oo'],
  ['k:#3a3431 d:#241f1d l:#6b6561', '........|........|........|....llll|..llllll|.llkkkkk|.lkkdddd|lkkddddd|lkkddddd|.kkddddd|.kkkdddd|...kkkkk|........|........'],
];
export function findIcon(t) {
  const key = 'find' + t; let c = cache.get(key); if (c) return c; const [pal, art] = FIND[t < 0 ? 6 : t], P = parse(pal), rows = art.split('|'); c = document.createElement('canvas'); c.width = 16; c.height = rows.length; const g = c.getContext('2d');
  rows.forEach((r, y) => { for (let x = 0; x < 8; x++) if (P[r[x]]) { g.fillStyle = P[r[x]]; g.fillRect(x, y, 1, 1); g.fillRect(15 - x, y, 1, 1); } }); cache.set(key, c); return c;
}
