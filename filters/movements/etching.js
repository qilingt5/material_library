import { clamp, parseColor, rng, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, crispen, gauss, contours, flowField, line, paperGrain, edgeDistance, sstep, backdrop } from '../artkit.js';

export const name = 'etching';
export const description = 'Etching in the manner of Rembrandt and Whistler: thousands of free needle strokes building up shadow in crossing layers, a film of plate tone, and the bevelled plate mark pressed into the sheet. aquatint > 0 adds Goya-like grained tone.';
export const defaults = { density: 1, freedom: 1, plateTone: 0.5, aquatint: 0, plateMark: true, ink: '#231a14', paper: '#ece0c6', seed: 18 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), noise = makeNoise(o.seed, 256), bg = backdrop(img), t = crispen(tone(img, { median: 0.54 }), w, h, short / 8, 0.8), soft = gauss(t, w, h, short / 240), flow = flowField(t, w, h, short / 45), cov = new Float32Array(n).fill(1), lw = Math.max(0.55, short / 900), len = short / 26, put = (i, a) => { cov[i] *= 1 - a * 0.86; };
  const count = Math.round(w * h / (len * lw * 0.85) * o.density);
  for (let k = 0; k < count; k++) {
    const x = rand() * w, y = rand() * h, i = (y | 0) * w + (x | 0), d = 1 - soft[i], layer = k % 4;
    if (rand() > Math.pow(clamp((d - [0.12, 0.3, 0.5, 0.68][layer]) * 1.7, 0, 1), 1.1)) continue;
    // first layer follows form; later ones cross it at a steady angle, with a restless hand
    const zone = (fbm(noise, x / (short * 0.22), y / (short * 0.22), 2) - 0.5) * 1.6 * o.freedom, a = (layer === 0 && flow.coherence[i] > 0.3 ? flow.angle[i] : [0.75, 0.75, -0.55, 1.5][layer] + zone) + (rand() - 0.5) * 0.22 * o.freedom, L = len * (0.45 + rand() * 0.9) * (layer === 0 ? 0.7 : 1), bow = (rand() - 0.5) * 0.35 * o.freedom;
    let px = x - Math.cos(a) * L / 2, py = y - Math.sin(a) * L / 2, q = a - bow / 2; for (let s = 0; s < 3; s++) { const nx = px + Math.cos(q) * L / 3, ny = py + Math.sin(q) * L / 3; line(w, h, px, py, nx, ny, lw * (s === 1 ? 1.15 : 0.75) * (0.8 + d * 0.6), put); px = nx; py = ny; q += bow / 2; }
  }
  const key = contours(t, w, h, { sigma: short / 480, amount: 18, sharp: 3, along: flow.angle, smooth: 4 }), grain = paperGrain(w, h, o.seed, 1.4), b = newBuf(w, h, o.paper), ink = parseColor(o.ink), m = o.plateMark ? short * 0.045 : 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, e = edgeDistance(x, y, w, h), inside = sstep(m - 0.7, m + 0.7, e); stain(b, i, [222, 206, 172], (grain[i] - 0.35) * 0.5);
    if (inside > 0) {
      const wipe = 0.06 + 0.24 * fbm(noise, x / (short * 0.5) + 9, y / (short * 0.35), 4) + 0.12 * (1 - sstep(0, short * 0.06, e - m)); stain(b, i, [150, 122, 92], wipe * o.plateTone * inside);
      if (o.aquatint > 0) { const d = 1 - soft[i], st = Math.floor(clamp(d * 1.1, 0, 0.999) * 5) / 5, res = 0.62 + 0.62 * (noise(x / 1.7, y / 1.7) - 0.5) * 2 * 0.55; stain(b, i, ink, clamp(st * res * 1.05, 0, 0.9) * o.aquatint * inside); }
      over(b, i, ink, clamp(1 - cov[i] * (1 - clamp(key[i], 0, 0.9)), 0, 0.95) * inside);
    }
    if (m && Math.abs(e - m) < 1.6) over(b, i, x < w / 2 === y < h / 2 ? [120, 104, 82] : [170, 152, 124], (1 - Math.abs(e - m) / 1.6) * 0.5);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
