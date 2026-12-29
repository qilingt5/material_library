import { clamp, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, over, at3, tone, crispen, retone, sampleBuf, samplePlane, backdrop, rgbToHsv, hsvToRgb, paintLayers, relief, light, flowField, lumaAt, sstep } from '../artkit.js';

export const name = 'mannerism';
export const description = 'Mannerism (El Greco, Pontormo): figures drawn out upwards and twisted into a serpentine line, cold acid colours, flickering flame-like strokes and storm-dark surroundings.';
export const defaults = { stretch: 1, twist: 1, acid: 0.7, flicker: 1, seed: 31 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), bg = backdrop(img), t = crispen(tone(img, { median: 0.4 }), w, h, short / 9, 0.6), src = retone(img, t.map((v) => v * 0.86), 1.05), warped = new Float32Array(n * 3), cx = bg.cx * w, cy = bg.cy * h, k = 0.3 * o.stretch;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, u = (x - cx) / (w * 0.42), v = (y - cy) / h, core = Math.exp(-u * u);
    // narrow the subject and lift it, strongest on the axis; sway it in an S-curve
    const sway = Math.sin((v + 0.15) * 5.2) * short * 0.035 * o.twist * core, sx = cx + (x - cx) * (1 + k * 1.15 * core) + sway, sy = cy + (y - cy) * (1 - k * 0.42 * core) + Math.sin(u * 2.4 + v * 3) * short * 0.012 * o.twist;
    let c = sampleBuf(src, w, h, sx, sy); const l = samplePlane(t, w, h, sx, sy), [H, S, V] = rgbToHsv(...c), q = o.acid;
    // acid palette: warm lights go lemon and pink, greys turn steel blue, greens go cold
    const warm = H < 0.16 || H > 0.9 ? 1 : 0, cold = hsvToRgb(warm ? (l > 0.62 ? 0.155 : 0.97) : H > 0.2 && H < 0.45 ? H + 0.05 : H, clamp(S * 1.35 + 0.1, 0, 1), V), steel = hsvToRgb(0.6 - 0.05 * l, 0.42 * (1 - l) + 0.12, V);
    const mixS = clamp(1 - S * 2.6, 0, 1); for (let z = 0; z < 3; z++) { c[z] += (cold[z] - c[z]) * q * 0.55; c[z] += (steel[z] - c[z]) * q * mixS * 0.75; }
    const storm = fbm(noise, x / (short * 0.3) + v, y / (short * 0.5), 5), shade = 0.7 + 0.36 * core * Math.exp(-v * v * 2) + (storm - 0.5) * 0.7 * bg.ground[i]; for (let z = 0; z < 3; z++) warped[i * 3 + z] = clamp(((c[z] / 255 - 0.5) * 1.1 + 0.5) * 255 * shade);
  }
  const lum = new Float32Array(n), angle = new Float32Array(n); for (let i = 0; i < n; i++) lum[i] = lumaAt(warped, i) / 255; const flow = flowField(lum, w, h, short / 60);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, up = Math.PI / 2 + (fbm(noise, x / (short * 0.16), y / (short * 0.3), 3) - 0.5) * 2.4 + (x - cx) / w * 0.5, q = sstep(0.4, 0.8, flow.coherence[i]) * 0.85; angle[i] = 0.5 * Math.atan2(Math.sin(2 * up) * (1 - q) + Math.sin(2 * flow.angle[i]) * q, Math.cos(2 * up) * (1 - q) + Math.cos(2 * flow.angle[i]) * q); }
  const b = newBuf(w, h, [44, 34, 30]), hgt = new Float32Array(n); for (let i = 0; i < n; i++) over(b, i, at3(warped, i), 0.75);
  let s = o.seed * 7919 + 1; const rand = () => { s = (Math.imul(s, 1103515245) + 12345) >>> 0; return ((s >>> 8) & 0xffff) / 65536; };
  paintLayers(b, hgt, warped, w, h, { sizes: [short / 48, short / 95, short / 190], length: 5, angle, rand, bristle: 0.45 * o.flicker, alpha: 0.8, tolerance: 16, spacing: 0.7, colour: (c, r) => { const z = (r() - 0.5) * 26 * o.flicker; return [c[0] + z, c[1] + z, c[2] + z * 1.2]; } });
  light(b, relief(hgt, w, h, { depth: 0.8 }), 30);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
