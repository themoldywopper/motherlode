// MOTHERLODE shop catalogue. PURE DATA: no DOM, safe to import in Node and in Cloud Functions.
// Every item: {id, type, name, price (coins), blurb}. The database rules are generated from these prices.
const make = (type, rows) => Object.freeze(rows.map(([id, name, price, blurb, extra]) => Object.freeze({ id, type, name, price, blurb, ...(extra || {}) })));
export const TYPES = Object.freeze(['digger', 'skin', 'trail', 'reveal']);

export const DIGGERS = make('digger', [
  ['d_mole', 'Mole', 0, 'Terrible eyesight. Excellent instincts.'],
  ['d_worm', 'Worm', 250, 'Management material. No spine.'],
  ['d_cat', 'Cat', 300, 'Buried something here once. Wants it back.'],
  ['d_mushroom', 'Mushroom', 500, 'Grows on you.'],
  ['d_penguin', 'Penguin', 650, 'Took a wrong turn at the ice and kept going.'],
  ['d_dwarf', 'Dwarf', 950, 'The beard is load-bearing.'],
  ['d_robot', 'Robot', 1100, 'Runs on curiosity and two small batteries.'],
  ['d_tooth', 'Tooth', 1400, 'Finally on the right end of the drill.'],
  ['d_golem', 'Golem', 2200, 'Punches rocks. Visits family. Same thing.'],
  ['d_ghost', 'Ghost', 3000, 'Clocked in in 1887. Nobody told him to stop.'],
  ['d_ufo', 'Saucer', 4000, 'Came in peace. Stayed for the minerals.'],
  ['d_dragon', 'Dragon', 5200, 'Too small to guard treasure. Big enough to find it.'],
  ['d_piggy', 'Piggy bank', 6000, 'Old money. Dug most of it up personally.'],
]);

// pal: b body, s shade, l light, a accent, m metal
export const SKINS = make('skin', [
  ['s_classic', 'Original', 0, 'Every digger in its own colours.', { pal: null }],
  ['s_rust', 'Rust', 150, 'Not dirty. Seasoned.', { pal: { b: '#a9583a', s: '#7d3e28', l: '#e0a77c', a: '#6f8f8a', m: '#b98a6a' } }],
  ['s_candy', 'Candy', 250, 'Do not lick the digger.', { pal: { b: '#f08db8', s: '#c9628f', l: '#ffe9f2', a: '#6fdcd0', m: '#ffe08a' } }],
  ['s_midnight', 'Midnight', 300, 'For diggers who peak after dark.', { pal: { b: '#3b4680', s: '#262e59', l: '#8a97d6', a: '#a99bff', m: '#8fa0d0' } }],
  ['s_jade', 'Jade', 400, 'Cool, green and slightly smug.', { pal: { b: '#2fa37c', s: '#1d7356', l: '#bdf0d2', a: '#f2c14e', m: '#d8e8d0' } }],
  ['s_bumble', 'Bumblebee', 550, 'Stings only on Mondays.', { pal: { b: '#f5c02c', s: '#c4931a', l: '#fff0b8', a: '#2b2433', m: '#d9d4c4' } }],
  ['s_frost', 'Frost', 750, 'Leave it outside overnight.', { pal: { b: '#8fcdf0', s: '#5fa0c9', l: '#f2fbff', a: '#4a7fd6', m: '#e6f4ff' } }],
  ['s_porcelain', 'Porcelain', 1100, 'Only for special occasions and cave-ins.', { pal: { b: '#eef3f7', s: '#c3cedb', l: '#ffffff', a: '#2f55b8', m: '#dbe4f0' } }],
  ['s_magma', 'Magma', 2000, 'Technically a floor. Technically lava.', { pal: { b: '#4a2a2a', s: '#2e181a', l: '#ff8a3a', a: '#ffd95a', m: '#7a5a52' } }],
  ['s_gilded', 'Gold', 3500, 'Subtlety was never on the table.', { pal: { b: '#f2b632', s: '#c08318', l: '#ffe79a', a: '#d2372f', m: '#ffd766' } }],
]);

// c: colours, up: drifts upwards
export const TRAILS = make('trail', [
  ['t_dust', 'Dust', 0, 'A classic for a reason. The reason is dirt.', { c: ['#c9a27a', '#a07c58'] }],
  ['t_snow', 'Snow', 150, 'It should not be snowing down here.', { c: ['#ffffff', '#dcefff'] }],
  ['t_leaves', 'Leaves', 300, 'You rake it. We are busy.', { c: ['#d98236', '#c4552d', '#e6b04a'] }],
  ['t_embers', 'Embers', 450, 'Everything behind you is lightly toasted.', { c: ['#ff7a3c', '#ffc04a'] }],
  ['t_bubbles', 'Bubbles', 700, 'Someone packed the soap.', { c: ['#9fe0ff', '#d6f4ff'] }],
  ['t_coins', 'Loose change', 1100, 'You will want to go back for those.', { c: ['#f2c230', '#ffe58a'] }],
  ['t_gems', 'Loose gems', 2100, 'Losing them is the whole point.', { c: ['#6fe0c0', '#a58be8', '#f0708a'] }],
  ['t_rainbow', 'Rainbow', 2800, 'The other end of the rainbow.', { c: ['#f0605f', '#f2a43c', '#f2d64a', '#6cc070', '#5aa9e6', '#a07be0'] }],
]);

// shape: how the blocks fly when a find is revealed
export const REVEALS = make('reveal', [
  ['r_spark', 'Burst', 0, 'Short, bright and to the point.', { shape: 'burst' }],
  ['r_confetti', 'Confetti', 300, 'Somebody else is sweeping up.', { shape: 'rain', c: ['#f0708a', '#f2c230', '#6cc070', '#5aa9e6', '#a58be8'] }],
  ['r_geyser', 'Geyser', 600, 'Erupts whenever it feels like it.', { shape: 'fountain', c: ['#bfe9ff', '#7fcdf5', '#ffffff'] }],
  ['r_vortex', 'Vortex', 1200, 'What goes around goes down.', { shape: 'spiral' }],
  ['r_stars', 'Falling stars', 1900, 'Make a wish. Then duck.', { shape: 'rain', c: ['#fff2b0', '#ffffff', '#f2c230'], star: true }],
  ['r_magma', 'Magma fountain', 2700, 'The planet would like a word.', { shape: 'fountain', c: ['#ff6a2a', '#ffc04a', '#d83a1e'] }],
  ['r_phoenix', 'Phoenix', 4600, 'Reborn with every rare answer.', { shape: 'wings', c: ['#ff9a2e', '#ffd447', '#f0605f'] }],
]);

export const DEFAULTS = Object.freeze({ digger: 'd_mole', skin: 's_classic', trail: 't_dust', reveal: 'r_spark' });
export const ALL_ITEMS = Object.freeze([...DIGGERS, ...SKINS, ...TRAILS, ...REVEALS]);
export const ITEMS = Object.freeze(Object.fromEntries(ALL_ITEMS.map(i => [i.id, i])));
/** Returns a loadout in which every slot holds a real item of the right type (falls back to the free defaults). */
export function cleanLoadout(l) { const out = {}; for (const type of TYPES) { const it = l && ITEMS[l[type]]; out[type] = it && it.type === type ? it.id : DEFAULTS[type]; } return out; }
