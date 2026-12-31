import { clamp, luma, rampColor, makeNoise, fbm, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, gauss, contours, sstep } from '../artkit.js';
import { kuwahara } from '../oilpaint.js';

export const name = 'seaGlass';
export const description = 'Airy anime background painting: a high key with no true black, teal to mint to white, smooth painted washes, fine teal line, soft glow, dappled sunlight and a few glints.';
export const defaults = { lift: 1, tint: 1, colour: 0.12, wash: 1, lines: 1, bloom: 1, dapple: 1, sparkle: 1, seed: 41 };

/** Source tone -> paint colour. */
const RAMP = [[0, [62, 122, 135]], [0.16, [74, 142, 154]], [0.34, [90, 170, 175]], [0.52, [128, 196, 195]], [0.68, [172, 216, 213]], [0.84, [220, 237, 234]], [1, [248, 252, 250]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h;
  const paint = o.wash > 0 ? kuwahara(img, Math.max(1, Math.round((short / 260) * o.wash))) : img, d = paint.data;
  const t = tone(paint, { median: 0.6, mix: 0.3 }), glow = gauss(t.map((v) => sstep(0.66, 1, v)), w, h, short / 36), line = contours(tone(img), w, h, { sigma: Math.max(1, short / 700), amount: 18, sharp: 3.5, floor: 0.32 });
  const noise = makeNoise(o.seed, 256), b = newBuf(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 4, v = clamp(t[i] + (1 - o.lift) * (t[i] - 0.75), 0, 1), c = rampColor(RAMP, v), g = luma(c[0], c[1], c[2]), own = luma(d[j], d[j + 1], d[j + 2]);
    // light falling through leaves: soft-edged patches, stretched sideways
    const patch = o.dapple * sstep(0.55, 0.78, fbm(noise, (x * 0.94 + y * 0.34) / (short * 0.09), (y * 0.94 - x * 0.34) / (short * 0.06), 3)) * sstep(0.3, 0.6, v) * (1 - 0.6 * y / h);
    // hazy air in the upper corners
    const haze = 0.34 * o.bloom * Math.max(0, 1 - y / (h * 0.55));
    for (let z = 0; z < 3; z++) {
      let p = g + (c[z] - g) * o.tint + (d[j + z] - own) * o.colour;
      p += ([34, 82, 92][z] - p) * line[i] * 0.55 * o.lines;
      p += ([250, 253, 244][z] - p) * clamp(patch * 0.38 + haze * v, 0, 1);
      p += (255 - p) * glow[i] * 0.42 * o.bloom * [0.96, 1, 0.97][z];
      b[i * 3 + z] = clamp(p);
    }
  }
  // glints on the lower half: small soft dots, a few with a warm centre
  const R = rng(o.seed + 1);
  for (let k = 0; k < 44; k++) {
    const cx = R() * w, cy = h * (0.62 + 0.38 * R()), rad = short * (0.0014 + 0.0045 * R() ** 3), warm = R() < 0.16, strength = 0.4 + 0.45 * R();
    if (!o.sparkle || t[Math.min(n - 1, (cy | 0) * w + (cx | 0))] < 0.25) continue;
    for (let y = Math.max(0, Math.floor(cy - rad * 2)); y <= Math.min(h - 1, Math.ceil(cy + rad * 2)); y++) for (let x = Math.max(0, Math.floor(cx - rad * 7)); x <= Math.min(w - 1, Math.ceil(cx + rad * 7)); x++) {
      const a = Math.exp(-(((x - cx) / (rad * 3.2)) ** 2 + ((y - cy) / rad) ** 2)) * strength * o.sparkle, q = (y * w + x) * 3, col = warm ? [255, 241, 188] : [255, 255, 255];
      for (let z = 0; z < 3; z++) b[q + z] += (col[z] - b[q + z]) * clamp(a, 0, 1);
    }
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
