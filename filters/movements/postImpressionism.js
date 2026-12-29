import { clamp, rng, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, crispen, retone, flowField, paintLayers, relief, light, rgbToHsv, hsvToRgb, sstep, gauss, contours, at3, over, lerp3, backdrop } from '../artkit.js';

export const name = 'postImpressionism';
export const description = 'Post-Impressionism (Van Gogh): long ropes of thick paint that follow every form and coil through empty skies, heightened yellow against blue, dark drawn contours and raking light on the impasto.';
export const defaults = { stroke: 1, swirl: 1, colour: 1, impasto: 1, contour: 0.8, seed: 34 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), noise = makeNoise(o.seed, 256), t = crispen(tone(img, { median: 0.5 }), w, h, short / 7, 0.4), src = retone(img, t.map((v) => 0.07 + v * 0.9), 1.3), flow = flowField(t, w, h, short / 38), ang = new Float32Array(n), bg = backdrop(img);
  // curl of a smooth noise field gives closed eddies for areas without form of their own
  const S = short * 0.3, e = 1, pot = (x, y) => fbm(noise, x / S, y / S, 2) * 1.0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, gx = (pot(x + e, y) - pot(x - e, y)), gy = (pot(x, y + e) - pot(x, y - e)), curl = Math.atan2(gx, -gy), k = clamp(sstep(0.28, 0.65, flow.coherence[i]) * (1 - 0.6 * bg.ground[i]) + (1 - o.swirl), 0, 1), a = flow.angle[i];
    ang[i] = 0.5 * Math.atan2(Math.sin(2 * curl) * (1 - k) + Math.sin(2 * a) * k, Math.cos(2 * curl) * (1 - k) + Math.cos(2 * a) * k);
  }
  const q = o.colour, colour = (c, r) => {
    let [H, S0, V] = rgbToHsv(clamp(c[0]), clamp(c[1]), clamp(c[2])); if (S0 < 0.24) { const tint = V > 0.6 ? 0.135 : 0.6; H = tint; S0 = S0 + (V > 0.6 ? 0.2 : 0.42) * q; } else S0 = clamp(S0 * (1 + 0.2 * q), 0, 0.84);
    const band = r(); H = (H + (band - 0.5) * 0.085 * q + 1) % 1; V = clamp(V * (0.86 + band * 0.34), 0, 1); return hsvToRgb(H, clamp(S0 * (1.12 - band * 0.26), 0, 1), V);
  };
  const b = newBuf(w, h, [120, 104, 70]), hgt = new Float32Array(n);
  paintLayers(b, hgt, src, w, h, { sizes: [short / 36, short / 62, short / 100].map((s) => Math.max(1.6, s * o.stroke)), length: 8.5, angle: ang, rand, colour, bristle: 0.5, alpha: 0.97, taper: 0.22, spacing: 0.8, tolerance: 48, ridge: 1.1, shade: 24 });
  if (o.contour > 0) { const c = contours(t, w, h, { sigma: short / 240, amount: 15, sharp: 4, along: flow.angle, smooth: short / 60, floor: 0.12 }); for (let i = 0; i < n; i++) if (c[i] > 0.02) { over(b, i, lerp3(at3(b, i), [22, 34, 72], 0.85), c[i] * 0.72 * o.contour); hgt[i] += c[i] * 0.2; } }
  light(b, relief(gauss(hgt, w, h, 0.55), w, h, { depth: 1.7 * o.impasto }), 58);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
