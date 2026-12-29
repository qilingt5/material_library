import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, retone, gauss, flatShapes, contours, flowField, backdrop, foliage, paperGrain, inkCoverage, hash, edgeDistance, sstep, lerp3, relief, light } from '../artkit.js';

export const name = 'persianMiniature';
export const description = 'Persian and Mughal miniature: jewel-bright opaque colour without cast shadows, hair-fine contours, a gold or lilac ground strewn with flowering plants, ruled coloured borders and a gold-flecked margin.';
export const defaults = { ground: 'gold', margin: 0.1, flowers: 1, outline: 1, seed: 10 };

const COLOURS = ['#2b2430', '#1f3f94', '#3f7fc4', '#8fc2d9', '#2c7a58', '#8fb56a', '#c02f3a', '#e77e50', '#e9a7a6', '#f0c04a', '#f7e7c4', '#8f6fae', '#9a5a38'];
const GROUNDS = { gold: [222, 174, 78], lilac: [206, 184, 214], green: [150, 184, 132], none: null };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!(o.ground in GROUNDS)) throw new Error(`Unknown ground "${o.ground}". Use ${Object.keys(GROUNDS).join(', ')}`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.6 }), src = retone(img, t, 1.8), pal = COLOURS.map(parseColor), bg = backdrop(img), field = GROUNDS[o.ground], useBg = field && bg.share > 0.1;
  const labels = flatShapes(src, w, h, COLOURS, { radius: Math.max(1, short / 260), pre: short / 300, boost: 1.55 }), flow = flowField(t, w, h, short / 80), ink = contours(t, w, h, { sigma: short / 460, amount: 19, sharp: 5, along: flow.angle, smooth: 5 }), soft = gauss(t, w, h, short / 220), cover = inkCoverage(w, h, o.seed, 0.12), grain = paperGrain(w, h, o.seed, 1.5), g = gauss(bg.ground, w, h, short / 420), b = newBuf(w, h, [240, 226, 196]), hgt = new Float32Array(n), m = short * o.margin, S = short / 11, vine = foliage(m * 1.9, o.seed, { stem: 0.8, leaf: 0.9 });
  const rules = [[0.0, 0.05, [40, 60, 130]], [0.07, 0.17, [226, 178, 78]], [0.19, 0.23, [176, 44, 44]], [0.25, 0.29, [44, 120, 92]]];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, e = edgeDistance(x, y, w, h), gr = (grain[i] - 0.5) * 16;
    if (e > m) {
      const v = soft[i]; let c = lerp3(pal[labels[i]], [255, 250, 236], sstep(0.66, 1, v) * 0.42); c = lerp3(c, c.map((q) => q * 0.55), sstep(0.62, 1, 1 - v) * 0.5);
      if (useBg && g[i] > 0) {
        let s = field.map((q) => q * (0.94 + 0.1 * v)); const row = Math.floor(y / S), cx = Math.floor(x / S + (row % 2) * 0.5), fx = x / S + (row % 2) * 0.5 - cx - 0.5 - (hash(cx, row, 1) - 0.5) * 0.4, fy = y / S - row - 0.5 - (hash(cx, row, 2) - 0.5) * 0.4;
        if (o.flowers > 0 && hash(cx, row, o.seed) < 0.75 * o.flowers) {                        // little tufts: stem, two leaves, bloom
          const bloom = Math.hypot(fx, fy + 0.18), pet = 0.1 + 0.035 * Math.cos(Math.atan2(fy + 0.18, fx) * 5), hue = [6, 1, 8, 10][Math.floor(hash(cx, row, 5) * 4)];
          if (Math.abs(fx + 0.04 * Math.sin(fy * 9)) < 0.013 && fy > -0.12 && fy < 0.24) s = pal[4];
          if (Math.hypot((Math.abs(fx) - 0.085) / 0.085, (fy - 0.1 + Math.abs(fx) * 0.8) / 0.032) < 1) s = pal[4]; if (bloom < pet) s = bloom < 0.035 ? pal[9] : pal[hue];
        }
        c = lerp3(c, s, g[i]); if (o.ground === 'gold') hgt[i] = g[i] * 0.09 * hash(x >> 1, y >> 1, 4);
      }
      over(b, i, c.map((q) => q * cover[i] + gr * 0.4), 1); over(b, i, [66, 32, 26], clamp(ink[i] * 1.1 * o.outline, 0, 0.86));
    } else if (m > 0) {
      const v = (m - e) / m; let c = [236, 218, 184].map((q) => q + gr), done = false;
      for (const [a, z, col] of rules) if (v >= a && v < z) { c = col; done = true; hgt[i] = a === 0.07 ? 0.8 : 0; }
      if (!done && v > 0.32) { const p = vine.at(x, y); if (p === 1 || p === 3) c = lerp3(c, [196, 146, 58], 0.75); else if (p === 2) c = lerp3(c, [214, 166, 76], 0.72); else if (p === 4) c = lerp3(c, [206, 134, 110], 0.6); else if (hash(x >> 1, y >> 1, o.seed) > 0.972) { c = [222, 176, 84]; hgt[i] = 0.8; } }
      over(b, i, c, 1);
    }
  }
  light(b, relief(gauss(hgt, w, h, 0.6), w, h, { depth: 1.6 }), 60);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
