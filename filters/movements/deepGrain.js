import { clamp, luma, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, gauss, hash, rgbToHsv, sstep } from '../artkit.js';

export const name = 'deepGrain';
export const description = 'Cinematic grain grade: heavy colourless grain, a deep uneven vignette, crunchy local contrast, pale sage highlights, and muted colour in which only teal and amber stay rich.';
export const defaults = { grain: 1, size: 1, vignette: 1, clarity: 1, saturation: 0.72, accent: 1, split: 1, seed: 29 };

/** How strongly a hue (degrees) belongs to the two colours that are kept: teal and amber. */
const bump = (h, mid, width) => Math.max(0, 1 - (Math.abs(((h - mid + 540) % 360) - 180) / width) ** 2);

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h, data: d } = img, short = Math.min(w, h), t = tone(img, { median: 0.42, mix: 0.1, lo: 0.005, hi: 0.995 }), soft = gauss(t, w, h, Math.max(1, short / 90)), noise = makeNoise(o.seed, 256), b = newBuf(w, h), cell = Math.max(1, short / 800) * o.size;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 4, own = luma(d[j], d[j + 1], d[j + 2]);
    const v0 = clamp(t[i] + (t[i] - soft[i]) * 0.9 * o.clarity, 0, 1), v = 0.055 + 0.89 * Math.pow(v0, 1.1) * (1 - 0.06 * v0) + 0.06 * sstep(0.65, 1, v0);
    const [hue] = rgbToHsv(d[j], d[j + 1], d[j + 2]), keep = o.saturation + o.accent * (0.75 * bump(hue * 360, 182, 55) + 0.4 * bump(hue * 360, 36, 24));
    const gain = clamp((v * 255) / Math.max(24, own), 0.35, 1.5);
    // corners fall away, along a soft and irregular edge
    const rx = (x + 0.5) / w * 2 - 1, ry = (y + 0.5) / h * 2 - 1, r = Math.hypot(rx, ry) + (noise(x / (short * 0.11), y / (short * 0.11)) - 0.5) * 0.3, fall = 1 - clamp(0.82 * o.vignette, 0, 1) * sstep(0.45, 1.36, r);
    // grain: three random values per speck make a bell-shaped spread
    const gx = Math.floor(x / cell), gy = Math.floor(y / cell), gr = (hash(gx, gy, o.seed) + hash(gx, gy, o.seed + 1) + hash(gx, gy, o.seed + 2) - 1.5) * 22 * o.grain;
    const shade = (1 - v) ** 2, light = sstep(0.4, 0.9, v), tint = [6 * shade - 12 * light, 1.5 * shade + 4 * light, -5 * shade - 1 * light];
    for (let z = 0; z < 3; z++) {
      const p = v * 255 + (d[j + z] - own) * gain * keep + tint[z] * o.split;
      b[i * 3 + z] = clamp(p * fall + 4 + gr);
    }
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
