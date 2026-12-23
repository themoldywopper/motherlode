// The end of a solo dig: depth, finds, coins and the spoiler-free share card.
import { $, el, esc, icon, fmt, countUp, toast, wait } from './dom.js';
import { player } from '../state.js';
import { sound } from '../audio/audio.js';
import { tierInfo, layerAt, shareText } from '../engine/tiers.js';
export async function share(text) {
  try { if (navigator.share && matchMedia('(pointer:coarse)').matches) { await navigator.share({ text }); return; } } catch (e) { if (e.name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(text); toast('Copied. Paste it anywhere.'); } catch { const t = document.createElement('textarea'); t.value = text; document.body.append(t); t.select(); const ok = document.execCommand && document.execCommand('copy'); t.remove(); toast(ok ? 'Copied. Paste it anywhere.' : 'Copying is blocked in this browser.'); }
}
export const findRow = (f, i) => { const T = tierInfo(f.tier); return `<li class="find" style="--c:${T.color}"><span class="fn">${i + 1}</span><div><small>${esc(f.p)}</small><b>${f.tier < 0 ? (f.typed ? `<s>${esc(f.typed)}</s>` : 'No answer') : esc(f.answer)}</b>${f.rare && f.rare.length ? `<span class="hint">${f.tier === 5 ? 'Also rare' : 'Rare ones'}: ${esc(f.rare.join(', '))}</span>` : ''}</div><div class="fr"><strong>${f.metres ? '+' + fmt(f.metres) + ' m' : '0 m'}</strong><em>${T.short}</em></div></li>`; };
export function resultsScreen(app, s) {
  const best = Math.max(...s.finds.map(f => f.tier)), wasBest = player.profile.stats.best, isBest = s.depth > 0 && s.depth >= wasBest && player.profile.stats.digs > 1, L = layerAt(s.depth);
  const root = el(`<div class="screen results"><div class="panel tall">
    <p class="eyebrow">${s.mode === 'daily' ? 'Daily dig #' + s.day : 'Dig complete'}</p><h1 class="total"><span data-total>0</span><small> m</small></h1><p class="reached">You reached <b>${L.name}</b>${isBest ? '<span class="tag gold">New best</span>' : ''}</p>
    <div class="strip" aria-hidden="true">${s.tiers.map(t => `<i style="--c:${tierInfo(t).color}" class="t${t}"></i>`).join('')}</div>
    <div class="earn">${icon('coin')}<b data-coins>+0</b><span>coins</span></div>${s.saved === false ? `<p class="note bad">${esc((s.error && s.error.message) || 'This dig could not be saved to your account.')}</p>` : ''}
    <div class="row main"><button class="btn" data-share>${icon('share')}Share</button>${s.mode === 'solo' ? '<button class="btn ghost" data-again>Dig again</button>' : '<button class="btn ghost" data-solo>Keep digging</button>'}</div>
    <ol class="finds">${s.finds.map(findRow).join('')}</ol><div data-board></div>
    ${player.guest ? '<button class="link wide" data-login>Create a free account to keep your coins on every device</button>' : ''}<button class="btn ghost wide" data-home>Back to the surface</button></div></div>`);
  $('[data-share]', root).onclick = () => { sound.play('tap'); share(shareText({ mode: s.mode, day: s.day, depth: s.depth, tiers: s.tiers, url: location.origin + location.pathname.replace(/index\.html$/, '') })); };
  const again = $('[data-again]', root) || $('[data-solo]', root); again.onclick = () => app.go('dig', { mode: 'solo' }); $('[data-home]', root).onclick = () => app.go('home'); const l = $('[data-login]', root); if (l) l.onclick = () => app.go('login', { tab: 'up' });
  (async () => { await wait(250); await countUp($('[data-total]', root), 0, s.depth, 1100, fmt, k => sound.play('count', { k })); sound.play(best >= 3 ? 'win' : 'coin'); await countUp($('[data-coins]', root), 0, s.coins, 700, v => '+' + v); sound.play('coin'); if (s.mode === 'daily') board(); })();
  async function board() { const b = player.backend; if (!b || b.mode === 'offline' || !player.cloud) return; try { const top = await b.board.daily(s.day); if (!top.length) return; $('[data-board]', root).innerHTML = `<h3>Deepest today</h3><ol class="board">${top.slice(0, 10).map((r, i) => `<li class="${r.uid === player.user.uid ? 'me' : ''}"><span>${i + 1}</span><b>${esc(r.name)}</b><em>${fmt(r.depth)} m</em></li>`).join('')}</ol>`; } catch (e) { console.warn(e); } }
  return { el: root, destroy() {} };
}
