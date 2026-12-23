// Small moving pictures of shop items.
import { ITEMS, cleanLoadout } from './catalog.js'; import { sprite, gem, W, H } from './sprites.js'; import { Bits, burst } from '../world/bits.js';
const live = new Set(); let raf = 0, last = 0;
const seen = typeof IntersectionObserver === 'undefined' ? null : new IntersectionObserver(es => { for (const e of es) for (const p of live) if (p.canvas === e.target) p.shown = e.isIntersecting; });
function loop(now) { raf = live.size ? requestAnimationFrame(loop) : 0; if (now - last < 48) return; const dt = Math.min(0.1, (now - last) / 1000); last = now; for (const p of live) if (p.shown) p.draw(dt); }
class Preview {
  constructor(canvas, o) { this.canvas = canvas; this.type = o.type; this.item = ITEMS[o.id]; this.look = { ...cleanLoadout(o.loadout), [o.type]: o.id }; this.shown = true; this.t = Math.random() * 2; this.bits = new Bits(160); this.next = 0.2; this.draw(0); }
  draw(dt) {
    const c = this.canvas, g = c.getContext('2d'), n = this.type === 'reveal' || this.type === 'trail' ? 40 : 28, k = c.width / n; this.t += dt; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height); g.imageSmoothingEnabled = false; g.setTransform(k, 0, 0, k, 0, 0);
    const still = document.body.classList.contains('reduced');
    if (this.type === 'reveal') {
      this.next -= dt; if (this.next <= 0) { this.next = 2; burst(this.bits, this.item, 20, 22, '#a58be8', 26, 0.45); } g.drawImage(gem('#a58be8'), 16, 17);
    } else {
      const y = this.type === 'trail' ? 14 : 4, hop = still ? 0 : Math.round(Math.sin(this.t * 3) * 0.6);
      if (this.type === 'trail' && Math.random() < 0.6) { const C = this.item.c; this.bits.add({ x: 12 + Math.random() * 16, y: 14, vx: (Math.random() - 0.5) * 4, vy: -9 - Math.random() * 8, g: 0, life: 1.1, s: 1 + (Math.random() < 0.4), c: C[Math.floor(Math.random() * C.length)] }); }
      if (this.type === 'trail') { this.bits.step(dt); this.bits.draw(g); }
      g.drawImage(sprite(this.look.digger, this.look.skin, still ? 0 : Math.floor(this.t * 6) % 2, this.t % 3.2 > 3.05), n / 2 - 8, y + hop, W, H); if (this.type === 'trail') return;
    }
    this.bits.step(dt); this.bits.draw(g);
  }
}
/** Shows an animated preview of a catalogue item on a canvas. Returns {stop()}. */
export function mountPreview(canvas, opts) { const p = new Preview(canvas, opts); live.add(p); if (seen) seen.observe(canvas); if (!raf) { last = performance.now(); raf = requestAnimationFrame(loop); } return { stop() { live.delete(p); if (seen) seen.unobserve(canvas); } }; }
