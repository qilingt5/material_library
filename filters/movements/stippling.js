import { clamp, parseColor, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, stain, tone, crispen, gauss, contours, paperGrain, ellipse, sstep } from '../artkit.js';

export const name = 'stippling';
export const description = 'Weighted stippling: thousands of evenly spread ink dots packed tighter and drawn larger as tone deepens, from 18th-century stipple plates and scientific illustration to today\'s algorithmic prints.';
export const defaults = { dot: 1, density: 1, ink: '#191716', paper: '#f5f0e2', outline: 0.5, seed: 78 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), t = crispen(tone(img, { median: 0.56 }), w, h, short / 9, 0.9), key = contours(t, w, h, { sigma: short / 260, amount: 14, sharp: 5, floor: 0.12 }), d = new Float32Array(n), soft = gauss(t, w, h, short / 700); for (let i = 0; i < n; i++) d[i] = clamp(Math.pow(1 - soft[i], 1.15) + key[i] * 0.5 * o.outline, 0, 1);
  // variable-radius Poisson discs by dart throwing on a fine grid: dark tone = small spacing
  const r0 = Math.max(1.15, short / 420) * o.dot / Math.sqrt(o.density), r1 = r0 * 8.5, gs = r0 * 1.5, gx = Math.ceil(w / gs), gy = Math.ceil(h / gs), head = new Int32Array(gx * gy).fill(-1), next = [], X = [], Y = [], R = [], order = new Uint32Array(n); for (let i = 0; i < n; i++) order[i] = i; for (let i = n - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)), v = order[i]; order[i] = order[j]; order[j] = v; }
  const want = (i) => { const v = d[i]; return v < 0.035 ? Infinity : clamp(r0 * 1.16 / Math.sqrt(v), r0, r1); };
  for (let q = 0; q < n; q++) {
    const i = order[q], rr = want(i); if (rr === Infinity) continue; const x = i % w + rand(), y = ((i / w) | 0) + rand(), cx = Math.floor(x / gs), cy = Math.floor(y / gs), reach = Math.ceil(rr * 1.7 / gs); let ok = true;
    for (let v = Math.max(0, cy - reach); ok && v <= Math.min(gy - 1, cy + reach); v++) for (let u = Math.max(0, cx - reach); ok && u <= Math.min(gx - 1, cx + reach); u++) for (let k = head[v * gx + u]; k >= 0; k = next[k]) { const lim = (rr + R[k]) * 0.82; if ((X[k] - x) ** 2 + (Y[k] - y) ** 2 < lim * lim) { ok = false; break; } }
    if (!ok) continue; const c = Math.min(gy - 1, cy) * gx + Math.min(gx - 1, cx); X.push(x); Y.push(y); R.push(rr); next.push(head[c]); head[c] = X.length - 1;
  }
  const b = newBuf(w, h, o.paper), ink = parseColor(o.ink), grain = paperGrain(w, h, o.seed, 1.3); for (let i = 0; i < n; i++) { const g = (grain[i] - 0.5) * 13; b[i * 3] += g; b[i * 3 + 1] += g; b[i * 3 + 2] += g; }
  for (let k = 0; k < X.length; k++) { const v = d[Math.min(h - 1, Y[k] | 0) * w + Math.min(w - 1, X[k] | 0)], r = r0 * (0.44 + 0.52 * v) * (0.85 + 0.3 * rand()); ellipse(w, h, X[k], Y[k], r, r * (0.88 + 0.2 * rand()), rand() * 3, (i, a) => stain(b, i, ink, a * (0.93 - 0.1 * sstep(0.6, 0.9, grain[i])))); }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
