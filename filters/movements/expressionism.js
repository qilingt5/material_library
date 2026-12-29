import { clamp, rng, makeNoise, fbm, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, retone, sampleBuf, samplePlane, flowField, paintLayers, relief, light, contours, gauss, sstep, lerp3, lab, backdrop, colourfulness, withLuma } from '../artkit.js';

export const name = 'expressionism';
export const description = 'Expressionism (Munch, Kirchner, Nolde): the scene sways in long waves, colours turn feverish (blood orange, sulphur, bottle green, midnight blue) and thick dark contours tremble around everything.';
export const defaults = { sway: 1, fever: 1, contour: 1, stroke: 1, seed: 46 };

const FEVER = ['#0f1a33', '#1d3a63', '#2f6a72', '#3f7a3f', '#93a03a', '#e2c23a', '#ef8a24', '#d8421f', '#8e1f2a', '#5a2a5e', '#f3dfa8', '#e9a884'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), noise = makeNoise(o.seed, 256), bg = backdrop(img), t0 = crispen(tone(img, { median: 0.46 }), w, h, short / 8, 0.6), s0 = retone(img, t0, 1.5), src = new Float32Array(n * 3), t = new Float32Array(n), amp = short * 0.034 * o.sway, pal = FEVER.map(parseColor), L = pal.map((c) => lab(...c)), hue = 0.05 + 0.5 * colourfulness(s0);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, k = 0.45 + 0.9 * bg.ground[i], ph = fbm(noise, x / (short * 0.9), y / (short * 0.9), 2) * 7, dx = Math.sin(y / (short * 0.13) + ph) * amp * k, dy = Math.sin(x / (short * 0.17) + ph * 1.3) * amp * 0.8 * k, c = sampleBuf(s0, w, h, x + dx, y + dy);
    t[i] = samplePlane(t0, w, h, x + dx, y + dy); src[i * 3] = c[0]; src[i * 3 + 1] = c[1]; src[i * 3 + 2] = c[2];
  }
  const flow = flowField(t, w, h, short / 26), ang = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, k = sstep(0.25, 0.6, flow.coherence[i]) * (1 - 0.7 * bg.ground[i]), wave = Math.sin(x / (short * 0.16) + fbm(noise, x / (short * 0.6), y / (short * 0.6), 2) * 6) * 0.75, a = flow.angle[i]; ang[i] = 0.5 * Math.atan2(Math.sin(2 * wave) * (1 - k) + Math.sin(2 * a) * k, Math.cos(2 * wave) * (1 - k) + Math.cos(2 * a) * k); }
  const colour = (c, r, x, y) => {
    const q = lab(clamp(c[0]), clamp(c[1]), clamp(c[2])), band = fbm(noise, x / (short * 0.7) + 3, y / (short * 0.05), 2); let k = 0, best = Infinity;
    for (let p = 0; p < L.length; p++) { const d = (q[0] - L[p][0]) ** 2 + hue * ((q[1] * 1.7 - L[p][1]) ** 2 + (q[2] * 1.7 - L[p][2]) ** 2) + Math.abs(((p * 0.29 + band * 3) % 1) - 0.5) * 480 * o.fever + r() * 60; if (d < best) { best = d; k = p; } }
    const l = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; return lerp3(lerp3(c, pal[k], 0.82), withLuma(pal[k], l), 0.45).map((v) => v + (r() - 0.5) * 20);
  };
  const b = newBuf(w, h, [92, 62, 44]), hgt = new Float32Array(n);
  paintLayers(b, hgt, src, w, h, { sizes: [short / 30, short / 55, short / 100].map((s) => s * o.stroke), length: 9, angle: ang, rand, colour, bristle: 0.55, alpha: 0.9, taper: 0.25, spacing: 0.95, tolerance: 105, dry: 0.3, ridge: 0.6 });
  const c = contours(t, w, h, { sigma: short / 150, amount: 15, sharp: 5, along: flow.angle, smooth: short / 28, floor: 0.1 }); for (let i = 0; i < n; i++) if (c[i] > 0.02) { over(b, i, [16, 16, 30], sstep(0.05, 0.5, c[i]) * 0.9 * o.contour); hgt[i] += 0.2 * c[i]; }
  light(b, relief(gauss(hgt, w, h, 0.7), w, h, { depth: 1 }), 34);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
