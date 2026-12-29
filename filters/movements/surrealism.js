import { clamp, makeNoise, fbm, rampColor } from '../utils.js';
import { kuwahara } from '../oilpaint.js';
import { flatten, fromBuf, toBuf, over, at3, tone, retone, gauss, backdrop, sampleBuf, samplePlane, sstep, lerp3, withLuma, saturate, lumaAt } from '../artkit.js';

export const name = 'surrealism';
export const description = 'Surrealism (Dalí, Tanguy): the subject softens and drips like warm wax onto an endless plain under a glassy gradient sky, throwing a long evening shadow.';
export const defaults = { melt: 1, dream: 1, shadow: 1, horizon: 0.66, seed: 57 };

const SKY = [[0, [34, 78, 120]], [0.45, [112, 158, 176]], [0.8, [236, 206, 150]], [1, [250, 226, 176]]], LAND = [[0, [214, 170, 104]], [0.35, [176, 122, 66]], [1, [84, 52, 34]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), bg = backdrop(img), hasBg = bg.share > 0.12, t = tone(img, { median: 0.48 }), src = toBuf(kuwahara(fromBuf(retone(img, t.map((v) => 0.03 + v * 0.95), 1.2), w, h), Math.max(1, Math.round(short / 230)))), g = gauss(bg.ground, w, h, short / 220), b = new Float32Array(n * 3), mask = new Float32Array(n), col = new Float32Array(n * 3), hz = h * o.horizon;
  // every column sags by its own amount; a few run far down as drips
  const sag = new Float32Array(w); for (let x = 0; x < w; x++) { const u = x / (short * 0.085) + 0.3 * noise(x / (short * 0.2), 9), cell = Math.floor(u), f = u - cell, tall = noise(cell * 3.3, 7), drip = tall > 0.52 ? sstep(0.12, 0.42, f) * (1 - sstep(0.58, 0.88, f)) * (tall - 0.3) * 1.9 : 0; sag[x] = short * (0.055 * fbm(noise, x / (short * 0.22), 2, 2) + 0.2 * drip) * o.melt; }
  const soft = new Float32Array(w); for (let x = 0; x < w; x++) { let s = 0, m = 0; const K = Math.max(2, Math.round(short / 150)); for (let k = -K; k <= K; k++) { const q = x + k; if (q >= 0 && q < w) { s += sag[q]; m++; } } soft[x] = s / m; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, low = sstep(bg.cy - 0.1, bg.cy + 0.42, y / h), sway = Math.sin(y / (short * 0.21) + x / (short * 0.6)) * short * 0.02 * o.melt * sstep(0.2, 0.9, y / h), sy = y - soft[x] * (0.02 + 1.15 * low * low), sx = x + sway, c = sampleBuf(src, w, h, sx, sy); mask[i] = hasBg ? 1 - samplePlane(g, w, h, sx, sy) : 1; col[i * 3] = c[0]; col[i * 3 + 1] = c[1]; col[i * 3 + 2] = c[2];
  }
  const gloss = gauss(t, w, h, short / 40), foot = hz + short * 0.02;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x; let c;
    if (hasBg) {
      if (y < hz) { c = rampColor(SKY, Math.pow(y / hz, 1.3)); const cl = fbm(noise, x / (short * 0.7), y / (short * 0.09) + 30, 4); c = lerp3(c, [255, 240, 214], sstep(0.56, 0.78, cl) * 0.4 * (y / hz)); } else { const d = (y - hz) / (h - hz); c = rampColor(LAND, d); const r = fbm(noise, (x - w / 2) / (short * (0.02 + d * 0.3)), 40 / (d + 0.08), 3); c = c.map((v) => v * (0.93 + 0.14 * r)); }
      const hill = hz - short * 0.03 * Math.max(0, fbm(noise, x / (short * 0.3) + 60, 1, 3) - 0.42) * 5; if (y < hz && y > hill) c = lerp3([116, 126, 140], c, 0.35);
      if (y > foot && o.shadow > 0) { const d = y - foot, s = samplePlane(mask, w, h, x - d * 1.7, foot - d * 0.55 - short * 0.03); c = lerp3(c, [50, 30, 34], s * 0.62 * o.shadow * (1 - 0.45 * d / (h - foot + 1))); }                    // long cast shadow
      c = lerp3(c, at3(src, i), 1 - o.dream);
    } else c = lerp3(at3(col, i), rampColor(SKY, y / h), 0.18 * o.dream);
    let v = at3(col, i); const l = lumaAt(v, 0) / 255; v = saturate(v, 1.12); v = lerp3(v, withLuma([232, 176, 112], l * 255), 0.2 * o.dream); v = v.map((q) => q + clamp((l - gloss[i]) * 60, -16, 30)); v = lerp3(v, [255, 250, 236], sstep(0.88, 1, l) * 0.35); const q = lerp3(c, v, mask[i]); b[i * 3] = q[0]; b[i * 3 + 1] = q[1]; b[i * 3 + 2] = q[2]; if (hasBg && mask[i] > 0.1 && mask[i] < 0.9) over(b, i, [70, 44, 36], 0.22);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
