// Starts the game: settings, the underground world, accounts and screen changes.
import { $, el, toast, sheet, clamp } from './ui/dom.js';
import { player, settings } from './state.js';
import { sound } from './audio/audio.js';
import { World } from './world/world.js';
import { loadManifest } from './engine/library.js';
import { homeScreen } from './ui/home.js';
import { digScreen } from './ui/dig.js';
import { resultsScreen } from './ui/results.js';
import { shopScreen } from './ui/shop.js';
import { loginScreen, profileScreen } from './ui/account.js';
import { raceScreen, roomScreen, queueScreen } from './ui/race.js';
import { matchScreen, matchEndScreen } from './ui/match.js';
import { createBackend } from './net/backend.js';

const screens = { home: homeScreen, dig: digScreen, results: resultsScreen, shop: shopScreen, login: loginScreen, profile: profileScreen, race: raceScreen, room: roomScreen, queue: queueScreen, match: matchScreen, matchEnd: matchEndScreen };
const app = window.motherlode = {
  world: null, current: null, name: '',
  go(name, params = {}) {
    const make = screens[name]; if (!make) return; const old = this.current; if (old) { try { old.destroy(); } catch (e) { console.error(e); } old.el.remove(); }
    this.name = name; document.body.dataset.screen = name; document.body.dataset.sky = this.world.sky; let s; try { s = make(this, params); } catch (e) { console.error(e); if (name !== 'home') { toast('Something went wrong. Back to the start.', 'bad'); return this.go('home'); } throw e; }
    this.current = s; $('#ui').replaceChildren(s.el);
  },
  applyLoadout() { this.world.setLoadout({ ...player.profile.equip }); },
  applySettings() { document.body.classList.toggle('reduced', settings.reduced); this.world.setReducedMotion(settings.reduced); this.world.setQuality(settings.quality); sound.setMuted(!settings.sound); sound.setMusic(settings.music); },
};
// Keep the prompt above the on-screen keyboard. iPads and iPhones shrink innerHeight along with the visible area and also slide the page up,
// so the keyboard is measured against the full page height, remembered from before it opened.
// While a question is open on a touch screen the box stays in the space above the keyboard, open or not. Tapping it then never needs a slide.
let full = 0, fullW = 0, asking = false, kbSize = 0;
const typing = () => !!document.activeElement && document.activeElement.tagName === 'INPUT';
function fit() {
  const v = window.visualViewport, now = Math.max(window.innerHeight, document.documentElement.clientHeight), W = document.documentElement.clientWidth;
  full = typing() && W === fullW ? Math.max(full, now) : now; if (W !== fullW) kbSize = 0; fullW = W;
  const H = full; let h = v ? v.height * (v.scale || 1) : H, o = v ? Math.max(0, v.offsetTop) : 0, kb = typing() && h < H * 0.78;
  if (kb) kbSize = H - h; else if (asking) { kb = true; o = 0; h = H - (kbSize && kbSize < H * 0.7 ? kbSize : H * (W > H ? 0.57 : 0.52)); }
  const r = document.documentElement.style; r.setProperty('--vvh', (kb ? h : H) + 'px'); r.setProperty('--vvo', (kb ? o : 0) + 'px'); r.setProperty('--lift', (kb ? clamp(H * 0.38 - h * 0.33 - o, 0, H) : 0) + 'px'); document.body.classList.toggle('kb', kb);
  if ((window.scrollY || o) && (!kb || o)) window.scrollTo(0, 0); // undo the browser's own slide where it lets us
}
addEventListener('ml-asking', e => { asking = e.detail && matchMedia('(pointer:coarse)').matches; fit(); });
if (window.visualViewport) { visualViewport.addEventListener('resize', fit); visualViewport.addEventListener('scroll', fit); } addEventListener('resize', () => { fit(); app.world && app.world.resize(); }); document.addEventListener('focusin', () => setTimeout(fit, 60)); document.addEventListener('focusout', () => setTimeout(fit, 60));
for (const e of ['pointerdown', 'keydown', 'touchend']) addEventListener(e, () => sound.unlock(), { passive: true });
// little touches: taps knock chips loose, and Pip the lamp beetle follows your pointer
addEventListener('pointerdown', e => { if (app.world) app.world.puff(e.clientX, e.clientY, 5); }, { passive: true }); addEventListener('pointermove', e => { if (app.world && e.pointerType === 'mouse') app.world.lure(e.clientX, e.clientY); }, { passive: true }); document.addEventListener('pointerleave', () => app.world && app.world.lure(null));
addEventListener('error', e => console.error('Unexpected', e.message));

async function boot() {
  fit(); app.world = new World($('#world'), { reducedMotion: settings.reduced, quality: settings.quality }); app.applySettings(); app.world.setMode('menu'); app.applyLoadout(); app.world.start(); loadManifest().catch(() => {});
  const cfg = window.MOTHERLODE_CONFIG || {}; let backend; try { backend = await createBackend(cfg); } catch (e) { console.error('Backend unavailable', e); backend = { mode: 'offline', auth: {}, mp: { available: () => false } }; } app.backend = backend; player.attach(backend);
  await Promise.race([Promise.all([player.ready, document.fonts ? document.fonts.ready : 0]), new Promise(r => setTimeout(r, 2500))]);
  let eq = ''; player.on(p => { const k = JSON.stringify(p.profile.equip); if (k !== eq) { eq = k; app.applyLoadout(); } });
  const code = new URLSearchParams(location.search).get('room'); if (code) history.replaceState(null, '', location.pathname);
  app.go('home'); if (code) app.go('race', { join: code.toUpperCase().slice(0, 6) });
  else if (backend.mp && backend.mp.available && backend.mp.available()) { await player.ready; if (player.user) try { const id = await backend.mp.activeMatch(); if (id && app.name === 'home') { const s = sheet('<h2>Your match is still going</h2><p>You dropped out, but your team’s seat is open.</p><div class="row"><button class="btn ghost" data-x>Leave it</button><button class="btn" data-go autofocus>Rejoin</button></div>', { cls: 'small', label: 'Rejoin match', onClose: v => { if (!v) backend.mp.leaveMatch(id).catch(() => {}); } }); $('[data-go]', s.el).onclick = () => { s.close(true); app.go('match', { id }); }; } } catch (e) { console.warn(e); } }
}
boot().catch(e => { console.error(e); $('#ui').replaceChildren(el('<div class="boot"><h1 class="logo">MOTHERLODE</h1><p>The mine lift is stuck. Please reload the page.</p></div>')); });
