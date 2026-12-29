import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, retone, gauss, flatShapes, contours, flowField, backdrop, foliage, inkCoverage, borderDistance, sstep, lerp3 } from '../artkit.js';

export const name = 'artsAndCrafts';
export const description = 'Arts and Crafts block-printed pattern (William Morris): scrolling acanthus, stems and blooms fill the backdrop and creep into the shadows, printed in indigo, madder, weld and sage with a drawn outline.';
export const defaults = { pattern: 1, scale: 1, spread: 0.6, outline: 1, seed: 8 };

const DYES = ['#1d2b3a', '#2f4a5e', '#5f7f86', '#4a5d3a', '#8c9a62', '#c6b878', '#8a3b2e', '#c4714f', '#dba87f', '#eadcb8', '#5b3f33'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), t = tone(img, { median: 0.52 }), src = retone(img, t, 1.35), pal = DYES.map(parseColor), bg = backdrop(img), g = gauss(bg.ground, w, h, short / 280), labels = flatShapes(src, w, h, DYES, { radius: Math.max(1.2, short / 190), pre: short / 230, boost: 1.35 }), d = borderDistance(labels, w, h), soft = gauss(t, w, h, short / 55), flow = flowField(t, w, h, short / 60), ink = contours(t, w, h, { sigma: short / 330, amount: 18, sharp: 5, along: flow.angle, smooth: short / 120 }), cover = inkCoverage(w, h, o.seed, 0.18), b = newBuf(w, h, [234, 220, 184]);
  const big = foliage(short * 0.4 * o.scale, o.seed, { stem: 1.7, leaf: 1.5, flowers: 3 }), small = foliage(short * 0.21 * o.scale, o.seed + 3, { stem: 1.3, leaf: 1.25, flowers: 2 });
  let mean = 0, m = 1e-6; for (let i = 0; i < g.length; i++) if (g[i] > 0.6) { mean += t[i]; m++; } mean /= m;
  const S = mean > 0.62 ? { g: pal[9], s: pal[3], l: pal[4], v: pal[1], f: pal[7], c: pal[5], u: pal[5] } : { g: pal[0], s: pal[5], l: pal[2], v: pal[9], f: pal[7], c: pal[9], u: pal[1] };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x; let c = pal[labels[i]].map((q) => q * (0.9 + 0.2 * t[i]));
    const p = big.at(x, y), q = small.at(x + short * 0.07, y + short * 0.03);
    if (o.pattern > 0) {
      if (g[i] > 0.02) { let k = S.g; if (q === 1 || q === 2) k = S.u; if (p === 1) k = S.s; else if (p === 2) k = S.l; else if (p === 3) k = S.v; else if (p === 4) k = S.f; else if (p === 5) k = S.c; c = lerp3(c, k, g[i]); }
      // in the darker parts of the subject the leaves continue as a tone-on-tone figure
      const dk = (1 - sstep(o.spread * 0.45, o.spread * 0.8, soft[i])) * (1 - g[i]) * sstep(short / 260, short / 120, d[i]); if (dk > 0 && p) c = lerp3(c, p === 4 ? pal[7] : p === 5 ? pal[5] : p === 3 ? pal[9] : lerp3(c, pal[4], 0.65), dk * 0.62 * o.pattern);
    }
    over(b, i, c, cover[i]); over(b, i, [26, 26, 32], clamp(ink[i] * 1.15 * o.outline, 0, 0.9) * (1 - g[i] * 0.85)); const e = Math.abs(g[i] - 0.5); if (bg.share > 0.1 && e < 0.36) over(b, i, [26, 26, 32], (1 - e / 0.36) * 0.8 * o.outline);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
