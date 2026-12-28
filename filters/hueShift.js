import { clamp, createImage, rgbToHsl, hslToRgb } from './utils.js';

export const name = 'hueShift';
export const description = 'Rotates every hue around the colour wheel, with saturation, vibrance (boosts muted colours more than vivid ones) and lightness controls.';
export const defaults = { hue: 60, saturation: 1, vibrance: 0, lightness: 0 };   // hue in degrees; vibrance and lightness -1..1

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img, out = createImage(w, h);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4;
    let [hh, ss, ll] = rgbToHsl(s[j], s[j + 1], s[j + 2]);
    ss = clamp(ss * o.saturation * (1 + o.vibrance * (1 - ss)), 0, 1);
    ll = clamp(o.lightness >= 0 ? ll + (1 - ll) * o.lightness : ll * (1 + o.lightness), 0, 1);
    const c = hslToRgb(hh + o.hue, ss, ll);
    out.data[j] = c[0]; out.data[j + 1] = c[1]; out.data[j + 2] = c[2]; out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
