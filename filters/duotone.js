import { createImage, luma, parseColor, clamp } from './utils.js';

export const name = 'duotone';
export const description = 'Two-colour gradient map: shadows and highlights are mapped to colours of your choice (brand colours, for example).';
export const defaults = { shadow: '#14213d', highlight: '#fca311', contrast: 1.1 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const a = parseColor(o.shadow), b = parseColor(o.highlight);
  const { width: w, height: h, data: s } = img;
  const out = createImage(w, h);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4;
    const t = clamp(((luma(s[j], s[j + 1], s[j + 2]) / 255) - 0.5) * o.contrast + 0.5, 0, 1);
    out.data[j] = a[0] + (b[0] - a[0]) * t;
    out.data[j + 1] = a[1] + (b[1] - a[1]) * t;
    out.data[j + 2] = a[2] + (b[2] - a[2]) * t;
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
