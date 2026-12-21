import { createImage } from './utils.js';

export const name = 'pixelate';
export const description = 'Retro pixel-art mosaic with optional colour-level reduction.';
export const defaults = { blockSize: 0, levels: 0 }; // blockSize 0 = auto (~1/80 short side); levels 0 = keep all colours

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img;
  const bs = o.blockSize || Math.max(3, Math.round(Math.min(w, h) / 80));
  const out = createImage(w, h);
  const q = o.levels > 1 ? 255 / (o.levels - 1) : 0;
  for (let by = 0; by < h; by += bs) {
    for (let bx = 0; bx < w; bx += bs) {
      let r = 0, g = 0, b = 0, c = 0;
      const ye = Math.min(h, by + bs), xe = Math.min(w, bx + bs);
      for (let y = by; y < ye; y++) for (let x = bx; x < xe; x++) { const j = (y * w + x) * 4; r += s[j]; g += s[j + 1]; b += s[j + 2]; c++; }
      r /= c; g /= c; b /= c;
      if (q) { r = Math.round(r / q) * q; g = Math.round(g / q) * q; b = Math.round(b / q) * q; }
      for (let y = by; y < ye; y++) for (let x = bx; x < xe; x++) { const j = (y * w + x) * 4; out.data[j] = r; out.data[j + 1] = g; out.data[j + 2] = b; out.data[j + 3] = s[j + 3]; }
    }
  }
  return out;
}

export default { name, description, defaults, apply };
