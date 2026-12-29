import { clamp, rampColor, makeNoise, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, crispen, gauss, backdrop, samplePlane, sstep, lerp3, over, contours, hash } from '../artkit.js';

export const name = 'vaporwave';
export const description = 'Vaporwave (2010s net art): the subject cast in pink-to-cyan plastic light before a sliced sunset and a neon perspective grid, with RGB split, tracking glitches and scan lines.';
export const defaults = { sun: true, grid: true, split: 1, scanlines: 0.6, glitch: 1, seed: 72 };

const SKIN = [[0, [26, 10, 58]], [0.22, [86, 26, 140]], [0.48, [232, 62, 168]], [0.72, [255, 158, 200]], [0.9, [150, 236, 246]], [1, [240, 255, 252]]], SKY = [[0, [22, 10, 62]], [0.4, [88, 28, 142]], [0.75, [236, 74, 158]], [1, [255, 172, 140]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), noise = makeNoise(o.seed, 256), bg = backdrop(img), hasBg = bg.share > 0.1, g = gauss(bg.ground, w, h, short / 260), t = gauss(crispen(tone(img, { median: 0.47 }), w, h, short / 8, 0.9), w, h, short / 520), key = contours(t, w, h, { sigma: short / 260, amount: 12, sharp: 4, floor: 0.12 }), b = newBuf(w, h), hz = h * 0.66, R = short * 0.33, cx = clamp(bg.cx, 0.35, 0.65) * w, cy = Math.min(hz - R * 0.45, Math.max(R * 1.05, bg.cy * h - short * 0.08)), a = parseColor('#ffe36e'), z0 = parseColor('#ff3f8e'), S = short / 150 * o.split;
  const scene = (x, y) => {
    let c; if (y < hz || !o.grid) { c = rampColor(SKY, clamp(y / hz, 0, 1)); if (hash(x | 0, y | 0, o.seed) > 0.9985 && y < hz * 0.6) c = [255, 240, 255]; if (o.sun) { const d = Math.hypot(x - cx, y - cy), v = (y - cy) / R, gap = v > -0.15 ? sstep(0.5 - (v + 0.15) * 0.3 - 0.06, 0.5 - (v + 0.15) * 0.3 + 0.02, Math.abs((((v + 0.15) * 7) % 1) - 0.5) * 1) : 0; if (d < R + 1) c = lerp3(c, lerp3(a, z0, clamp(v * 0.5 + 0.5, 0, 1)), sstep(R + 0.8, R - 0.8, d) * (1 - gap)); else c = lerp3(c, z0, Math.exp(-(d - R) / (short * 0.09)) * 0.35); } } else {
      const d = (y - hz) / (h - hz), depth = 1 / (d + 0.045), u = (x - w / 2) / short * depth * 1.25, v = depth * 1.15, lx = Math.abs(u - Math.round(u)) / depth * short / 1.25, ly = Math.abs(v - Math.round(v)) / (depth * depth) * (h - hz) / 1.15, e = Math.min(lx, ly); c = lerp3([20, 8, 52], [70, 18, 110], 1 - d); c = lerp3(c, [255, 92, 214], Math.exp(-e / (short * 0.009)) * 0.45); c = lerp3(c, [150, 246, 255], (1 - sstep(0.4, short / 520 + 1, e)) * clamp(d * 5 + 0.35, 0, 1)); c = lerp3(c, [255, 130, 190], Math.exp(-d * 24) * 0.8);
    } return c;
  };
  for (let y = 0; y < h; y++) {
    const band = Math.floor(y / (short * 0.018)), jump = noise(band * 1.7, 3) > 0.8 ? (noise(band * 2.3, 9) - 0.5) * short * 0.07 * o.glitch : 0;
    for (let x = 0; x < w; x++) {
      const i = y * w + x, px = x + jump, plane = (dx) => { const back = hasBg ? samplePlane(g, w, h, px + dx, y) : sstep(0.78, 0.9, samplePlane(t, w, h, px + dx, y)) * 0.35, l = samplePlane(t, w, h, px + dx, y); let c = rampColor(SKIN, clamp(l + (0.5 - y / h) * 0.12, 0, 1)); c = lerp3(c, [28, 8, 66], sstep(0.2, 0.7, samplePlane(key, w, h, px + dx, y)) * 0.55); return back > 0.004 ? lerp3(c, scene(x, y), sstep(0.35, 0.65, back)) : c; };
      const r = plane(-S), m = plane(0), v = plane(S), sc = 1 - o.scanlines * 0.26 * (0.5 + 0.5 * Math.cos(y * Math.PI * 2 / Math.max(3, short / 210))); over(b, i, [r[0] * sc + 6, m[1] * sc, v[2] * sc + 10], 1); if (jump && hash(x >> 2, y, 5) > 0.965) over(b, i, [190, 250, 255], 0.5);
    }
  }
  const glow = [0, 1, 2].map((z) => { const p = new Float32Array(w * h); for (let i = 0; i < p.length; i++) p[i] = Math.max(0, b[i * 3 + z] - 140); return gauss(p, w, h, short / 45); }); for (let i = 0; i < w * h; i++) for (let z = 0; z < 3; z++) b[i * 3 + z] += glow[z][i] * 0.3;
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
