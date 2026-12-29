import { clamp, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, at3, tone, retone, blurBuf, hash, edgeDistance, sstep } from '../artkit.js';

export const name = 'autochrome';
export const description = 'Autochrome Lumière (1907), the first practical colour photograph: a mosaic of orange, green and violet starch grains lit from behind, soft focus, deep glowing colour and a darkened plate edge.';
export const defaults = { grain: 1, softness: 1, saturation: 1.15, plate: true, seed: 42 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), noise = makeNoise(o.seed, 256), t = tone(img, { median: 0.42 }), src = blurBuf(retone(img, t.map((v) => 0.03 + v * 0.9), o.saturation), w, h, short / 420 * o.softness), glow = blurBuf(src, w, h, short / 45), b = newBuf(w, h), G = Math.max(1.25, short / 520) * o.grain;
  // orange-red, green and blue-violet grains; the sum over a neighbourhood returns the original colour
  const DYE = [[2.25, 0.42, 0.22], [0.42, 1.98, 0.42], [0.36, 0.62, 2.36]];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, cx = Math.floor(x / G), cy = Math.floor(y / G); let best = 9, k = 0, gx = 0, gy = 0;
    for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { const q = hash(cx + u, cy + v, o.seed), dx = (cx + u + 0.2 + 0.6 * q) * G - x, dy = (cy + v + 0.2 + 0.6 * hash(cx + u, cy + v, 5)) * G - y, d = dx * dx + dy * dy; if (d < best * G * G) { best = d / (G * G); k = Math.floor(hash(cx + u, cy + v, 9) * 3); gx = cx + u; gy = cy + v; } }
    const c = at3(src, i), g = at3(glow, i), dye = DYE[k], clump = 0.9 + 0.2 * noise(x / (short * 0.012), y / (short * 0.012)), gap = 1 - 0.18 * sstep(0.32, 0.62, best), var1 = 0.92 + 0.16 * hash(gx, gy, 11), j = i * 3;
    for (let z = 0; z < 3; z++) { const v = c[z] * 0.86 + g[z] * 0.2; b[j + z] = v * (0.64 + 0.36 * dye[z]) * clump * gap * var1 * 1.06 + [5, 3, 4][z]; }
    if (o.plate) { const e = edgeDistance(x, y, w, h) / short + (noise(x / (short * 0.02), y / (short * 0.02)) - 0.5) * 0.012, m = 0.3 + 0.7 * sstep(0.004, 0.05, e); b[j] *= m; b[j + 1] *= m; b[j + 2] *= m * 0.97; }
    b[j] = clamp(b[j] * 1.05 + 4); b[j + 2] *= 0.95;
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
