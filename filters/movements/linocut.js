import { clamp, parseColor, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, crispen, gauss, contours, flowField, inkCoverage, paperGrain, sstep, hash } from '../artkit.js';

export const name = 'linocut';
export const description = 'Reduction linocut (Die Brücke, Grosvenor School, Picasso): two or three bold inks overprinted from one block, angular gouge marks fanning through the half-tones and stray ridges left standing in the cleared areas.';
export const defaults = { inks: ['#e8b04a', '#c8452e', '#1d1c24'], paper: '#f3ead6', gouge: 1, chatter: 0.6, registration: 0.5, seed: 47 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), t = crispen(tone(img, { median: 0.54 }), w, h, short / 8, 0.8), soft = gauss(t, w, h, short / 130), flow = flowField(t, w, h, short / 24), key = contours(t, w, h, { sigma: short / 190, amount: 16, sharp: 5, along: flow.angle, smooth: short / 60, floor: 0.12 }), ang = new Float32Array(n);
  // the cutter works in planes: directions are snapped to a few angles so facets show
  for (let i = 0; i < n; i++) { const a = flow.coherence[i] > 0.3 ? flow.angle[i] : 0.6 + fbm(noise, (i % w) / (short * 0.3), ((i / w) | 0) / (short * 0.3), 2) * 2; ang[i] = Math.round(a / (Math.PI / 9)) * (Math.PI / 9); }
  const P = Math.max(4, short / 62), groove = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, a = ang[i], c = Math.cos(a), s = Math.sin(a), u = x * c + y * s, v = -x * s + y * c, row = Math.floor(v / P), len = P * 5.2, seg = Math.floor(u / len + hash(row, 1, o.seed) * 3), f = u / len + hash(row, 1, o.seed) * 3 - seg, g = Math.abs(v / P - row - 0.5) * 2, depth = 0.4 + 0.6 * hash(row, seg, o.seed);
    groove[i] = clamp(Math.pow(Math.sin(Math.PI * clamp(f * 1.08, 0, 1)), 0.6) * depth - g, -1, 1);       // V-shaped gouge stroke: wide in the middle, pointed at the ends
  }
  const inks = o.inks.map(parseColor), b = newBuf(w, h, o.paper), grain = paperGrain(w, h, o.seed, 1.4), N = inks.length;
  inks.forEach((ink, k) => {
    const cov = inkCoverage(w, h, o.seed + k, 0.3), off = Math.round(o.registration * short / 240 * (k - 1)), last = k === N - 1, level = 1 - (k + 0.72) / (N + 0.35);        // each block prints everything darker than its level
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = y * w + x, q = clamp(y + off, 0, h - 1) * w + clamp(x - off, 0, w - 1), m = (level - soft[q]) * 5.5 + 0.5; let a = sstep(0.3, 0.5, m - Math.max(0, groove[q]) * 1.25 * o.gouge * (m < 1.7 ? 1 : 0));
      if (last) a = Math.max(a, sstep(0.25, 0.5, key[q])); else if (a < 0.1 && m > -3 && groove[q] < -0.62 && hash(Math.floor(x / (P * 0.8)), Math.floor(y / (P * 0.8)), k) < 0.32 * o.chatter) a = 0.85;    // ridges left standing
      const tex = clamp(cov[i] * 1.12 - (grain[i] - 0.5) * 0.34, 0, 1); if (last) over(b, i, ink, a * tex); else { over(b, i, ink, a * tex * 0.8); stain(b, i, ink, a * 0.35); }
    }
  });
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
