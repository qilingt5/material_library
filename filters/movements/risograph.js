import { clamp, parseColor, makeNoise, luma } from '../utils.js';
import { flatten, fromBuf, newBuf, stain, tone, retone, crispen, inkCoverage, paperGrain, hash, colourfulness, gauss, sstep } from '../artkit.js';

export const name = 'risograph';
export const description = 'Risograph zine print: the image separated into two or three translucent spot inks (fluorescent pink, blue, yellow or your own), each a grainy screen on uncoated stock, slightly out of register with roller streaks.';
export const defaults = { inks: ['#ffd800', '#ff4f8b', '#2456c8'], paper: '#f6f1e4', register: 1, grain: 1, texture: 'grain', seed: 73 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!['grain', 'screen'].includes(o.texture)) throw new Error(`Unknown texture "${o.texture}". Use grain or screen`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), t = crispen(tone(img, { median: 0.52 }), w, h, short / 9, 0.6), src = retone(img, t, 1.45), inks = o.inks.map(parseColor), K = inks.length, col = colourfulness(src), A = inks.map((c) => c.map((v) => -Math.log(Math.max(0.03, v / 255)))), b = newBuf(w, h, o.paper), plates = inks.map(() => new Float32Array(n));
  // separation: how much of each ink (in optical density) rebuilds the pixel best, found by a few descent steps
  const AA = A.map((p) => A.map((q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2]));
  for (let i = 0; i < n; i++) { const d = [0, 1, 2].map((z) => -Math.log(Math.max(0.05, clamp(src[i * 3 + z]) / 255))), grey = (d[0] + d[1] + d[2]) / 3, D = d.map((v) => grey + (v - grey) * 1.25), at = A.map((p) => p[0] * D[0] + p[1] * D[1] + p[2] * D[2]), x = new Array(K).fill(0.4); for (let s = 0; s < 14; s++) for (let k = 0; k < K; k++) { let r = at[k]; for (let q = 0; q < K; q++) if (q !== k) r -= AA[k][q] * x[q]; x[k] = clamp(r / (AA[k][k] + 1e-6), 0, 1); } if (col < 0.3) { const l = 1 - t[i]; for (let k = 0; k < K; k++) { const v = clamp(l * (1.75 - 0.3 * k) - (k ? 0.12 + 0.13 * k : 0), 0, 1); x[k] += (v - x[k]) * (1 - col / 0.3); } } for (let k = 0; k < K; k++) plates[k][i] = x[k]; }
  const grain = paperGrain(w, h, o.seed, 1.6), P = Math.max(2.6, short / 170), order = inks.map((c, k) => [luma(...c), k]).sort((a, c) => c[0] - a[0]).map((q) => q[1]);
  order.forEach((k, pass) => {
    const cov = inkCoverage(w, h, o.seed + k * 5, 0.22), dx = Math.round((hash(k, 1, o.seed) - 0.5) * short / 60 * o.register * (pass ? 1 : 0.3)), dy = Math.round((hash(k, 2, o.seed) - 0.5) * short / 60 * o.register * (pass ? 1 : 0.3)), a = [0.26, 1.31, 0.79, 0][pass % 4], c = Math.cos(a), s = Math.sin(a), plate = gauss(plates[k], w, h, 0.6);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const sx = x - dx, sy = y - dy; if (sx < 0 || sy < 0 || sx >= w || sy >= h) continue; const i = y * w + x, v = plate[sy * w + sx]; let m;
      if (o.texture === 'screen') { const u = (x * c + y * s) / P, q = (-x * s + y * c) / P, r = Math.hypot(u - Math.floor(u) - 0.5, q - Math.floor(q) - 0.5); m = sstep(0.12, -0.12, r - Math.sqrt(v / Math.PI) * 1.12); } else { const th = hash(x, y, o.seed + k * 13) * 0.65 + hash(x >> 1, y >> 1, k + 3) * 0.35; m = v * (1 - 0.85 * o.grain) + sstep(-0.2, 0.2, v - 0.06 - th * 0.88) * 0.85 * o.grain; }
      const roll = 1 - 0.16 * sstep(0.68, 0.85, noise(x / (short * 0.012), k * 7 + 2)), fleck = grain[i] > 0.8 ? 0.6 : 1; stain(b, i, inks[k], clamp(m * cov[i] * roll * fleck, 0, 1) * 0.96);
    }
  });
  for (let i = 0; i < n; i++) { const q = (grain[i] - 0.5) * 12; b[i * 3] += q; b[i * 3 + 1] += q; b[i * 3 + 2] += q; }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
