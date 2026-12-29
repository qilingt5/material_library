import { parseColor, clamp } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, retone, gauss, flatShapes, borderDistance, contours, flowField, foliage, paperGrain, relief, light, sstep, inkCoverage, lerp3, edgeDistance, hash } from '../artkit.js';

export const name = 'illuminatedManuscript';
export const description = 'Medieval illuminated page: lapis, vermilion and malachite body colour with pen outlines and white heightening on vellum, inside a gilded bar frame and a margin of scrolling vine.';
export const defaults = { border: 0.115, outline: 1, gold: true, seed: 4 };

const PIGMENTS = ['#2a1c18', '#223f8f', '#5d83c4', '#b8301f', '#e0826a', '#2f7a52', '#9dbb7c', '#c8902c', '#ecd9a6', '#f6ecd6', '#8a5f8c'];
const VELLUM = [240, 226, 194], INK = [58, 34, 22];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.55 }), src = retone(img, t, 1.7), pal = PIGMENTS.map(parseColor);
  const labels = flatShapes(src, w, h, PIGMENTS, { radius: Math.max(1, short / 230), pre: short / 260, boost: 1.5 }), d = borderDistance(labels, w, h), cover = inkCoverage(w, h, o.seed, 0.32), grain = paperGrain(w, h, o.seed, 1.4);
  const flow = flowField(t, w, h, short / 70), ink = contours(t, w, h, { sigma: short / 380, amount: 18, sharp: 6, along: flow.angle, smooth: 4 }), soft = gauss(t, w, h, short / 260), b = newBuf(w, h, VELLUM), hgt = new Float32Array(n);
  const m = short * o.border, bar = m * 0.26, vine = foliage(m * 2.5, o.seed, { stem: 1.5, leaf: 1.15 });
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, e = edgeDistance(x, y, w, h);
    stain(b, i, [226, 206, 164], (grain[i] - 0.3) * 0.7 + (1 - sstep(0, short * 0.12, e)) * 0.35);
    if (e > m) {                                                                   // the miniature
      let c = pal[labels[i]].map((v) => v * cover[i] + 12); c = lerp3(c, [255, 250, 232], sstep(0.62, 0.95, soft[i]) * 0.4); c = lerp3(c, c.map((v) => v * 0.45), sstep(0.55, 0.95, 1 - soft[i]) * 0.55);
      if (soft[i] > 0.5 && ((x + y * 1.7) / (short / 170)) % 2 < 0.55) c = lerp3(c, [255, 252, 240], 0.28 * sstep(0.5, 0.75, soft[i]));   // pen-fine white hatching
      over(b, i, c, 0.95); over(b, i, INK, clamp(ink[i] * o.outline + (1 - sstep(0.4, 1.3, d[i])) * 0.55 * o.outline, 0, 0.92));
    } else if (o.border > 0) {
      const v = (m - e) / bar;                                                     // gilded bar, alternately blue and rose
      if (v < 1) {
        const side = Math.min(x, w - 1 - x) < Math.min(y, h - 1 - y), u = (side ? y : x) / (bar * 5.5), k = Math.floor(u), f = u - k;
        const edge = v < 0.14 || v > 0.86, stud = Math.hypot((f - 0.5) * 5.5, v - 0.5);
        over(b, i, edge || stud < 0.34 ? [214, 164, 58] : k % 2 ? pal[1] : pal[3], 0.96); hgt[i] = edge || stud < 0.34 ? 1 : 0;
        if (!edge && stud > 0.55 && Math.abs(v - 0.5 - 0.2 * Math.sin(f * Math.PI * 8)) < 0.07) over(b, i, [250, 244, 226], 0.85);
        if (v < 0.05 || v > 0.95 || Math.abs(stud - 0.36) < 0.05) over(b, i, INK, 0.75);
      } else {
        const p = vine.at(x, y), k = Math.floor((x + y) / (m * 1.2));
        if (p === 1) over(b, i, INK, 0.78);
        else if (p === 2) { const r = hash(Math.floor(x / (m * 0.32)), Math.floor(y / (m * 0.32)), o.seed); if (r > 0.55 && o.gold) { over(b, i, [216, 166, 60], 0.95); hgt[i] = 1; } else over(b, i, pal[r > 0.36 ? 1 : r > 0.18 ? 5 : 3], 0.88); }
        else if (p === 3) over(b, i, INK, 0.65); else if (p === 4) over(b, i, pal[k % 2 ? 4 : 2], 0.95); else if (p === 5) { over(b, i, [216, 166, 60], 0.95); hgt[i] = 1; }
      }
    }
  }
  light(b, relief(gauss(hgt, w, h, 0.9), w, h, { depth: 2 }), 80);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
