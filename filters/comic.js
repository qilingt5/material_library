import { clamp, autoTone, createImage, toGray, blurPlane, sobel } from './utils.js';

export const name = 'comic';
export const description = 'Comic-book look: flat luminance bands with preserved hue and bold black ink outlines.';
export const defaults = { autoTone: true, levels: 5, saturation: 1.35, outline: 1.0, outlineThreshold: 60 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  if (o.autoTone) img = autoTone(img);
  const { width: w, height: h, data: s } = img;
  const edge = sobel(blurPlane(toGray(img), w, h, Math.max(1, Math.round(Math.min(w, h) / 350))), w, h);
  // thicken the ink line by dilating the edge map
  const r = Math.max(0, Math.round(Math.min(w, h) / 450 * o.outline));
  const ink = new Float32Array(w * h);
  const T = o.outlineThreshold;
  for (let i = 0; i < w * h; i++) ink[i] = clamp((edge[i] - T) / T, 0, 1);
  let thick = ink;
  if (r > 0) {
    thick = new Float32Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      let m = 0;
      for (let dy = -r; dy <= r; dy++) { const yy = y + dy; if (yy < 0 || yy >= h) continue;
        for (let dx = -r; dx <= r; dx++) { const xx = x + dx; if (xx < 0 || xx >= w) continue; const v = ink[yy * w + xx]; if (v > m) m = v; } }
      thick[y * w + x] = m;
    }
  }
  const out = createImage(w, h);
  const n = Math.max(2, Math.round(o.levels));
  for (let i = 0; i < w * h; i++) {
    const j = i * 4;
    const l = (0.2126 * s[j] + 0.7152 * s[j + 1] + 0.0722 * s[j + 2]) / 255;
    const q = (Math.min(n - 1, Math.floor(l * n)) + 0.5) / n;
    const base = Math.max(l * 255, 1);
    const k = 1 - thick[i];
    for (let c = 0; c < 3; c++) {
      const chroma = l * 255 + (s[j + c] - l * 255) * o.saturation;
      out.data[j + c] = clamp((chroma / base) * q * 255) * k;
    }
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
