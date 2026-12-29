import { clamp, makeNoise, fbm, luma } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, retone, over, at3, sstep, saturate, lerp3, blurBuf, canvasWeave, withLuma, lab } from '../artkit.js';

export const name = 'colorField';
export const description = 'Colour field painting (Rothko, Newman, Frankenthaler): the picture distilled into a few hovering, feather-edged blocks of its own colour, glazed in thin breathing layers. trace leaves a faint memory of the source.';
export const defaults = { blocks: 3, glow: 1, saturation: 1.35, trace: 0.16, seed: 61 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), noise = makeNoise(o.seed, 256), src = retone(img, tone(img, { median: 0.42 }), o.saturation), K = clamp(Math.round(o.blocks), 1, 6), rows = [], all = [0, 0, 0];
  // average colour per row, weighted towards the more colourful pixels so bands do not turn grey
  for (let y = 0; y < h; y++) { const m = [0, 0, 0]; let s = 0; for (let x = 0; x < w; x += 2) { const c = at3(src, y * w + x), k = 0.15 + (Math.max(...c) - Math.min(...c)) / 160; for (let z = 0; z < 3; z++) m[z] += c[z] * k; s += k; } rows.push(m.map((v) => v / s)); for (let z = 0; z < 3; z++) all[z] += rows[y][z] / h; }
  // cut the rows where neighbouring bands differ most
  const P = [[0, 0, 0, 0]]; for (let y = 0; y < h; y++) { const l = lab(...rows[y].map((v) => clamp(v))), p = P[y]; P.push([p[0] + l[0], p[1] + l[1], p[2] + l[2], p[3] + l[0] ** 2 + l[1] ** 2 + l[2] ** 2]); } const sse = (a, b) => { const m = b - a; return P[b][3] - P[a][3] - ((P[b][0] - P[a][0]) ** 2 + (P[b][1] - P[a][1]) ** 2 + (P[b][2] - P[a][2]) ** 2) / m; }, min = Math.max(1, Math.floor(h * 0.56 / K)); let cuts = [0, h];
  while (cuts.length <= K) { let best = null; for (let k = 0; k + 1 < cuts.length; k++) for (let y = cuts[k] + min; y <= cuts[k + 1] - min; y++) { const g = sse(cuts[k], cuts[k + 1]) - sse(cuts[k], y) - sse(y, cuts[k + 1]); if (!best || g > best.g) best = { g, y }; } if (!best) break; cuts = [...cuts, best.y].sort((a, b) => a - b); }
  const bands = cuts.slice(1).map((y1, k) => { const y0 = cuts[k], m = [0, 0, 0]; for (let y = y0; y < y1; y++) for (let z = 0; z < 3; z++) m[z] += rows[y][z] / (y1 - y0); return { y0: y0 / h, y1: y1 / h, c: saturate(m, 1.5) }; }), lum = bands.map((q) => luma(...q.c)), mean = lum.reduce((a, b) => a + b, 0) / lum.length;
  bands.forEach((q, k) => { q.c = withLuma(q.c, clamp(mean + (lum[k] - mean) * 1.7 + (k % 2 ? 10 : -4), 26, 226)).map((v) => clamp(v)); q.y0 = 0.055 + q.y0 * 0.89 + 0.011; q.y1 = 0.055 + q.y1 * 0.89 - 0.011; });
  const ground = withLuma(saturate(all, 1.5), clamp(mean * 0.72, 22, 170)).map((v) => clamp(v)), b = newBuf(w, h, ground), memory = blurBuf(src, w, h, short / 50), weave = canvasWeave(w, h, Math.max(2, short / 280));
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, u = x / w, v = y / h, cloud = fbm(noise, x / (short * 0.32), y / (short * 0.2), 4), brushy = fbm(noise, x / (short * 0.09), y / (short * 0.02), 3), wob = (fbm(noise, x / (short * 0.07), y / (short * 0.07) + 9, 4) - 0.5) * 0.05; let c = ground.map((q) => q * (0.86 + 0.26 * cloud));
    for (const q of bands) { const e = Math.min((u - 0.07) * w / short, (0.93 - u) * w / short, (v - q.y0) * h / short, (q.y1 - v) * h / short) + wob, a = sstep(-0.012, 0.055, e); if (a <= 0) continue; const inner = sstep(0, 0.26, e), l = q.c.map((z) => z * (0.84 + 0.18 * inner * o.glow + 0.2 * (cloud - 0.5) + 0.13 * (brushy - 0.5))); c = lerp3(c, l, a * (0.86 + 0.12 * inner)); }
    if (o.trace > 0) c = lerp3(c, withLuma(c, luma(...c) + (luma(...at3(memory, i)) - mean) * 0.55), o.trace * 1.6); const g = (weave[i] - 0.5) * 9; over(b, i, [c[0] + g, c[1] + g, c[2] + g], 1);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
