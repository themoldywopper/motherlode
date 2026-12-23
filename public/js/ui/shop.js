// The outfitter: diggers, skins, trails and reveal effects. Coins only, cosmetic only.
import { $, $$, el, esc, icon, fmt, sheet, toast } from './dom.js';
import { player } from '../state.js';
import { sound } from '../audio/audio.js';
import { DIGGERS, SKINS, TRAILS, REVEALS } from '../cosmetics/catalog.js';
import { mountPreview } from '../cosmetics/preview.js';
import { topBar } from './home.js';
const TABS = [['digger', 'Diggers', DIGGERS], ['skin', 'Paint', SKINS], ['trail', 'Trails', TRAILS], ['reveal', 'Reveals', REVEALS]], NOTE = { digger: 'For looks only. Nothing here changes your score.', skin: 'Paint works on every digger.', trail: 'Left behind you on the way down.', reveal: 'Plays when a find is revealed. Bigger for rarer finds.' };
export function shopScreen(app, { tab = 'digger' } = {}) {
  app.world.setMode('menu'); const root = el(`<div class="screen shop"><div class="panel tall"><h1>Shop</h1><div class="tabs" role="tablist">${TABS.map(([k, n]) => `<button role="tab" data-tab="${k}">${n}</button>`).join('')}</div><p class="note" data-note></p><div class="grid" data-grid></div></div></div>`), bar = topBar(app, { back: true }); root.prepend(bar); let previews = [], cur;
  const clear = () => { previews.forEach(p => p.stop && p.stop()); previews = []; };
  const label = it => { const own = player.owns(it.id), on = player.profile.equip[it.type] === it.id; return on ? `<span class="on">${icon('check')}Equipped</span>` : own ? '<span class="own">Owned</span>' : `<span class="price ${player.profile.coins < it.price ? 'poor' : ''}">${icon('coin')}${fmt(it.price)}</span>`; };
  function draw(k) {
    cur = k; clear(); $$('[data-tab]', root).forEach(b => b.setAttribute('aria-selected', b.dataset.tab === k)); $('[data-note]', root).textContent = NOTE[k]; const g = $('[data-grid]', root); g.innerHTML = '';
    for (const it of TABS.find(t => t[0] === k)[2]) { const c = el(`<button class="item" data-id="${it.id}"><canvas width="160" height="160" aria-hidden="true"></canvas><b>${esc(it.name)}</b><span data-l>${label(it)}</span></button>`); c.onclick = () => { sound.play('tap'); detail(it); }; g.append(c); previews.push(mountPreview($('canvas', c), { type: it.type, id: it.id, loadout: player.profile.equip })); }
    $('.panel', root).scrollTop = 0;
  }
  const refresh = () => $$('.item', root).forEach(n => { const it = TABS.find(t => t[0] === cur)[2].find(x => x.id === n.dataset.id); if (it) $('[data-l]', n).innerHTML = label(it); });
  function detail(it) {
    const s = sheet(`<canvas class="big-prev" width="320" height="320" aria-hidden="true"></canvas><h2>${esc(it.name)}</h2><p>${esc(it.blurb)}</p><div class="row" data-act></div>`, { cls: 'small item-sheet', label: it.name, onClose: () => pv.stop && pv.stop() }), pv = mountPreview($('.big-prev', s.el), { type: it.type, id: it.id, loadout: player.profile.equip }), act = $('[data-act]', s.el);
    const btn = () => { const own = player.owns(it.id), on = player.profile.equip[it.type] === it.id, short = it.price - player.profile.coins; act.innerHTML = on ? `<button class="btn ghost" disabled>${icon('check')}Equipped</button>` : own ? '<button class="btn" data-eq>Equip</button>' : short > 0 ? `<button class="btn ghost" disabled>${icon('coin')}${fmt(it.price)}</button><p class="note">You need ${fmt(short)} more coins. One dig earns about 60 to 250.</p>` : `<button class="btn" data-buy>${icon('coin')}Buy for ${fmt(it.price)}</button>`;
      const eq = $('[data-eq]', act), buy = $('[data-buy]', act); if (eq) eq.onclick = () => run(eq, async () => { await player.equip(it.type, it.id); sound.play('equip'); toast(`${it.name} equipped`); }); if (buy) buy.onclick = () => run(buy, async () => { await player.buy(it.id); sound.play('buy'); await player.equip(it.type, it.id); toast(`${it.name} is yours`, 'good'); }); };
    async function run(b, f) { b.disabled = true; try { await f(); app.applyLoadout(); } catch (e) { sound.play('wrong'); toast(e.message || 'That didn’t work. Try again.', 'bad'); } setTimeout(btn, 60); refresh(); } btn();
  }
  root.addEventListener('click', e => { const b = e.target.closest('[data-tab]'); if (b) { sound.play('tap'); draw(b.dataset.tab); } }); draw(tab); const off = player.on(refresh);
  return { el: root, destroy() { clear(); bar.off(); off(); } };
}
