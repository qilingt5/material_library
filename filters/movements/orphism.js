import { clamp, parseColor, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, over, at3, tone, crispen, retone, blurBuf, withLuma, lerp3, lumaAt, backdrop, canvasWeave, relief, light, hash } from '../artkit.js';

export const name = 'orphism';
export const description = 'Orphism (Robert and Sonia Delaunay, Kupka): overlapping colour discs, their rings broken into quarter arcs of contrasting spectrum hues that carry the light and dark of the picture.';
export const defaults = { discs: 9, rings: 1, legibility: 0.55, vivid: 1, seed: 50 };

const WHEEL = ['#e4332b', '#f2762a', '#f8b62d', '#f4e04a', '#8cc152', '#2f9a5f', '#2aa3b8', '#2a62b8', '#3a3a94', '#7d3a92', '#c93b7a', '#f4a6b4'].map(parseColor);

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), rand = rng(o.seed), bg = backdrop(img), t = crispen(tone(img, { median: 0.52 }), w, h, short / 8, 0.8), src = retone(img, t.map((v) => 0.1 + v * 0.74), 1.4), near = blurBuf(src, w, h, short / 420), far = blurBuf(src, w, h, short / 48), b = newBuf(w, h), discs = [{ x: bg.cx * w, y: bg.cy * h, r: short * 0.44, a: 0.3 }];
  for (let k = 1; k < o.discs; k++) { const a = k * 2.4 + rand(), d = short * (0.34 + rand() * 0.42); discs.push({ x: clamp(bg.cx * w + Math.cos(a) * d * (w / short), 0, w), y: clamp(bg.cy * h + Math.sin(a) * d * (h / short), 0, h), r: short * (0.2 + rand() * 0.2), a: rand() * 1.6 }); }
  const rw = short * 0.042 / o.rings;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x; let dk = -1, r = 0; for (let k = 0; k < discs.length; k++) { const d = Math.hypot(x - discs[k].x, y - discs[k].y); if (d < discs[k].r) { dk = k; r = d; break; } }
    if (dk < 0) { let m = 1e9; for (let k = 0; k < discs.length; k++) { const d = Math.hypot(x - discs[k].x, y - discs[k].y) - discs[k].r; if (d < m) { m = d; dk = k; r = d + discs[k].r; } } }
    const D = discs[dk], ring = Math.floor(r / rw), fr = r / rw - ring, a = Math.atan2(y - D.y, x - D.x) + D.a + Math.floor(ring / 3) * 0.32, parts = 4, q = Math.floor((a / (2 * Math.PI) + 2) * parts), fa = (a / (2 * Math.PI) + 2) * parts - q;
    // hue marches round the wheel; opposite quarters take the complement
    const hue = WHEEL[(ring * 5 + (q % 4) * 3 + dk * 2) % 12], cell = at3(far, i), fine = at3(near, i), l = lumaAt(near, i) * 0.84 + lumaAt(far, i) * 0.16; let c = withLuma(hue, clamp(l + (hash(ring, q, dk) - 0.5) * 30, 14, 226)); c = lerp3(c, lerp3(cell, fine, 0.6), 0.22 + 0.36 * o.legibility); c = lerp3(c, withLuma(hue, l), 0.25 * o.vivid);
    const shade = 1 + (fr - 0.5) * 0.12 + (fa - 0.5) * 0.08; over(b, i, c.map((v) => v * shade), 1); const e = Math.min(Math.min(fr, 1 - fr) * rw, Math.min(fa, 1 - fa) * r * 1.57); if (e < 1.1) over(b, i, [250, 244, 230], (1 - e / 1.1) * 0.22);
  }
  light(b, relief(canvasWeave(w, h, Math.max(2, short / 270)), w, h, { depth: 0.4 }), 12);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
