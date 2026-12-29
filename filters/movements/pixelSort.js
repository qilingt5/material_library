import { clamp, makeNoise } from '../utils.js';
import { flatten, fromBuf, tone, crispen, retone, lumaAt, over, hash, gauss } from '../artkit.js';

export const name = 'pixelSort';
export const description = 'Glitch art by pixel sorting (Kim Asendorf): runs of pixels between two tone thresholds are sorted by brightness, so parts of the image melt into streaks. angle 0 sorts rows, 90 sorts columns.';
export const defaults = { angle: 90, low: 0.34, high: 0.86, length: 0.55, spread: 1, seed: 79 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), noise = makeNoise(o.seed, 256), t = crispen(tone(img, { median: 0.5 }), w, h, short / 8, 0.5), src = retone(img, t, 1.35), mask = gauss(t, w, h, short / 260), out = Float32Array.from(src), vertical = Math.round(o.angle / 90) % 2 !== 0, flip = Math.round(o.angle / 90) % 4 >= 2, L = vertical ? h : w, M = vertical ? w : h, at = (m, s) => (vertical ? s * w + m : m * w + s);
  for (let m = 0; m < M; m++) {
    const lane = Math.floor(m / Math.max(1, short / 420)); let s = 0;
    while (s < L) {
      const i = at(m, s), v = mask[i], gate = noise(m / (short * 0.07), s / (short * 0.32)); if (v < o.low || v > o.high || gate < 0.62 - 0.36 * o.spread) { s++; continue; }
      const max = Math.max(4, L * o.length * (0.25 + 0.75 * hash(lane, Math.floor(s / (L * 0.2)), o.seed))); let e = s; while (e < L && e - s < max && mask[at(m, e)] >= o.low * 0.86 && mask[at(m, e)] <= o.high + 0.08) e++;
      const run = []; for (let k = s; k < e; k++) { const j = at(m, k); run.push([lumaAt(src, j), src[j * 3], src[j * 3 + 1], src[j * 3 + 2]]); } run.sort((a, b) => (flip ? a[0] - b[0] : b[0] - a[0])); for (let k = 0; k < run.length; k++) { const j = at(m, s + k) * 3; out[j] = run[k][1]; out[j + 1] = run[k][2]; out[j + 2] = run[k][3]; } if (run.length > short * 0.05) over(out, at(m, flip ? e - 1 : s), [255, 255, 255], 0.35);
      s = Math.max(e, s + 1);
    }
  }
  for (let j = 0; j < out.length; j++) out[j] = clamp(out[j]);
  return fromBuf(out, w, h);
}

export default { name, description, defaults, apply };
