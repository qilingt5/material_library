import { clamp, makeNoise, fbm, rampColor } from '../utils.js';
import { kuwahara } from '../oilpaint.js';
import { flatten, fromBuf, toBuf, over, stain, at3, tone, crispen, retone, gauss, blurBuf, backdrop, crackle, sstep, lerp3, withLuma, saturate, lumaAt } from '../artkit.js';

export const name = 'sfumato';
export const description = 'High Renaissance sfumato (Leonardo): edges melt into smoke, umber shadows flow together, light falls softly on the subject, distance turns blue-green, all under aged amber varnish with fine craquelure.';
export const defaults = { smoke: 1, varnish: 0.6, distance: 0.6, craquelure: 0.5, seed: 16 };

const GLAZE = [[0, [20, 14, 10]], [0.25, [62, 42, 24]], [0.5, [138, 102, 60]], [0.75, [212, 176, 118]], [1, [252, 234, 192]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = crispen(tone(img, { median: 0.4 }), w, h, short / 9, 0.7), lit = fromBuf(retone(img, t, 0.95), w, h), fine = toBuf(kuwahara(lit, Math.max(1, Math.round(short / 260)))), a = blurBuf(fine, w, h, short / 200), m = blurBuf(fine, w, h, short / 60), l = blurBuf(fine, w, h, short / 18), bg = backdrop(img), far = gauss(bg.ground, w, h, short / 25), noise = makeNoise(o.seed, 256), net = crackle(w, h, short / 34, { seed: o.seed, width: 0.75, broken: 0.6 - o.craquelure * 0.2, warp: 0.2 }), b = new Float32Array(n * 3);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, L = lumaAt(m, i) / 255, dark = 1 - sstep(0.08, 0.5, L), s = o.smoke;
    // the darker the passage, the more its edges dissolve; a wide glow lifts the lights
    let c = lerp3(at3(fine, i), at3(a, i), 0.55 * s); c = lerp3(c, at3(m, i), (0.18 + 0.5 * dark) * s); const g = at3(l, i); c = c.map((v, k) => 255 - (255 - v) * (255 - g[k] * 0.2 * s) / 255);
    let v = lumaAt(c, 0) / 255; v = clamp(v * (0.72 + 0.4 * sstep(0.1, 0.7, v)) - 0.02, 0, 1);
    const cx = (x / w - bg.cx), cy = (y / h - bg.cy + 0.08), pool = Math.exp(-(cx * cx * 3.2 + cy * cy * 2.4)); v *= 0.62 + 0.46 * pool;
    c = lerp3(withLuma(saturate(c, 0.8).map((q) => Math.max(0, q)), v * 255), rampColor(GLAZE, v), 0.55);
    const haze = far[i] * o.distance * (0.5 + 0.5 * fbm(noise, x / (short * 0.4), y / (short * 0.15), 3)); c = lerp3(c, withLuma([104, 134, 126], v * 215 + 24), haze * 0.6);
    b[i * 3] = c[0]; b[i * 3 + 1] = c[1]; b[i * 3 + 2] = c[2]; stain(b, i, [246, 210, 136], o.varnish * (0.6 + 0.4 * fbm(noise, x / (short * 0.5), y / (short * 0.5) + 9, 3))); over(b, i, [30, 20, 12], net[i] * 0.34);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
