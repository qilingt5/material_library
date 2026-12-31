import { clamp, luma, rampColor, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, gauss, maskDistance, hash, sstep } from '../artkit.js';

export const name = 'blueHour';
export const description = 'Blue-hour silhouette illustration: deep navy shapes against a luminous cyan field, a saturated halo and thin rim light along their edges, horizontal canvas weave and torn scan lines.';
export const defaults = { tint: 1, colour: 0.08, contrast: 1, soft: 1, halo: 1, rim: 1, weave: 1, tear: 1, seed: 23 };

/** Source tone -> colour: mostly two values, with cyan in the narrow passage between them. */
const RAMP = [[0, [12, 22, 36]], [0.3, [22, 42, 62]], [0.46, [32, 72, 100]], [0.57, [56, 146, 170]], [0.68, [112, 208, 224]], [0.82, [178, 240, 246]], [0.93, [234, 253, 254]], [1, [254, 255, 255]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h, data: d } = img, short = Math.min(w, h), n = w * h, t0 = tone(img, { median: 0.55, mix: 0.15 }), soft = o.soft > 0 ? gauss(t0, w, h, (0.5 + short / 1000) * o.soft) : t0;
  // push the tones apart into shape and light
  const t = soft.map((v) => clamp(v + o.contrast * 0.65 * (sstep(0.22, 0.78, v) - v), 0, 1));
  // where the dark shapes are, and how far each pixel is from their edge (from either side)
  const dark = t.map((v) => (v < 0.45 ? 1 : 0)), near = maskDistance(dark, w, h), deep = maskDistance(dark.map((v) => 1 - v), w, h), reach = Math.max(2, short / 55), edge = Math.max(1.2, short / 560);
  const noise = makeNoise(o.seed, 256), b = newBuf(w, h), pitch = Math.max(2.4, short / 420), jitter = Math.max(1.2, short / 420) * o.tear;
  for (let y = 0; y < h; y++) {
    // each scan line sits a little to the side of its neighbours
    const row = Math.floor(y / Math.max(1, short / 900)), shift = Math.round((hash(row, 3, o.seed) - 0.5) * 2 * jitter);
    for (let x = 0; x < w; x++) {
      const sx = clamp(x + shift, 0, w - 1), i = y * w + sx, j = i * 4, v = t[i], c = rampColor(RAMP, v), g = luma(c[0], c[1], c[2]), own = luma(d[j], d[j + 1], d[j + 2]), q = (y * w + x) * 3;
      const band = dark[i] ? 0 : Math.exp(-near[i] / reach) * o.halo, lit = dark[i] ? Math.max(0, 1 - Math.abs(deep[i] - edge * 1.6) / edge) * sstep(0.3, 0.62, noise(x / (short * 0.05), y / (short * 0.05))) * o.rim : 0;
      // woven ground: thread ridges across, with uneven threads along
      const thread = Math.sin((y / pitch) * Math.PI * 2) * 0.5 + (noise(x / (short * 0.012), y / (pitch * 0.5)) - 0.5) * 2.2 + (hash(x >> 1, y, o.seed + 1) - 0.5) * 0.9;
      for (let z = 0; z < 3; z++) {
        let p = g + (c[z] - g) * o.tint + (d[j + z] - own) * o.colour;
        p += ([14, 172, 200][z] - p) * clamp(band * 0.8, 0, 1) * sstep(0.4, 0.75, v);
        p += ([62, 196, 214][z] - p) * clamp(lit * 0.85, 0, 1);
        b[q + z] = clamp(p + thread * o.weave * (4 + 9 * sstep(0.2, 0.8, v)));
      }
    }
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
