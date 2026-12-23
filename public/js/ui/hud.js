// The digging interface: depth gauge, timer, prompt plate, answer box and the reveal read-out. Used by solo and multiplayer.
import { $, el, esc, icon, fmt, clamp } from './dom.js';
import { TIERS, LAYERS, layerAt, MAX_DEPTH, tierInfo, ROUNDS } from '../engine/tiers.js';
import { sound } from '../audio/audio.js';
const CAT = { places: 'Places', people: 'People', sport: 'Sport', film: 'Film & TV', music: 'Music', books: 'Books', games: 'Games', food: 'Food & drink', nature: 'Nature', science: 'Science', body: 'Body & medicine', words: 'Words', everyday: 'Everyday', history: 'History', brands: 'Brands & tech', culture: 'Culture' };
const yOf = d => Math.pow(clamp(d / MAX_DEPTH), 0.62) * 100; // gauge gives the shallow layers more room
export class Hud {
  constructor(world, { onSubmit, onSkip, onQuit, onReport, race = false } = {}) {
    this.world = world; this.cb = { onSubmit, onSkip, onQuit, onReport }; this.from = 0; this.rivals = new Map();
    this.el = el(`<div class="hud ${race ? 'race' : ''}">
      <header class="hud-top"><button class="round-btn" data-quit aria-label="Leave this dig">${icon('back')}</button>
        <div class="depth" aria-live="off"><b data-depth>0 m</b><span data-layer>Surface</span></div>
        <div class="timer" role="timer" aria-label="Seconds left"><b data-sec>25</b></div></header>
      <ol class="pips" aria-label="Finds so far">${Array.from({ length: ROUNDS }, () => '<li></li>').join('')}</ol>
      <div class="gauge" aria-hidden="true"><div class="gauge-in">${LAYERS.map((l, i) => { const a = yOf(l.at), b = yOf(LAYERS[i + 1] ? LAYERS[i + 1].at : MAX_DEPTH); return `<i class="gl gl${i}" style="top:${a}%;height:${b - a}%"></i>`; }).join('')}<div data-marks></div><div class="gm me" data-me><span></span></div></div></div>
      <div class="gain" data-gain hidden><small data-gt></small><b data-gm></b><em data-ga></em></div>
      <div class="extra" data-extra></div>
      <section class="plate" data-plate hidden><div class="clock" aria-hidden="true"><i data-bar></i></div><div class="plate-head"><span data-count></span><span class="cat" data-cat></span></div><h2 data-prompt tabindex="-1"></h2>
        <form data-form autocomplete="off"><label class="sr" for="answer">Your answer</label><input id="answer" name="answer" type="text" maxlength="80" enterkeyhint="go" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="Type one answer"><button class="btn dig" type="submit" aria-label="Dig with this answer">${icon('pick')}<span>Dig</span></button></form>
        <div class="msg" data-msg role="status" aria-live="polite"></div></section></div>`);
    const q = s => $(`[data-${s}]`, this.el); this.n = { depth: q('depth'), layer: q('layer'), sec: q('sec'), plate: q('plate'), count: q('count'), cat: q('cat'), prompt: q('prompt'), form: q('form'), msg: q('msg'), gain: q('gain'), gt: q('gt'), gm: q('gm'), ga: q('ga'), me: q('me'), marks: q('marks'), extra: q('extra'), input: $('#answer', this.el), bar: q('bar'), timer: $('.timer', this.el), pips: [...this.el.querySelectorAll('.pips li')] };
    this.n.form.addEventListener('submit', e => { e.preventDefault(); if (this.locked) return; const v = this.n.input.value.trim(); if (!v) { this.shake(); return; } this.cb.onSubmit && this.cb.onSubmit(v); });
    this.n.input.addEventListener('input', () => { sound.play('type'); if (this.n.msg.dataset.k !== 'hold') this.say(''); });
    this.n.msg.addEventListener('click', e => { if (e.target.closest('[data-report]')) this.cb.onReport && this.cb.onReport(); if (e.target.closest('[data-skip]')) this.cb.onSkip && this.cb.onSkip(); });
    q('quit').onclick = () => this.cb.onQuit && this.cb.onQuit();
    const frame = () => { if (this.dead) return; this.raf = requestAnimationFrame(frame); this.tick(); }; this.raf = requestAnimationFrame(frame);
  }
  destroy() { this.dead = true; cancelAnimationFrame(this.raf); this.el.remove(); }
  tick() { // follow the world's real digging depth
    const d = Math.max(0, this.world.depth || 0); if (d !== this.shown) { this.shown = d; this.n.depth.textContent = fmt(d) + ' m'; const L = d < 1 ? 'Surface' : layerAt(d).name; if (L !== this.layer) { this.layer = L; this.n.layer.textContent = L; } this.n.me.style.top = yOf(d) + '%'; sound.setDepth(d); if (this.climbing) this.climb(d); }
  }
  /** While drilling, the read-out climbs through the tiers until the digger stops. */
  climb(d) { const g = Math.max(0, d - this.from); this.n.gm.textContent = '+' + fmt(g) + ' m'; let t = -1; for (const T of TIERS) if (g >= T.lo * 0.98) t = T.id; if (t !== this.cT) { this.cT = t; const T = tierInfo(t); this.n.gain.style.setProperty('--c', t < 0 ? '#f3f0ea' : T.color); this.n.gt.textContent = t < 0 ? 'Digging' : T.name; if (t > 0) { sound.play('count', { k: t / 5 }); this.n.gain.classList.remove('bump'); void this.n.gain.offsetWidth; this.n.gain.classList.add('bump'); } } }
  prompt({ round, text, cat, sub }) {
    const n = this.n; this.locked = false; n.plate.hidden = false; n.plate.classList.remove('gone', 'in'); void n.plate.offsetWidth; n.plate.classList.add('in'); n.count.textContent = `Prompt ${round + 1} of ${ROUNDS}`; n.cat.textContent = sub || CAT[cat] || ''; n.cat.dataset.cat = cat || ''; n.prompt.textContent = text; n.prompt.classList.toggle('long', text.length > 46); n.input.value = ''; n.input.readOnly = false; n.form.classList.remove('off'); this.say(''); this.hideGain(); n.pips.forEach((p, i) => p.classList.toggle('now', i === round)); sound.play('prompt');
    n.input.focus({ preventScroll: true });
  }
  /** Called straight from a tap so phones open the keyboard with the next prompt. */
  warm() { const n = this.n; n.plate.hidden = false; n.plate.classList.remove('gone'); n.input.readOnly = false; n.input.value = ''; n.input.focus({ preventScroll: true }); }
  timer(ms, total = 25000) {
    const s = Math.max(0, ms / 1000), n = this.n, sec = Math.ceil(s - 0.001); n.bar.style.transform = `scaleX(${clamp(ms / total)})`; if (sec !== this.sec) { this.sec = sec; n.sec.textContent = sec; if (sec <= 10 && sec > 0 && !this.locked) sound.play(sec <= 5 ? 'tock' : 'tick'); }
    n.timer.classList.toggle('warn', s <= 10); this.el.classList.toggle('urgent', s <= 5.05 && s > 0 && !this.locked); this.world.setTension && this.world.setTension(this.locked ? 0 : clamp((10 - s) / 10));
  }
  clearTimer() { this.el.classList.remove('urgent'); this.n.timer.classList.remove('warn'); this.world.setTension && this.world.setTension(0); }
  say(kind, html = '') { this.n.msg.className = 'msg ' + (kind || ''); this.n.msg.innerHTML = kind ? html : this.cb.onSkip ? '<button type="button" class="link" data-skip>Skip this one</button>' : ''; }
  no(text) { this.shake(); sound.play('wrong'); this.say('bad', `<span>“${esc(text)}” isn’t in our library. Try another.</span><button type="button" class="link" data-report>This should count</button>`); this.n.input.select(); }
  near() { this.shake(); sound.play('near'); this.say('warn', '<span>So close! Check the spelling.</span>'); this.n.input.select(); }
  shake() { this.n.form.classList.remove('shake'); void this.n.form.offsetWidth; this.n.form.classList.add('shake'); }
  busy(b) { this.n.form.classList.toggle('off', b); this.n.input.readOnly = b; }
  /** Freezes the box once an answer is accepted. */
  lock(answer, note) { this.locked = true; this.clearTimer(); this.n.input.value = answer || this.n.input.value; this.n.form.classList.add('off'); this.n.input.readOnly = true; this.say(note ? 'ok hold' : '', note ? `<span>${esc(note)}</span>` : ''); if (!note) this.n.msg.innerHTML = ''; }
  hidePlate() { this.n.plate.classList.add('gone'); this.n.input.readOnly = false; this.n.input.blur(); setTimeout(() => { if (this.n.plate.classList.contains('gone')) this.n.plate.hidden = true; }, 260); }
  startGain(from) { this.from = from; this.cT = null; this.climbing = true; this.n.gain.hidden = false; this.n.gain.className = 'gain run'; this.n.ga.textContent = ''; this.climb(from); }
  /** Final read-out for this find. */
  landed(tier, metres, answer, sub) { this.climbing = false; const T = tierInfo(tier), n = this.n; n.gain.hidden = false; n.gain.style.setProperty('--c', T.color); n.gt.textContent = T.name; n.gm.textContent = metres > 0 ? '+' + fmt(metres) + ' m' : '0 m'; n.ga.textContent = answer || ''; n.gain.className = 'gain hit t' + tier; if (sub) n.ga.insertAdjacentHTML('beforeend', `<span>${esc(sub)}</span>`); }
  hideGain() { this.climbing = false; this.n.gain.hidden = true; }
  pip(i, tier) { const p = this.n.pips[i]; if (!p) return; p.className = 'done t' + tier; p.style.setProperty('--c', tierInfo(tier).color); p.title = tierInfo(tier).name; }
  /** Other players on the depth gauge. */
  setRivals(list) { this.n.marks.innerHTML = ''; this.rivals.clear(); for (const r of list) { const m = el(`<div class="gm" style="--c:${r.color}"><span></span><em>${esc(r.name.slice(0, 2))}</em></div>`); this.n.marks.append(m); this.rivals.set(r.id, m); } }
  rivalTo(id, d) { const m = this.rivals.get(id); if (m) m.style.top = yOf(d) + '%'; }
}
