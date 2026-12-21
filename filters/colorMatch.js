import { clamp, createImage } from './utils.js';

export const name = 'colorMatch';
export const description = 'Colour transfer: shifts the image so its colour mean and spread match a reference image (Reinhard method in Lab). Use it to make a set of assets feel like one family. Pass the reference as { width, height, data }.';
export const defaults = { reference: null, strength: 0.8, luminance: 0.6 };

const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
const gam = (v) => 255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - 0.055);
const f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116), fi = (t) => (t > 0.2069 ? t ** 3 : (t - 16 / 116) / 7.787);
export function rgbToLab(r, g, b) {
  const R = lin(r), G = lin(g), B = lin(b);
  const X = (0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047, Y = 0.2126 * R + 0.7152 * G + 0.0722 * B, Z = (0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883;
  return [116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))];
}
export function labToRgb(L, a, bb) {
  const fy = (L + 16) / 116, X = fi(fy + a / 500) * 0.95047, Y = fi(fy), Z = fi(fy - bb / 200) * 1.08883;
  return [gam(3.2406 * X - 1.5372 * Y - 0.4986 * Z), gam(-0.9689 * X + 1.8758 * Y + 0.0415 * Z), gam(0.0557 * X - 0.204 * Y + 1.057 * Z)];
}
function stats(img) {
  const { width: w, height: h, data: d } = img, n = w * h, step = Math.max(1, Math.floor(n / 40000));
  const m = [0, 0, 0], v = [0, 0, 0]; let c = 0;
  for (let i = 0; i < n; i += step) { const l = rgbToLab(d[i * 4], d[i * 4 + 1], d[i * 4 + 2]); for (let k = 0; k < 3; k++) m[k] += l[k]; c++; }
  for (let k = 0; k < 3; k++) m[k] /= c;
  for (let i = 0; i < n; i += step) { const l = rgbToLab(d[i * 4], d[i * 4 + 1], d[i * 4 + 2]); for (let k = 0; k < 3; k++) v[k] += (l[k] - m[k]) ** 2; }
  return { m, s: v.map((x) => Math.sqrt(x / c) || 1) };
}

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img, out = createImage(w, h);
  if (!o.reference) { out.data.set(s); return out; }
  const a = stats(img), b = stats(o.reference), amt = [o.strength * o.luminance, o.strength, o.strength];
  for (let i = 0; i < w * h; i++) {
    const j = i * 4, lab = rgbToLab(s[j], s[j + 1], s[j + 2]);
    const t = lab.map((v, k) => v + (((v - a.m[k]) * (b.s[k] / a.s[k]) + b.m[k]) - v) * amt[k]);
    const c = labToRgb(t[0], t[1], t[2]);
    out.data[j] = clamp(c[0]); out.data[j + 1] = clamp(c[1]); out.data[j + 2] = clamp(c[2]); out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
