import { clamp, rampColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, sstep, hash } from '../artkit.js';

export const name = 'solarization';
export const description = 'Darkroom solarisation (Man Ray and Lee Miller, 1929): the print is re-exposed during development, so light tones fold back into dark, a pale Mackie line runs along every contour and the surface turns metallic.';
export const defaults = { fold: 0.62, line: 1, depth: 0.8, toning: 'silver', grain: 0.4, seed: 43 };

const TONES = {
  silver: [[0, [12, 12, 14]], [0.5, [122, 121, 120]], [1, [246, 244, 238]]],
  selenium: [[0, [24, 14, 22]], [0.5, [128, 112, 122]], [1, [246, 238, 234]]],
  gold: [[0, [14, 18, 30]], [0.5, [112, 124, 140]], [1, [244, 240, 226]]],
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const ramp = TONES[o.toning];
  if (!ramp) throw new Error(`Unknown toning "${o.toning}". Use ${Object.keys(TONES).join(', ')}`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = gauss(crispen(tone(img, { median: 0.5 }), w, h, short / 10, 0.7), w, h, short / 380), b = newBuf(w, h), f = new Float32Array(n);
  for (let i = 0; i < n; i++) { const v = t[i]; f[i] = v < o.fold ? Math.pow(v / o.fold, 1.12) : 1 - ((v - o.fold) / (1 - o.fold)) * o.depth; }        // tone curve that turns back on itself
  const fine = gauss(f, w, h, short / 300), wide = gauss(f, w, h, short / 75), side = gauss(t, w, h, short / 110);
  for (let i = 0; i < n; i++) {
    const near = Math.abs(side[i] - o.fold), edge = clamp((fine[i] - wide[i]) * 1.5, -0.35, 0.5), mackie = Math.exp(-((t[i] - o.fold) ** 2) / 0.0022) * sstep(0.004, 0.03, Math.abs(t[i] - gauss5(t, i, w, h))) * 0.6;
    const v = clamp(f[i] * 0.9 + edge * o.line + mackie * o.line - near * 0.05 + (hash(i % w, (i / w) | 0, o.seed) - 0.5) * 0.09 * o.grain, 0, 1); over(b, i, rampColor(ramp, sstep(-0.05, 1.02, v)), 1);
  }
  return fromBuf(b, w, h);
}
/** Mean of four neighbours a few pixels away: tells contours from flat areas. */
function gauss5(t, i, w, h) { const x = i % w, y = (i / w) | 0, d = 3; return (t[y * w + Math.max(0, x - d)] + t[y * w + Math.min(w - 1, x + d)] + t[Math.max(0, y - d) * w + x] + t[Math.min(h - 1, y + d) * w + x]) / 4; }

export default { name, description, defaults, apply };
