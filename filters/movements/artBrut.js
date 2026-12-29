import { clamp, parseColor, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, contours, voronoi, gauss, backdrop, sstep, hash, relief, light } from '../artkit.js';

export const name = 'artBrut';
export const description = 'Art Brut (Dubuffet, the Hourloupe cycle): the image dissolves into an endless jigsaw of wobbling cells outlined in black, left white, filled solid or scribbled with red and blue ballpoint hatching.';
export const defaults = { cell: 1, line: 1, colours: ['#d2322a', '#2350a8'], seed: 63 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), bg = backdrop(img), t = crispen(tone(img, { median: 0.52 }), w, h, short / 8, 0.9), soft = gauss(t, w, h, short / 260), C = short / 15 * o.cell, v = voronoi(w, h, C, { jitter: 0.95, seed: o.seed, warp: (x, y) => [(noise(x / (C * 0.55), y / (C * 0.55)) - 0.5) * C * 0.9, (noise(x / (C * 0.55) + 40, y / (C * 0.55)) - 0.5) * C * 0.9] }), key = contours(t, w, h, { sigma: short / 210, amount: 13, sharp: 6, floor: 0.16, smooth: short / 40 }), cols = o.colours.map(parseColor), ink = [20, 18, 22], b = newBuf(w, h, [246, 243, 234]), S = v.sites.length, sum = new Float32Array(S), cnt = new Float32Array(S), hgt = new Float32Array(n);
  for (let i = 0; i < n; i++) { sum[v.id[i]] += t[i]; cnt[v.id[i]]++; }
  const P = Math.max(3, short / 118);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, id = v.id[i], m = sum[id] / (cnt[id] || 1), l = clamp(m * 0.45 + soft[i] * 0.55, 0, 1), r = hash(id, 1, o.seed), col = cols[Math.floor(hash(id, 2, o.seed) * cols.length)], back = bg.share > 0.1 ? bg.ground[i] : 0, d = 1 - l; let a = 0, c = col;
    // tone decides the filling: white, sparse hatch, dense hatch, crossed hatch, solid
    const ang = Math.floor(hash(id, 3, o.seed) * 4) * Math.PI / 4 + 0.3, wob = (noise(x / (short * 0.03), y / (short * 0.03)) - 0.5) * P * 0.9, u = (x * Math.cos(ang) + y * Math.sin(ang) + wob) / P, u2 = (-x * Math.sin(ang) + y * Math.cos(ang) + wob) / P, s1 = Math.abs(u - Math.floor(u) - 0.5) * 2, s2 = Math.abs(u2 - Math.floor(u2) - 0.5) * 2;
    if (d > 0.24) a = sstep(0.1, -0.1, s1 - (0.14 + 0.66 * clamp((d - 0.24) * 1.5, 0, 1))); if (d > 0.62) a = Math.max(a, sstep(0.1, -0.1, s2 - (d - 0.5) * 1.1)); if (d > 0.78) { c = r < 0.6 ? ink : col; a = Math.max(a, 0.97); } if (d < 0.24 && r > 0.9) a = sstep(0.1, -0.1, s1 - 0.22);
    if (back > 0.5 && d > 0.6 && r < 0.35) { a = 0.97; c = ink; } over(b, i, c, a * 0.95 * (0.86 + 0.14 * noise(x / 2, y / 2)));
    const lw = short / 230 * o.line * (0.75 + 0.6 * noise(x / (short * 0.05) + 9, y / (short * 0.05))), e = 1 - sstep(lw - 0.6, lw + 0.7, v.edge[i]), k = sstep(0.12, 0.45, key[i]) * o.line; if (d > 0.7 && c === ink) over(b, i, [244, 240, 230], e * 0.92 * (1 - k)); else over(b, i, ink, e); over(b, i, ink, k); hgt[i] = Math.max(e, a * 0.4);
  }
  light(b, relief(gauss(hgt, w, h, 0.8), w, h, { depth: 0.9 }), 20);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
