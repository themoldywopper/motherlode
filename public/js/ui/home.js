// Home, how to play and settings.
import { $, el, esc, icon, fmt, sheet } from './dom.js';
import { player, settings, saveSettings } from '../state.js';
import { sound } from '../audio/audio.js';
import { TIERS, layerAt, tierInfo, shareText } from '../engine/tiers.js';
import { dailyInfo, activeDig } from './dig.js';
import { share } from './results.js';
export function topBar(app, { back } = {}) {
  const p = player.profile, bar = el(`<header class="top">${back ? `<button class="round-btn" data-back aria-label="Back">${icon('back')}</button>` : `<button class="chip who" data-who aria-label="${player.signedIn ? 'Your profile' : 'Sign in or sign up'}">${icon('user')}<b>${esc(player.signedIn ? p.name : 'Sign in')}</b></button>`}<div class="grow"></div><button class="chip coins" data-shop aria-label="${p.coins} coins. Open the shop">${icon('coin')}<b data-coins>${fmt(p.coins)}</b></button><button class="round-btn" data-mute aria-label="${settings.sound ? 'Mute sound' : 'Turn sound on'}" aria-pressed="${!settings.sound}">${icon(settings.sound ? 'sound' : 'mute')}</button><button class="round-btn" data-set aria-label="Settings">${icon('gear')}</button></header>`);
  const w = $('[data-who]', bar); if (w) w.onclick = () => app.go(player.signedIn ? 'profile' : 'login'); const b = $('[data-back]', bar); if (b) b.onclick = () => { sound.play('close'); back === true ? app.go('home') : back(); };
  $('[data-shop]', bar).onclick = () => app.go('shop'); $('[data-set]', bar).onclick = () => settingsSheet(app); const m = $('[data-mute]', bar); m.onclick = () => { settings.sound = !settings.sound; saveSettings(); sound.setMuted(!settings.sound); m.innerHTML = icon(settings.sound ? 'sound' : 'mute'); m.setAttribute('aria-label', settings.sound ? 'Mute sound' : 'Turn sound on'); m.setAttribute('aria-pressed', !settings.sound); sound.play('tap'); };
  bar.off = player.on(pl => { const c = $('[data-coins]', bar); if (c) c.textContent = fmt(pl.profile.coins); if (w) $('b', w).textContent = pl.signedIn ? pl.profile.name : 'Sign in'; }); return bar;
}
export function homeScreen(app) {
  app.world.setMode('menu'); app.world.reset(0); sound.setDepth(0);
  const root = el(`<div class="screen home"><div class="brand"><h1 class="logo">Motherlode</h1><p>The rarer your answer, the deeper you dig.</p></div><nav class="menu" aria-label="Play">
    <div data-resume></div>
    <button class="btn big" data-daily>${icon('sun')}<span><b>Daily dig</b><small data-dsub>Loading today’s prompts…</small></span></button>
    <button class="btn big ghost" data-dig>${icon('pick')}<span><b>Endless</b><small>New prompts every time</small></span></button><button class="btn big ghost" data-race>${icon('users')}<span><b>Race</b><small>Live, 1v1 up to 3v3</small></span></button>
    <div class="row three"><button class="tile" data-shop2>${icon('shop')}Shop</button><button class="tile" data-stats>${icon('stats')}Stats</button><button class="tile" data-help>${icon('help')}How to play</button></div></nav></div>`), bar = topBar(app); root.prepend(bar);
  const go = (sel, f) => { $(sel, root).onclick = () => { sound.play('open'); f(); }; }; go('[data-dig]', () => app.go('dig', { mode: 'solo' })); go('[data-race]', () => app.go('race')); go('[data-shop2]', () => app.go('shop')); go('[data-stats]', () => app.go('profile')); go('[data-help]', () => helpSheet());
  const a = activeDig(); if (a) { const b = el(`<button class="btn big">${icon('back', 'flip')}<span><b>Carry on digging</b><small>${a.mode === 'daily' ? 'Daily dig' : 'Endless dig'} · prompt ${a.round + 1} of 7 · ${fmt(a.depth)} m</small></span></button>`); b.onclick = () => { sound.play('open'); app.go('dig', { mode: a.mode, resume: a }); }; $('[data-resume]', root).append(b); }
  let t, day; const d = $('[data-daily]', root), sub = $('[data-dsub]', root);
  const countdown = () => { const n = new Date(), m = new Date(n.getFullYear(), n.getMonth(), n.getDate() + 1) - n, h = Math.floor(m / 36e5), mi = Math.floor(m / 6e4) % 60; return `${h}h ${String(mi).padStart(2, '0')}m`; };
  const draw = async () => { try { day = await dailyInfo(); } catch { sub.textContent = 'Couldn’t load. Tap to retry.'; d.onclick = draw; return; }
    if (day.early) { sub.textContent = 'The first daily dig opens soon'; d.disabled = true; } else if (!day.open) { sub.textContent = 'New daily digs are on their way'; d.disabled = true; }
    else if (day.done) { const r = day.result; const set = () => sub.textContent = `${r ? fmt(r.depth) + ' m today' : 'Done for today'} · next in ${countdown()}`; set(); t = setInterval(set, 3e4); d.classList.add('done'); d.onclick = () => { if (r) dailyDone(day.day, r, countdown()); }; }
    else { const st = player.profile.stats, run = st.lastDaily === day.day - 1 ? st.streak : 0; sub.textContent = run > 1 ? `#${day.day} · keep your ${run}-day streak going` : `#${day.day} · same 7 prompts for everyone`; d.onclick = () => { sound.play('open'); app.go('dig', { mode: 'daily' }); }; } };
  draw(); const off = player.on(() => { if (day && day.done !== player.seen.has('d' + day.day)) draw(); });
  return { el: root, destroy() { clearInterval(t); bar.off(); off(); } };
}
function dailyDone(day, r, next) { const s = sheet(`<h2>Daily dig #${day}</h2><p class="big-n">${fmt(r.depth)} m</p><p>You reached <b>${layerAt(r.depth).name}</b>. The next one opens in ${next}.</p><div class="strip big">${r.tiers.map(t => `<i style="--c:${tierInfo(t).color}" class="t${t}"></i>`).join('')}</div><div class="row"><button class="btn" data-share>${icon('share')}Share</button></div>`, { cls: 'small', label: 'Daily result' }); $('[data-share]', s.el).onclick = () => share(shareText({ mode: 'daily', day, depth: r.depth, tiers: r.tiers, url: location.origin + location.pathname })); }
export function helpSheet() {
  sound.play('open'); sheet(`<h2>How to play</h2><ol class="how"><li><b>Read the prompt.</b> “Name a fruit.” You have 25 seconds.</li><li><b>Type one answer.</b> Any correct answer counts. If you misspell it or type only part of it, we’ll suggest what you meant: dig again to say yes. Wrong guesses are free, so keep trying until the clock runs out.</li><li><b>Go for rare.</b> The fewer people who would think of it, the deeper your digger goes.</li><li><b>Seven prompts make one dig.</b> Your finds add up to your depth.</li></ol><h3>The six finds</h3><ul class="ladder">${TIERS.map(t => `<li style="--c:${t.color}"><i class="t${t.id}"></i><b>${t.name}</b><span>${t.line}</span><em>${t.lo === t.hi ? fmt(t.lo) : t.lo + '–' + t.hi} m</em></li>`).join('')}</ul><p class="note">You never get the same prompt twice, in any mode. If a correct answer is refused, press “This should count” and it goes to a person to check.</p>`, { label: 'How to play' });
}
export function settingsSheet(app) {
  sound.play('open'); const s = sheet(`<h2>Settings</h2><div class="opts">${[['sound', 'Sound effects', 'Drills, cracks and bells'], ['music', 'Cave music', 'Changes as you go deeper'], ['reduced', 'Reduce motion', 'No shaking or flashes'], ['low', 'Battery saver', 'Fewer particles, simpler picture']].map(([k, a, b]) => `<label class="opt"><span><b>${a}</b><small>${b}</small></span><input type="checkbox" role="switch" data-k="${k}" ${(k === 'low' ? settings.quality === 'low' : settings[k]) ? 'checked' : ''}></label>`).join('')}</div><p class="note"><a href="credits.html" target="_blank" rel="noopener">Credits and open data licences</a></p>`, { cls: 'small', label: 'Settings' });
  s.el.addEventListener('change', e => { const k = e.target.dataset.k, v = e.target.checked; if (!k) return; if (k === 'low') settings.quality = v ? 'low' : 'high'; else settings[k] = v; saveSettings(); app.applySettings(); sound.play('tap'); });
}
