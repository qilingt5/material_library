import { clamp, createImage, luma, rng } from './utils.js';

export const name = 'sepia';
export const description = 'Classic warm sepia toning with adjustable strength, fade and grain.';
export const defaults = { strength: 1.0, fade: 0.12, grain: 0.08, seed: 2 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img;
  const out = createImage(w, h);
  const rand = rng(o.seed);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4, r = s[j], g = s[j + 1], b = s[j + 2];
    let sr = 0.393 * r + 0.769 * g + 0.189 * b, sg = 0.349 * r + 0.686 * g + 0.168 * b, sb = 0.272 * r + 0.534 * g + 0.131 * b;
    const n = (rand() - 0.5) * 60 * o.grain;
    sr = r + (sr - r) * o.strength; sg = g + (sg - g) * o.strength; sb = b + (sb - b) * o.strength;
    out.data[j] = clamp(sr * (1 - o.fade) + 40 * o.fade + n);
    out.data[j + 1] = clamp(sg * (1 - o.fade) + 32 * o.fade + n);
    out.data[j + 2] = clamp(sb * (1 - o.fade) + 24 * o.fade + n);
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
