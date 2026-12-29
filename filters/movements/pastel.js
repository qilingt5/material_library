import { clamp, parseColor, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, over, at3, tone, retone, blurBuf, gauss, flowField, lic, paperGrain, saturate, lerp3, hash, sstep, contours } from '../artkit.js';

export const name = 'pastel';
export const description = 'Soft pastel, from Rococo portraits to Degas: chalk dragged over the tooth of tinted paper in hatched, broken strokes, with powdery lights, rubbed-in darks and the sheet showing through.';
export const defaults = { sheet: '#8d8478', pressure: 1, strokes: 1, brightness: 1, seed: 22 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), t = tone(img, { median: 0.54 }), src = retone(img, t, 1.4), near = blurBuf(src, w, h, short / 210), far = blurBuf(src, w, h, short / 48), flow = flowField(t, w, h, short / 40), tooth = paperGrain(w, h, o.seed, Math.max(0.9, short / 620)), sheet = parseColor(o.sheet);
  const ang = new Float32Array(n), speck = new Float32Array(n); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, k = sstep(0.35, 0.75, flow.coherence[i]) * 0.8, base = 2.15 + (fbm(noise, x / (short * 0.35), y / (short * 0.35), 2) - 0.5) * 1.3; ang[i] = 0.5 * Math.atan2(Math.sin(2 * base) * (1 - k) + Math.sin(2 * flow.angle[i]) * k, Math.cos(2 * base) * (1 - k) + Math.cos(2 * flow.angle[i]) * k); speck[i] = hash(x, y, o.seed); }
  const st = lic(gauss(speck, w, h, Math.max(0.8, short / 420)), ang, w, h, short / 24); let m = 0, v = 0; for (let i = 0; i < n; i++) m += st[i]; m /= n; for (let i = 0; i < n; i++) v += (st[i] - m) ** 2; v = Math.sqrt(v / n) || 1;
  const dark = contours(t, w, h, { sigma: short / 260, amount: 15, sharp: 3, along: flow.angle, smooth: 8 }), b = newBuf(w, h, sheet);
  for (let i = 0; i < n; i++) {
    const s = clamp((st[i] - m) / v * 0.28 + 0.5, 0, 1), k = tooth[i]; over(b, i, sheet.map((q) => q + (k - 0.5) * 26), 1);
    over(b, i, lerp3(at3(far, i), sheet, 0.2), 0.62);                                       // rubbed underlayer
    const c0 = at3(near, i), jit = (s - 0.5) * 2, c = saturate(c0, 1.25 + 0.2 * jit).map((q, z) => q + jit * (z === 0 ? 20 : z === 2 ? -16 : 6)), lit = lerp3(c, [255, 250, 240], (0.1 + 0.3 * sstep(0.6, 1, t[i])) * o.brightness);
    const load = (0.44 + 0.42 * Math.abs(t[i] - 0.45) + (s - 0.5) * 0.75 * o.strokes) * o.pressure; over(b, i, lit, sstep(0, 0.22, load - (1 - k) * 0.72) * 0.94);
    if (s > 0.74 && t[i] > 0.5) over(b, i, [255, 250, 238], 0.4 * sstep(0.74, 0.95, s) * sstep(0.35, 0.6, k) * sstep(0.5, 0.85, t[i]));
    over(b, i, [48, 38, 46], clamp(dark[i], 0, 1) * 0.55 * sstep(0.28, 0.5, k + s * 0.2));
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
