import { clamp, makeNoise, fbm } from '../utils.js';
import { kuwahara } from '../oilpaint.js';
import { flatten, fromBuf, newBuf, over, stain, tone, gauss, contours, flowField, lic, backdrop, paperGrain, samplePlane, sstep, hash, line } from '../artkit.js';

export const name = 'inkWash';
export const description = 'East Asian ink painting (shuimo, sumi-e): graded ink washes that bleed into absorbent paper, dry-brush streaks in the darks, few decisive contours, open paper instead of a background, and a red seal.';
export const defaults = { bleed: 1, dry: 0.6, contour: 1, emptiness: 0.85, tint: 0, seal: true, seed: 12 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), bg = backdrop(img), paper = paperGrain(w, h, o.seed, 1.5);
  const t = tone(kuwahara(img, Math.max(2, Math.round(short / 130))), { median: 0.55 }), warped = new Float32Array(n), amp = o.bleed * short * 0.016;
  const empty = gauss(bg.ground, w, h, short / 34), soft = gauss(t, w, h, short / 110);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {                       // washes wander outwards along the fibres
    const k = short * 0.035, dx = (fbm(noise, x / k, y / k, 4) - 0.5) * 2 * amp, dy = (fbm(noise, x / k + 31, y / k + 7, 4) - 0.5) * 2 * amp;
    warped[y * w + x] = samplePlane(soft, w, h, x + dx, y + dy);
  }
  const flow = flowField(t, w, h, short / 55), speck = new Float32Array(n); for (let i = 0; i < n; i++) speck[i] = hash(i % w, (i / w) | 0, o.seed);
  const streak = lic(gauss(speck, w, h, 0.7), flow.angle, w, h, short / 26), ink = contours(t, w, h, { sigma: short / 260, amount: 15, sharp: 4, along: flow.angle, smooth: short / 90 }), b = newBuf(w, h, [246, 241, 229]), wet = gauss(warped, w, h, short / 40);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, d = clamp(1 - warped[i], 0, 1), open = 1 - empty[i] * o.emptiness;
    stain(b, i, [226, 214, 190], (paper[i] - 0.3) * 0.5);
    // five shades of ink, each with a slightly darker drying line at its edge
    const q = Math.pow(d, 1.25) * 5, f = q - Math.floor(q), step = (Math.floor(q) + sstep(0.3, 0.7, f)) / 5, rim = Math.exp(-((f - 0.36) ** 2) / 0.006) * 0.07 * (q > 0.6 ? 1 : 0);
    const pool = clamp((wet[i] - warped[i]) * 1.6, 0, 0.3) * 0.5, mott = (fbm(noise, x / (short * 0.06), y / (short * 0.06), 4) - 0.5) * 0.24 * (1 - Math.abs(step - 0.5));
    let a = (step * 0.9 + rim + pool + mott * step * 2) * open;
    const gap = sstep(0.52, 0.58, streak[i] + (paper[i] - 0.5) * 0.12) * sstep(0.5, 0.85, step) * o.dry; a *= 1 - gap * 0.62;
    a = Math.max(a, clamp(ink[i] * 1.15, 0, 1) * o.contour * (1 - empty[i] * 0.6) * (0.65 + 0.35 * sstep(0.36, 0.5, streak[i] + (1 - paper[i]) * 0.2)));
    const j = i * 4, k = o.tint; over(b, i, [28 + (img.data[j] * 0.7 - 28) * k, 27 + (img.data[j + 1] * 0.7 - 27) * k, 30 + (img.data[j + 2] * 0.7 - 30) * k], clamp(a, 0, 0.96));
  }
  if (o.seal) {                                                                     // carved name seal, in whichever lower corner is emptier
    const s = short * 0.066, left = empty[Math.floor(h * 0.88) * w + Math.floor(w * 0.1)] >= empty[Math.floor(h * 0.88) * w + Math.floor(w * 0.9)], x0 = left ? short * 0.06 : w - short * 0.06 - s, y0 = h - short * 0.06 - s, cut = new Float32Array(n), put = (i, a) => { cut[i] = Math.max(cut[i], a); };
    for (const [a, c, e, g] of [[0.2, 0.2, 0.8, 0.2], [0.5, 0.2, 0.5, 0.8], [0.2, 0.42, 0.8, 0.42], [0.2, 0.42, 0.2, 0.62], [0.8, 0.42, 0.8, 0.62], [0.2, 0.62, 0.8, 0.62], [0.26, 0.82, 0.74, 0.82]]) line(w, h, x0 + a * s, y0 + c * s, x0 + e * s, y0 + g * s, s * 0.075, put);
    for (let y = Math.max(0, Math.floor(y0)); y < Math.min(h, y0 + s); y++) for (let x = Math.max(0, Math.floor(x0)); x < Math.min(w, x0 + s); x++) { const i = y * w + x; over(b, i, [186, 40, 28], (1 - cut[i]) * (0.72 + 0.3 * sstep(0.3, 0.45, paper[i])) * 0.94); }
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
