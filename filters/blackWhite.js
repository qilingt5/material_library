import { clamp, createImage, luma, rng } from './utils.js';

export const name = 'blackWhite';
export const description = 'Black-and-white conversion: luminance grayscale, high-contrast, or hard threshold, with optional film grain.';
export const defaults = {
  mode: 'luma',       // 'luma' | 'highContrast' | 'threshold'
  contrast: 1.0,      // 1 = unchanged; >1 stronger (used by luma/highContrast)
  brightness: 0,      // -255..255
  threshold: 128,     // used by 'threshold'
  grain: 0,           // 0..1 film grain amount
  seed: 1,
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: src } = img;
  const out = createImage(w, h);
  const rand = rng(o.seed);
  const contrast = o.mode === 'highContrast' ? Math.max(o.contrast, 1.8) : o.contrast;
  for (let i = 0; i < w * h; i++) {
    const j = i * 4;
    let v = luma(src[j], src[j + 1], src[j + 2]) + o.brightness;
    if (o.mode === 'threshold') {
      v = v >= o.threshold ? 255 : 0;
    } else {
      v = (v - 128) * contrast + 128;
      if (o.mode === 'highContrast') v = 255 / (1 + Math.exp(-(v - 128) / 28)); // S-curve
    }
    if (o.grain > 0) v += (rand() - 0.5) * 120 * o.grain;
    v = clamp(v);
    out.data[j] = out.data[j + 1] = out.data[j + 2] = v;
    out.data[j + 3] = src[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
