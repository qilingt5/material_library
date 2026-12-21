import { clamp, createImage } from './utils.js';

export const name = 'adjust';
export const description = 'Basic tone and colour controls: levels, gamma, brightness, contrast, saturation, temperature/tint, plus an optional per-channel curve or 256-entry LUT.';
export const defaults = {
  blackPoint: 0, whitePoint: 255, gamma: 1,        // levels
  brightness: 0, contrast: 1, saturation: 1,       // brightness -100..100 (in 8-bit units), contrast/saturation multipliers
  temperature: 0, tint: 0,                         // -1..1: warm/cool, green/magenta
  curve: null,                                     // [[x,y],...] in 0..255, applied to all channels
  lut: null,                                       // Uint8Array(256) or {r,g,b} of Uint8Array(256)
};

/** Builds a 256-entry table from curve control points (monotone piecewise-linear). */
export function curveLut(points) {
  const p = [...points].sort((a, b) => a[0] - b[0]), lut = new Uint8ClampedArray(256);
  for (let x = 0; x < 256; x++) {
    let i = 1; while (i < p.length - 1 && p[i][0] < x) i++;
    const [x0, y0] = p[i - 1], [x1, y1] = p[i], t = x1 === x0 ? 0 : clamp((x - x0) / (x1 - x0), 0, 1);
    lut[x] = y0 + (y1 - y0) * t;
  }
  return lut;
}

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img;
  const out = createImage(w, h);
  const range = Math.max(1, o.whitePoint - o.blackPoint), ig = 1 / Math.max(0.01, o.gamma);
  const curve = o.curve ? curveLut(o.curve) : null;
  const lr = o.lut ? (o.lut.r || o.lut) : null, lg = o.lut ? (o.lut.g || o.lut) : null, lb = o.lut ? (o.lut.b || o.lut) : null;
  const shift = [o.temperature * 30 - o.tint * 8, o.tint * -18, -o.temperature * 30 - o.tint * 8];
  for (let i = 0; i < w * h; i++) {
    const j = i * 4;
    let c = [s[j], s[j + 1], s[j + 2]];
    for (let k = 0; k < 3; k++) c[k] = 255 * Math.pow(clamp((c[k] - o.blackPoint) / range, 0, 1), ig);
    const l = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    for (let k = 0; k < 3; k++) {
      let v = l + (c[k] - l) * o.saturation;
      v = (v - 128) * o.contrast + 128 + o.brightness + shift[k];
      v = clamp(v);
      if (curve) v = curve[Math.round(v)];
      if (lr) v = (k === 0 ? lr : k === 1 ? lg : lb)[Math.round(v)];
      out.data[j + k] = v;
    }
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply, curveLut };
