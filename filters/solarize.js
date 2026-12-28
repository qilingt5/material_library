import { createImage } from './utils.js';

export const name = 'solarize';
export const description = "Darkroom inversion: 'solarize' flips only the tones above a threshold (surreal, metallic), 'negative' flips everything like a film negative.";
export const defaults = { mode: 'solarize', threshold: 128, strength: 1 };   // threshold is used by 'solarize'

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  if (o.mode !== 'solarize' && o.mode !== 'negative') throw new Error(`Unknown solarize mode "${o.mode}". Use solarize, negative`);
  const lut = new Uint8ClampedArray(256);
  for (let v = 0; v < 256; v++) lut[v] = o.mode === 'negative' || v >= o.threshold ? v + (255 - 2 * v) * o.strength : v;
  const { width: w, height: h, data: s } = img, out = createImage(w, h);
  for (let j = 0; j < w * h * 4; j += 4) {
    out.data[j] = lut[s[j]]; out.data[j + 1] = lut[s[j + 1]]; out.data[j + 2] = lut[s[j + 2]]; out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
