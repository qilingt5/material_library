import { clamp, makeNoise, fbm, rampColor, luma } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, gauss, voronoi, crackle, relief, sampleBuf, toBuf, hash, sstep, lerp3 } from '../artkit.js';

export const name = 'kintsugi';
export const description = 'Kintsugi: the picture fired into glazed ceramic, broken into shards that no longer line up perfectly, and mended with raised seams of gold lacquer. glaze: celadon, white, tenmoku, cobalt, or none to keep the colours.';
export const defaults = { shards: 14, shift: 1, seam: 1, glaze: 'celadon', keepColour: 0.35, crazing: 0.5, seed: 24 };

const GLAZES = {
  celadon: [[0, [28, 44, 40]], [0.35, [82, 116, 102]], [0.7, [160, 188, 166]], [1, [232, 240, 222]]],
  white: [[0, [42, 46, 58]], [0.4, [132, 140, 150]], [0.75, [214, 216, 212]], [1, [252, 250, 244]]],
  tenmoku: [[0, [14, 9, 8]], [0.45, [66, 34, 20]], [0.75, [150, 86, 40]], [1, [236, 190, 122]]],
  cobalt: [[0, [10, 18, 48]], [0.4, [34, 66, 140]], [0.75, [136, 170, 214]], [1, [240, 246, 250]]],
};
const GOLD = [[0, [92, 54, 12]], [0.4, [186, 130, 40]], [0.7, [238, 190, 88]], [1, [255, 246, 204]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (o.glaze !== 'none' && !GLAZES[o.glaze]) throw new Error(`Unknown glaze "${o.glaze}". Use none, ${Object.keys(GLAZES).join(', ')}`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), t = tone(img, { median: 0.5 }), src = toBuf(img), size = Math.sqrt(w * h / Math.max(2, o.shards));
  // cracks run in long, nearly straight breaks with small sharp deviations
  const v = voronoi(w, h, size, { seed: o.seed, jitter: 1, warp: (x, y) => [(fbm(noise, x / (short * 0.11), y / (short * 0.11), 4) - 0.5) * short * 0.075, (fbm(noise, x / (short * 0.11) + 40, y / (short * 0.11) + 11, 4) - 0.5) * short * 0.075] });
  const craze = crackle(w, h, short / 15, { seed: o.seed + 1, width: 0.7, broken: 0.6 - o.crazing * 0.2 }), b = newBuf(w, h), hgt = new Float32Array(n), glow = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, k = v.id[i], sx = v.sites[k * 2], sy = v.sites[k * 2 + 1], a = (hash(k, 1, o.seed) - 0.5) * 0.09 * o.shift, dx = x - sx, dy = y - sy;
    const c = sampleBuf(src, w, h, sx + dx * Math.cos(a) - dy * Math.sin(a) + (hash(k, 2, o.seed) - 0.5) * short * 0.035 * o.shift, sy + dx * Math.sin(a) + dy * Math.cos(a) + (hash(k, 3, o.seed) - 0.5) * short * 0.035 * o.shift);
    const l = clamp(luma(...c) / 255, 0, 1), base = t[i] - luma(src[i * 3], src[i * 3 + 1], src[i * 3 + 2]) / 255, tt = clamp(l + base * (Math.abs(base) < 0.5 ? 1 : 0.5) + (hash(k, 4, o.seed) - 0.5) * 0.06, 0, 1);
    let col = o.glaze === 'none' ? c.map((q) => q * (0.6 + 0.4 * tt / Math.max(0.05, l))) : lerp3(rampColor(GLAZES[o.glaze], tt), c.map((q) => clamp(q + base * 255)), o.keepColour);
    const pool = (fbm(noise, x / (short * 0.3) + 7, y / (short * 0.3), 3) - 0.5) * 26; col = col.map((q) => q + pool);
    over(b, i, col, 1); over(b, i, [70, 62, 54], craze[i] * 0.3);
    const gap = v.edge[i], width = short * 0.0075 * o.seam * (0.55 + 1.1 * fbm(noise, x / (short * 0.09), y / (short * 0.09) + 60, 3)), s = 1 - sstep(width * 0.8, width * 1.15, gap);
    if (s > 0) { hgt[i] = s * Math.sqrt(clamp(1 - (gap / (width * 1.2)) ** 2, 0, 1)); glow[i] = s; }
    else over(b, i, [20, 14, 10], (1 - sstep(width, width * 2.6, gap)) * 0.28);
  }
  const sh = relief(gauss(hgt, w, h, Math.max(0.8, short / 520)), w, h, { depth: 2.4 });
  for (let i = 0; i < n; i++) if (glow[i] > 0) over(b, i, rampColor(GOLD, clamp(0.5 + sh[i] * 0.75 + (hash(i % w, (i / w) | 0, 7) - 0.5) * 0.12, 0, 1)), glow[i]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const g = Math.exp(-((x / w - 0.24) ** 2 + (y / h - 0.16) ** 2) / 0.018) * 0.2 + Math.exp(-((x / w + y / h * 0.5 - 1.12) ** 2) / 0.006) * 0.07; over(b, y * w + x, [255, 255, 250], g * (1 - glow[y * w + x])); }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
