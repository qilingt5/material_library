import { clamp, createImage } from './utils.js';

export const name = 'denoise';
export const description = 'Edge-preserving noise reduction (bilateral filter): smooths grain and JPEG noise while keeping edges.';
export const defaults = { radius: 2, range: 28, strength: 1 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img;
  const r = Math.max(1, Math.round(o.radius)), out = createImage(w, h);
  const spatial = new Float32Array((2 * r + 1) ** 2);
  for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) spatial[(dy + r) * (2 * r + 1) + dx + r] = Math.exp(-(dx * dx + dy * dy) / (2 * (r / 1.5) ** 2));
  const inv = 1 / (2 * o.range * o.range);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const j = (y * w + x) * 4;
    let sr = 0, sg = 0, sb = 0, sw = 0;
    for (let dy = -r; dy <= r; dy++) {
      const yy = clamp(y + dy, 0, h - 1);
      for (let dx = -r; dx <= r; dx++) {
        const k = (yy * w + clamp(x + dx, 0, w - 1)) * 4;
        const d = (s[k] - s[j]) ** 2 + (s[k + 1] - s[j + 1]) ** 2 + (s[k + 2] - s[j + 2]) ** 2;
        const wt = spatial[(dy + r) * (2 * r + 1) + dx + r] * Math.exp(-d * inv);
        sr += s[k] * wt; sg += s[k + 1] * wt; sb += s[k + 2] * wt; sw += wt;
      }
    }
    out.data[j] = s[j] + (sr / sw - s[j]) * o.strength; out.data[j + 1] = s[j + 1] + (sg / sw - s[j + 1]) * o.strength; out.data[j + 2] = s[j + 2] + (sb / sw - s[j + 2]) * o.strength; out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
