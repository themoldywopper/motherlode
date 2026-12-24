export const $ = (s, r = document) => r.querySelector(s);
export const $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
export function el(html) { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; }
/** Capital first letter for answers stored all in small letters. */
export const nice = s => s && s === s.toLowerCase() ? s[0].toUpperCase() + s.slice(1) : s;
export const wait = ms => new Promise(r => setTimeout(r, ms));
export const fmt = n => Math.round(n).toLocaleString('en-US');
export const metres = n => fmt(n) + ' m';
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
/** Animates a number inside a node. */
export function countUp(node, from, to, ms, f = fmt, onStep) {
  return new Promise(done => { const t0 = performance.now(); let last = -1; const step = t => { const k = clamp((t - t0) / ms), e = 1 - Math.pow(1 - k, 3), v = Math.round(from + (to - from) * e); if (v !== last) { node.textContent = f(v); last = v; onStep && onStep(k); } k < 1 ? requestAnimationFrame(step) : done(); }; requestAnimationFrame(step); setTimeout(() => { node.textContent = f(to); done(); }, ms + 250); });
}
/** Pixel icons, drawn for this game: # is filled, o is the lighter part. */
const P = {
  coin: '...#####...|..#ooooo#..|.#ooo#ooo#.|#oooo#oooo#|#oooo#oooo#|#oooo#oooo#|#oooo#oooo#|#oooo#oooo#|.#ooo#ooo#.|..#ooooo#..|...#####...',
  sound: '....#......|...##...#..|.####.#..#.|.####..#.#.|.####..#.#.|.####..#.#.|.####.#..#.|...##...#..|....#......',
  mute: '....#......|...##......|.####.#...#|.####..#.#.|.####...#..|.####..#.#.|.####.#...#|...##......|....#......',
  gear: '....###....|.##.###.##.|.#########.|..###.###..|####...####|###.....###|####...####|..###.###..|.#########.|.##.###.##.|....###....',
  back: '.....##....|....##.....|...##......|..##.......|.##########|.##########|..##.......|...##......|....##.....|.....##....',
  close: '##.......##|###.....###|.###...###.|..###.###..|...#####...|....###....|...#####...|..###.###..|.###...###.|###.....###|##.......##',
  pick: '..######...|.##....###.|........##.|.......####|......##.##|.....##..##|....##....#|...##.....#|..##.......|.##........|##.........',
  share: '.....#.....|....###....|...#####...|..#..#..#..|.....#.....|.....#.....|##...#...##|##.......##|##.......##|###########|###########',
  lock: '...#####...|..##...##..|..##...##..|..##...##..|.#########.|.#########.|.####.####.|.####.####.|.#########.|.#########.',
  user: '...#####...|...#####...|...#####...|...#####...|....###....|..#######..|.#########.|.#########.|.#########.',
  users: '..###......|..###..###.|..###..###.|...#...###.|.#####..#..|.#####.####|.#####.####|.#####.####|.#####.####',
  shop: '.#########.|.#.#.#.#.#.|###########|#.##.#.##.#|.#.......#.|.#.###.###.|.#.#.#.###.|.#.#.#...#.|.#.#.#...#.|.#########.',
  stats: '........##.|........##.|........##.|....##..##.|....##..##.|##..##..##.|##..##..##.|##..##..##.|##..##..##.|###########',
  help: '...#####...|..##...##..|..##...##..|.......##..|.....###...|....##.....|....##.....|...........|....##.....|....##.....',
  sun: '.....#.....|.#...#...#.|..#.....#..|....###....|...#####...|##.#####.##|...#####...|....###....|..#.....#..|.#...#...#.|.....#.....',
  copy: '#######....|#.....#....|#.....#....|#...#######|#...#.....#|#...#.....#|#####.....#|....#.....#|....#.....#|....#######',
  bot: '.....#.....|.....#.....|.#########.|.#.......#.|##.#...#.##|##.#...#.##|.#.......#.|.#..###..#.|.#.......#.|.#########.',
  flag: '##.........|#########..|#########..|########...|#######....|########...|#########..|##.........|##.........|##.........',
  check: '..........#|.........##|........##.|#......##..|##....##...|.##..##....|..####.....|...##......',
  crown: '#....#....#|##..###..##|###########|###########|###########|.#########.|...........|.#########.',
};
const drawn = {}, path = (rows, ch) => rows.map((r, y) => { let d = ''; for (let x = 0; x < r.length;) { if (r[x] !== ch) { x++; continue; } let e = x; while (r[e] === ch) e++; d += `M${x} ${y}h${e - x}v1h${x - e}z`; x = e; } return d; }).join('');
export const icon = (n, c = '') => { if (!drawn[n]) { const rows = (P[n] || '').split('|'), h = rows.length, top = (11 - h) / 2 | 0, all = Array(top).fill('').concat(rows); drawn[n] = `<path fill="${n === 'coin' ? '#a87812' : 'currentColor'}" d="${path(all, '#')}"/>${n === 'coin' ? `<path fill="#f2c230" d="${path(all, 'o')}"/>` : ''}`; } return `<svg class="i ${c}" viewBox="0 0 11 11" shape-rendering="crispEdges" aria-hidden="true">${drawn[n]}</svg>`; };
let sheetDepth = 0;
/** Opens a panel above everything. Returns {el, close, closed}. */
export function sheet(html, { cls = '', onClose, label = '' } = {}) {
  const root = el(`<div class="veil"><section class="sheet ${cls}" role="dialog" aria-modal="true" aria-label="${esc(label)}"><button class="x" data-x aria-label="Close">${icon('close')}</button>${html}</section></div>`), prev = document.activeElement; let done; const closed = new Promise(r => done = r);
  const close = v => { if (root.dataset.gone) return; root.dataset.gone = 1; sheetDepth--; root.classList.add('out'); setTimeout(() => root.remove(), 220); onClose && onClose(v); done(v); prev && prev.focus && prev.focus({ preventScroll: true }); };
  root.addEventListener('click', e => { if (e.target === root || e.target.closest('[data-x]')) close(); }); root.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); close(); } if (e.key === 'Tab') { const f = $$('button,input,a[href],select', root).filter(n => !n.disabled && n.offsetParent); if (!f.length) return; const i = f.indexOf(document.activeElement); if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); } else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); } } });
  $('#sheets').append(root); sheetDepth++; requestAnimationFrame(() => root.classList.add('in')); const f = $('[autofocus]', root) || $('.sheet', root); f.tabIndex = f.tabIndex < 0 && f.matches('section') ? -1 : f.tabIndex; f.focus({ preventScroll: true });
  return { el: root, close, closed };
}
export function toast(msg, kind = '') { const t = el(`<div class="toast ${kind}">${esc(msg)}</div>`); $('#toasts').append(t); while ($('#toasts').children.length > 3) $('#toasts').firstChild.remove(); setTimeout(() => t.classList.add('out'), 3200); setTimeout(() => t.remove(), 3600); }
export function ask({ title, text, yes = 'Yes', no = 'Cancel', danger }) { return new Promise(res => { let v = false; const s = sheet(`<h2>${esc(title)}</h2><p>${esc(text)}</p><div class="row"><button class="btn ghost" data-x>${esc(no)}</button><button class="btn ${danger ? 'danger' : ''}" data-yes autofocus>${esc(yes)}</button></div>`, { cls: 'small', label: title, onClose: () => res(v) }); $('[data-yes]', s.el).onclick = () => { v = true; s.close(); }; }); }
