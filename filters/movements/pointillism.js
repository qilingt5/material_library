import { clamp, rng, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, at3, tone, retone, blurBuf, scatter, ellipse, lab, gauss, relief, light } from '../artkit.js';

export const name = 'pointillism';
export const description = 'Neo-Impressionism (Seurat, Signac): small dots of pure pigment on white ground that mix in the eye. Each dot is one of a fixed set of unmixed colours, and complementary dots are scattered through to make the surface vibrate.';
export const defaults = { dot: 1, layers: 3, complement: 0.12, vivid: 1, seed: 29 };

const PURE = ['#15296b', '#1f56b0', '#3fa0d8', '#1d7a4e', '#6fb03c', '#d7dc3c', '#ffd21f', '#f58a1f', '#e0402a', '#c22a6b', '#6a3a94', '#fff6e0', '#2a2038', '#f2b7a0', '#ffe796', '#b9d9ef', '#cfe6b0', '#d9c2e6'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), t = tone(img, { median: 0.54 }), src = blurBuf(retone(img, t.map((v) => 0.08 + v * 0.88), 1.45), w, h, short / 420), pal = PURE.map(parseColor), L = pal.map((c) => lab(...c)), b = newBuf(w, h, [246, 240, 226]), hgt = new Float32Array(n), r0 = Math.max(1.5, short / 165) * o.dot;
  const debt = new Float32Array(Math.ceil(w / r0 / 3) * Math.ceil(h / r0 / 3) * 3), GW = Math.ceil(w / r0 / 3);
  for (let layer = 0; layer < o.layers; layer++) {
    const r = r0 * [1.25, 1, 0.78][Math.min(2, layer)];
    for (const [x, y] of scatter(w, h, r * 1.72, rand, 0.9)) {
      const i = (y | 0) * w + (x | 0), c = at3(src, i), g = (Math.min(Math.ceil(h / r0 / 3) - 1, (y / r0 / 3) | 0) * GW + Math.min(GW - 1, (x / r0 / 3) | 0)) * 3;
      // aim for the source colour plus what earlier dots in this neighbourhood still owe it
      const want = [c[0] + debt[g] * 0.8, c[1] + debt[g + 1] * 0.8, c[2] + debt[g + 2] * 0.8], q = lab(clamp(want[0]), clamp(want[1]), clamp(want[2])); q[1] *= 1.15 * o.vivid; q[2] *= 1.15 * o.vivid; let k = 0, best = Infinity;
      for (let p = 0; p < L.length; p++) { const d = (q[0] - L[p][0]) ** 2 * 1.1 + (q[1] - L[p][1]) ** 2 + (q[2] - L[p][2]) ** 2 + rand() * 170 + (p === 12 ? 420 : p === 11 ? 60 : 0); if (d < best) { best = d; k = p; } }
      let col = pal[k]; if (rand() < o.complement && k < 11) { const s = [255 - col[0], 255 - col[1], 255 - col[2]]; let bb = Infinity; for (let p = 0; p < 11; p++) { const d = (pal[p][0] - s[0]) ** 2 + (pal[p][1] - s[1]) ** 2 + (pal[p][2] - s[2]) ** 2; if (d < bb) { bb = d; col = pal[p]; } } }
      for (let z = 0; z < 3; z++) debt[g + z] = clamp((debt[g + z] + c[z] - col[z]) * 0.72, -120, 120);
      const tint = (rand() - 0.5) * 18; ellipse(w, h, x, y, r * (0.86 + rand() * 0.3), r * (0.74 + rand() * 0.25), rand() * 3.14, (j, a, u, v) => { over(b, j, [col[0] + tint, col[1] + tint, col[2] + tint], a * 0.96); hgt[j] = Math.max(hgt[j] * 0.6, a * (1 - 0.6 * (u * u + v * v))); });
    }
  }
  light(b, relief(gauss(hgt, w, h, 0.5), w, h, { depth: 0.9 }), 26);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
