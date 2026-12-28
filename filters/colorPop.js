import { clamp, createImage, luma, parseColor, rgbToHsl } from './utils.js';

export const name = 'colorPop';
export const description = 'Selective colour: keeps one colour and turns the rest black-and-white. Guesses the subject\'s colour unless you pass `color`.';
export const defaults = {
  color: null,        // '#rrggbb' to keep; null = guess the subject's colour
  tolerance: 30,      // degrees of hue kept fully on each side
  softness: 20,       // degrees over which colour then fades out
  minChroma: 24,      // 0..255: pixels greyer than this have no reliable hue and are not kept
  boost: 1.15,        // saturation of the kept colour
  background: 0,      // 0..1 colour left in the rest
};

const chroma = (r, g, b) => Math.max(r, g, b) - Math.min(r, g, b);

/**
 * Hue (degrees) of the main subject's colour: the one with the most colour in it, where the middle of the frame counts
 * for more and colours that also fill the border (the backdrop) count for less.
 */
export function prominentHue(img, minChroma = defaults.minChroma) {
  const { width: w, height: h, data: s } = img, n = w * h, step = Math.max(1, Math.floor(n / 40000));
  const middle = new Float64Array(36), border = new Float64Array(36);
  for (let i = 0; i < n; i += step) {
    const j = i * 4, c = chroma(s[j], s[j + 1], s[j + 2]);
    if (c < minChroma || s[j + 3] <= 8) continue;
    const bin = Math.floor(rgbToHsl(s[j], s[j + 1], s[j + 2])[0] / 10) % 36;
    const d = Math.max(Math.abs(((i % w) + 0.5) / w - 0.5), Math.abs((Math.floor(i / w) + 0.5) / h - 0.5)) * 2;      // 0 centre .. 1 edge
    middle[bin] += c * (1 - d); if (d > 0.8) border[bin] += c;
  }
  const around = (bins, b) => { let v = 0; for (let k = -2; k <= 2; k++) v += bins[(b + k + 36) % 36] * (3 - Math.abs(k)); return v; };   // roughly the hue range that is kept
  let best = 0, score = -1;
  for (let b = 0; b < 36; b++) { const m = around(middle, b), v = m > 0 ? (m * m) / (m + around(border, b)) : 0; if (v > score) { score = v; best = b; } }
  return best * 10 + 5;
}

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img, out = createImage(w, h);
  const target = o.color ? rgbToHsl(...parseColor(o.color))[0] : prominentHue(img, o.minChroma);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4, r = s[j], g = s[j + 1], b = s[j + 2], l = luma(r, g, b);
    const d = Math.abs(((rgbToHsl(r, g, b)[0] - target + 540) % 360) - 180);           // shortest way round the wheel
    const near = 1 - clamp((d - o.tolerance) / Math.max(1, o.softness), 0, 1);
    const keep = near * clamp((chroma(r, g, b) - o.minChroma * 0.5) / Math.max(1, o.minChroma * 0.5), 0, 1);
    const k = o.background + (o.boost - o.background) * keep;
    out.data[j] = l + (r - l) * k; out.data[j + 1] = l + (g - l) * k; out.data[j + 2] = l + (b - l) * k;
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply, prominentHue };
