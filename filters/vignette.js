import { createImage, clamp, parseColor } from './utils.js';

export const name = 'vignette';
export const description = 'Soft darkened (or tinted) corners that draw the eye to the centre; useful behind login or title text.';
export const defaults = { strength: 0.6, radius: 0.75, softness: 0.55, color: '#000000' };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img;
  const out = createImage(w, h);
  const col = parseColor(o.color);
  const cx = w / 2, cy = h / 2, maxd = Math.hypot(cx, cy);
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const d = Math.hypot(x - cx, y - cy) / maxd;
      const t = clamp((d - o.radius * 0.5) / Math.max(0.01, o.softness), 0, 1);
      const k = t * t * (3 - 2 * t) * o.strength;
      const j = (y * w + x) * 4;
      out.data[j] = s[j] * (1 - k) + col[0] * k;
      out.data[j + 1] = s[j + 1] * (1 - k) + col[1] * k;
      out.data[j + 2] = s[j + 2] * (1 - k) + col[2] * k;
      out.data[j + 3] = s[j + 3];
    }
  }
  return out;
}

export default { name, description, defaults, apply };
