import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, retone, gauss, flatShapes, contours, flowField, backdrop, maskDistance, paperGrain, inkCoverage, foliage, sstep, lerp3, edgeDistance, relief, light } from '../artkit.js';

export const name = 'artNouveau';
export const description = 'Art Nouveau poster (Mucha, Grasset): muted lithographic flats, fine inner lines inside one heavy whiplash outline, a mosaic halo disc behind the subject and an arched ornamental frame.';
export const defaults = { outline: 1, halo: true, frame: true, simplify: 1, gold: 0.6, seed: 20 };

const TINTS = ['#4a3428', '#7d5a3e', '#a8835a', '#cfa877', '#ecd2a4', '#f8ebd0', '#c97b5a', '#e6b39a', '#7d8f72', '#b3bf98', '#6e8f98', '#abc4bf', '#9a7a92'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.6 }), src = retone(img, t.map((v) => 0.12 + v * 0.86), 1.15), pal = TINTS.map(parseColor), bg = backdrop(img), hasBg = bg.share > 0.1, g = gauss(bg.ground, w, h, short / 230), labels = flatShapes(src, w, h, TINTS, { radius: Math.max(1.3, short / 170) * o.simplify, pre: short / 210, boost: 1.25 }), flow = flowField(t, w, h, short / 60);
  const fine = contours(t, w, h, { sigma: short / 420, amount: 17, sharp: 4, along: flow.angle, smooth: short / 90, floor: 0.08 }), solid = g.map((v) => (v > 0.5 ? 1 : 0)), dOut = maskDistance(solid, w, h), dIn = maskDistance(solid.map((v) => 1 - v), w, h), cover = inkCoverage(w, h, o.seed, 0.13), grain = paperGrain(w, h, o.seed, 1.2), b = newBuf(w, h, [248, 236, 208]), hgt = new Float32Array(n), cx = bg.cx * w, cy = Math.max(short * 0.34, (bg.cy - 0.12) * h), R = short * 0.36, m = short * 0.052, vine = foliage(short * 0.17, o.seed, { stem: 1.2, leaf: 1.2 }), GOLD = [204, 160, 84], INK = [64, 40, 30];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x; let c = lerp3(pal[labels[i]], [255, 250, 232], sstep(0.72, 1, t[i]) * 0.3), gl = 0;
    if (hasBg && g[i] > 0.01) {
      let k = lerp3([232, 208, 162], [178, 190, 168], y / h);
      if (o.halo) {
        const dx = x - cx, dy = y - cy, r = Math.hypot(dx, dy) / R, a = Math.atan2(dy, dx) / (2 * Math.PI) + 0.5;
        if (r < 1.12) {
          if (r > 0.86) { const N = 32, f = a * N - Math.floor(a * N), s = (r - 0.86) / 0.26, tile = Math.hypot((f - 0.5) * 1.15, s - 0.5); k = tile < 0.25 ? pal[6] : tile < 0.37 ? pal[5] : Math.floor(a * N) % 2 ? pal[10] : pal[8]; if (f < 0.05 || f > 0.95 || Math.abs(tile - 0.37) < 0.03) k = INK; if (Math.abs(r - 0.875) < 0.013 || Math.abs(r - 1.105) < 0.013) { k = GOLD; gl = 1; } }
          else { const s = Math.floor(r * 13 + 0.35 * Math.cos(a * Math.PI * 2 * 16)); k = s % 2 ? [240, 220, 176] : [226, 194, 140]; }
        } else if (vine.at(x, y) === 2 || vine.at(x, y) === 1) k = lerp3(k, pal[8], 0.42); else if (vine.at(x, y) === 4) k = lerp3(k, pal[7], 0.7);
      }
      c = lerp3(c, k, g[i]);
    }
    over(b, i, c, cover[i]); over(b, i, INK, clamp(fine[i] * o.outline, 0, 0.85) * (1 - 0.9 * g[i] * (hasBg ? 1 : 0)));
    if (hasBg) { const lw = short * 0.0062 * o.outline * (1.05 + 0.5 * Math.sin(x / (short * 0.11) + y / (short * 0.07))); over(b, i, INK, (1 - sstep(lw * 0.8, lw * 1.25, Math.max(dOut[i], dIn[i]) - 0.5)) * 0.95); }
    if (o.frame) {                                                                     // frame with an arched head and corner rosettes
      const e = edgeDistance(x, y, w, h), ay = m + short * 0.2, ux = Math.min(x, w - 1 - x) - m, corner = y < ay && ux < short * 0.2 ? Math.hypot(short * 0.2 - ux, ay - y) - short * 0.2 : -1, f = Math.max(m - e, corner);
      if (f > 0) {
        const line = Math.min(Math.abs(f - 1.2), Math.abs(e - m * 0.16)); let k = lerp3([214, 188, 134], [150, 164, 138], 0.35 + 0.35 * Math.sin((x + y) / (short * 0.05))); const v = vine.at(x * 1.6, y * 1.6); if (e >= m && v === 2) k = pal[8]; else if (e >= m && v === 4) k = pal[6]; else if (e >= m && v === 1) k = INK; else if (e >= m) k = [226, 198, 144];
        const s = (Math.min(x, w - 1 - x) < Math.min(y, h - 1 - y) ? y : x) / (m * 1.25), q = Math.hypot((s - Math.floor(s) - 0.5) * 1.25, e / m - 0.55); if (e < m && q < 0.24) { k = GOLD; gl = 1; } if (e < m && Math.abs(q - 0.26) < 0.03) k = INK; over(b, i, k, 0.97); if (line < 1.1) over(b, i, INK, 0.85);
      }
    }
    hgt[i] = gl; stain(b, i, [232, 214, 178], (grain[i] - 0.4) * 0.35);
  }
  light(b, relief(gauss(hgt, w, h, 0.8), w, h, { depth: 1.4 }), 60 * o.gold);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
