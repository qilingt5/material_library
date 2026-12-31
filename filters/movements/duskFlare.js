import { clamp, luma, rampColor, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, gauss, hash } from '../artkit.js';

export const name = 'duskFlare';
export const description = 'Faded sunset film: blacks lifted to plum, rose-brown mid-tones and peach highlights, light blooming from the brightest area, thin amber flare streaks and fine dust.';
export const defaults = { fade: 1, tint: 1, colour: 0.22, bloom: 1, streaks: 1, angle: -20, dust: 1, grain: 1, seed: 17 };

/** Source tone -> colour of the print. */
const RAMP = [[0, [47, 38, 43]], [0.14, [59, 47, 52]], [0.32, [94, 66, 69]], [0.52, [146, 102, 99]], [0.72, [205, 163, 147]], [0.9, [246, 226, 208]], [1, [253, 243, 229]]];
const screen = (a, b, k) => a + (255 - a) * (b / 255) * k;

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h, data: d } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.36, mix: 0.1 }), b = newBuf(w, h);

  // where the light is: the bright areas glow, and their centre warms the air around it
  const hi = t.map((v) => clamp((v - 0.7) / 0.3, 0, 1)), near = gauss(hi, w, h, short / 40), wide = gauss(hi, w, h, short / 9);
  let sx = 0, sy = 0, sw = 0;
  for (let i = 0; i < n; i++) { const q = hi[i] * hi[i]; sx += q * (i % w); sy += q * ((i / w) | 0); sw += q; }
  const lx = sw ? sx / sw : w * 0.75, ly = sw ? sy / sw : h * 0.2;

  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 4, v = t[i], c = rampColor(RAMP, v), g = luma(c[0], c[1], c[2]), own = luma(d[j], d[j + 1], d[j + 2]);
    const air = o.tint * 0.3 * (1 - y / h) ** 2 * (1 - 0.75 * x / w) * v;                     // lavender in the sky opposite the sun
    const r = Math.hypot(x - lx, y - ly) / short, warm = o.bloom * (0.2 * Math.exp(-r * r * 5) + 0.5 * near[i] + 0.55 * wide[i]);
    for (let z = 0; z < 3; z++) {
      let p = g + (c[z] - g) * o.tint + (d[j + z] - own) * o.colour * (0.3 + 0.7 * v);
      p -= (1 - o.fade) * [40, 31, 36][z] * (1 - v) ** 2;                                  // fade: 0 gives true blacks back
      p += ([168, 140, 184][z] - p) * air;
      b[i * 3 + z] = clamp(screen(p, [255, 190, 148][z], warm * 0.75));
    }
  }

  // flare: thin tapered streaks across the lens, mostly over the lower half
  const R = rng(o.seed);
  for (let k = 0; k < 16; k++) {
    const cx = R() * w, cy = h * (0.28 + 0.72 * R() ** 0.8), len = short * (0.1 + 0.3 * R()), wd = Math.max(0.8, short * (0.0022 + 0.006 * R() ** 2)), A = (o.angle + (R() - 0.5) * 3) * Math.PI / 180, strength = 0.12 + 0.28 * R(), col = R() < 0.6 ? [236, 156, 100] : [178, 164, 96];
    if (!o.streaks) continue;
    const c = Math.cos(A), s = Math.sin(A), ex = Math.abs(c) * len / 2 + Math.abs(s) * wd * 6, ey = Math.abs(s) * len / 2 + Math.abs(c) * wd * 6;
    for (let y = Math.max(0, Math.floor(cy - ey)); y <= Math.min(h - 1, Math.ceil(cy + ey)); y++) for (let x = Math.max(0, Math.floor(cx - ex)); x <= Math.min(w - 1, Math.ceil(cx + ex)); x++) {
      const u = (x - cx) * c + (y - cy) * s, v = (y - cy) * c - (x - cx) * s, along = 0.5 + u / len; if (along <= 0 || along >= 1) continue;
      const a = (0.7 * Math.exp(-((v / wd) ** 2)) + 0.3 * Math.exp(-((v / (wd * 3)) ** 2))) * Math.sin(Math.PI * along) ** 1.3 * strength * o.streaks, q = (y * w + x) * 3;
      for (let z = 0; z < 3; z++) b[q + z] = screen(b[q + z], col[z], a);
    }
  }

  // dust on the scan, and fine grain
  const speck = Math.max(1, short / 700);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 3, gx = Math.floor(x / speck), gy = Math.floor(y / speck), dust = o.dust && hash(gx, gy, o.seed + 3) < 0.005 * o.dust ? 14 + 70 * hash(gx, gy, o.seed + 4) ** 2 : 0, gr = (hash(x, y, o.seed) - 0.5) * 9 * o.grain;
    b[i] = clamp(b[i] + gr + dust); b[i + 1] = clamp(b[i + 1] + gr + dust * 0.86); b[i + 2] = clamp(b[i + 2] + gr + dust * 0.78);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
