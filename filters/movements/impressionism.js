import { clamp, rng, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, retone, flowField, paintLayers, relief, light, rgbToHsv, hsvToRgb, canvasWeave, lerp3, sstep, gauss, blurBuf, over, at3 } from '../artkit.js';

export const name = 'impressionism';
export const description = 'Impressionism (Monet, Morisot, Pissarro): short, separate dabs of clean colour laid side by side, sunlit and high in key, with shadows in blue and violet instead of black and the primed canvas glinting between strokes.';
export const defaults = { stroke: 1, broken: 1, light: 1, relief: 1, seed: 26 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), noise = makeNoise(o.seed, 256), t = tone(img, { median: 0.5 + 0.08 * o.light }), src = retone(img, t.map((v) => 0.1 + v * 0.88), 1.2), flow = flowField(t, w, h, short / 45), ang = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, k = sstep(0.3, 0.7, flow.coherence[i]), base = (y > h * 0.55 ? 0.05 : -0.5) + (noise(x / (short * 0.12), y / (short * 0.12)) - 0.5) * 1.8, a = flow.angle[i]; ang[i] = 0.5 * Math.atan2(Math.sin(2 * base) * (1 - k) + Math.sin(2 * a) * k, Math.cos(2 * base) * (1 - k) + Math.cos(2 * a) * k); }
  const b = newBuf(w, h, [222, 208, 184]), hgt = new Float32Array(n), under = blurBuf(src, w, h, short / 30); for (let i = 0; i < n; i++) over(b, i, at3(under, i), 0.55);
  const colour = (c, r) => {
    let [H, S, V] = rgbToHsv(clamp(c[0]), clamp(c[1]), clamp(c[2])); const u = r(), j = o.broken;
    if (V < 0.55) { const cool = hsvToRgb(0.62 + 0.12 * r(), 0.5, V * 0.95 + 0.12), z = sstep(0.6, 0.12, V) === 0 && V > 0.6 ? 0 : clamp((0.6 - V) * 1.3, 0, 0.62) * j; c = lerp3(c, cool, z); [H, S, V] = rgbToHsv(clamp(c[0]), clamp(c[1]), clamp(c[2])); }
    H = (H + (r() - 0.5) * 0.12 * j + 1) % 1; S = clamp(S * (1.05 + (r() - 0.4) * 0.8 * j) + (u > 0.75 ? 0.12 : 0), 0, 0.76); V = clamp(V * (1 + (r() - 0.45) * 0.34 * j), 0, 1); const q = hsvToRgb(H, S, V); return V > 0.8 ? lerp3(q, [255, 240, 206], 0.18 * o.light) : q;
  };
  paintLayers(b, hgt, src, w, h, { sizes: [short / 26, short / 44, short / 78].map((s) => s * o.stroke), length: 2.1, angle: ang, rand, colour, bristle: 0.42, alpha: 0.96, taper: 0.3, spacing: 0.82, tolerance: 60, ridge: 0.8 });
  const wv = canvasWeave(w, h, Math.max(2, short / 280)); for (let i = 0; i < n; i++) hgt[i] += wv[i] * 0.12;
  light(b, relief(gauss(hgt, w, h, 0.6), w, h, { depth: 1.25 * o.relief }), 46);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
