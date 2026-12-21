import { clamp, createImage, splitChannels, blurPlane } from './utils.js';

export const name = 'sharpen';
export const description = 'Unsharp-mask sharpening with radius, amount and a threshold that protects smooth areas from noise.';
export const defaults = { amount: 0.8, radius: 0, threshold: 3 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img;
  const radius = o.radius || Math.max(1, Math.round(Math.min(w, h) / 500));
  const blurred = splitChannels(img).map((p) => blurPlane(p, w, h, radius));
  const out = createImage(w, h);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4;
    for (let c = 0; c < 3; c++) {
      const d = s[j + c] - blurred[c][i];
      out.data[j + c] = Math.abs(d) < o.threshold ? s[j + c] : clamp(s[j + c] + d * o.amount);
    }
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
