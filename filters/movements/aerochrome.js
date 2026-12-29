import { clamp } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, retone, at3, rgbToHsv, hsvToRgb, sstep, lerp3, blurBuf, colourfulness, hash } from '../artkit.js';

export const name = 'aerochrome';
export const description = 'False-colour infrared film (Kodak Aerochrome; Richard Mosse): living green turns crimson and candy pink, skies go deep teal, reds shift to yellow-green. Black-and-white sources get the palette by tone.';
export const defaults = { strength: 1, hue: 0.94, glow: 0.5, grain: 0.35, seed: 44 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), t = tone(img, { median: 0.5 }), src = retone(img, t.map((v) => 0.03 + v * 0.95), 1.1), mono = 1 - colourfulness(src), b = newBuf(w, h);
  for (let i = 0; i < t.length; i++) {
    const c = at3(src, i), [H, S, V] = rgbToHsv(clamp(c[0]), clamp(c[1]), clamp(c[2]));
    // foliage = yellow-green to green hues; the film saw them as bright infrared
    const leaf = sstep(0.12, 0.2, H) * (1 - sstep(0.42, 0.5, H)) * sstep(0.08, 0.26, S), sky = sstep(0.46, 0.54, H) * (1 - sstep(0.7, 0.78, H)) * sstep(0.06, 0.3, S), red = (1 - sstep(0.05, 0.11, H) + sstep(0.92, 0.97, H)) * sstep(0.3, 0.55, S), earth = sstep(0.04, 0.09, H) * (1 - sstep(0.12, 0.17, H)) * sstep(0.15, 0.4, S);
    let q = c; q = lerp3(q, hsvToRgb((o.hue + (0.3 - H) * 0.16 + (1 - V) * 0.02 + 1) % 1, clamp(0.5 + S * 0.55 - V * 0.12, 0, 0.92), clamp(V * 1.12 + 0.06, 0, 1)), leaf); q = lerp3(q, hsvToRgb(0.525, clamp(S * 0.95 + 0.16, 0, 0.85), V * 0.82), sky); q = lerp3(q, hsvToRgb(0.17, clamp(S * 0.72, 0, 0.75), clamp(V * 1.05, 0, 1)), red * (1 - leaf)); q = lerp3(q, hsvToRgb(0.96, S * 0.55, V), earth * 0.62);
    if (S < 0.16) q = lerp3(q, hsvToRgb(0.52, 0.2 + 0.1 * (1 - V), V), (1 - S / 0.16) * 0.5);
    if (mono > 0.05) { const m = t[i], g = m < 0.45 ? lerp3([12, 34, 46], [176, 26, 84], m / 0.45) : m < 0.75 ? lerp3([176, 26, 84], [246, 138, 170], (m - 0.45) / 0.3) : lerp3([246, 138, 170], [240, 248, 244], (m - 0.75) / 0.25); q = lerp3(q, g, mono * 0.9); }
    q = lerp3(c, q, o.strength); const gr = (hash(i % w, (i / w) | 0, o.seed) - 0.5) * 26 * o.grain; b[i * 3] = q[0] + gr; b[i * 3 + 1] = q[1] + gr; b[i * 3 + 2] = q[2] + gr;
  }
  if (o.glow > 0) { const g = blurBuf(b, w, h, short / 38); for (let j = 0; j < b.length; j++) { const s = clamp(g[j]) / 255 * 0.42 * o.glow; b[j] = 255 - (255 - clamp(b[j])) * (1 - s); } }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
