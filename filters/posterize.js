import { clamp, autoTone, createImage } from './utils.js';

export const name = 'posterize';
export const description = 'Posterisation: flattens tone into a few luminance bands while keeping hue, for a screen-print look.';
export const defaults = { autoTone: true, levels: 4, saturation: 1.25, contrast: 1.1 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  if (o.autoTone) img = autoTone(img);
  const { width: w, height: h, data: s } = img;
  const out = createImage(w, h);
  const n = Math.max(2, Math.round(o.levels));
  for (let i = 0; i < w * h; i++) {
    const j = i * 4;
    const l = (0.2126 * s[j] + 0.7152 * s[j + 1] + 0.0722 * s[j + 2]) / 255;
    const lc = clamp((l - 0.5) * o.contrast + 0.5, 0, 1);
    // quantise luminance to n bands (band centres), then rescale the pixel's colour to that luminance
    const q = Math.min(n - 1, Math.floor(lc * n)) / (n - 1);
    const base = Math.max(l * 255, 1);
    for (let c = 0; c < 3; c++) {
      const chroma = l * 255 + (s[j + c] - l * 255) * o.saturation;   // saturated version of the channel
      out.data[j + c] = clamp((chroma / base) * q * 255);
    }
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
