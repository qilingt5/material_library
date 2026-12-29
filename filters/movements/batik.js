import { clamp, parseColor, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, smoothLabels, borderDistance, crackle, canvasWeave, backdrop, sstep, lerp3 } from '../artkit.js';

export const name = 'batik';
export const description = 'Javanese wax-resist batik: indigo and soga-brown dye baths on cream cotton, outlines drawn in wax (left pale), rows of wax dots, kawung and parang filling motifs, and fine dye veins where the wax cracked.';
export const defaults = { motif: 1, crackle: 0.6, outline: 1, dyes: ['#141c33', '#27406b', '#7a4420', '#c08a4a', '#f1e3c2'], seed: 19 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, k = o.dyes.length, dyes = o.dyes.map(parseColor), bg = backdrop(img), t = gauss(crispen(tone(img, { median: 0.5 }), w, h, short / 8, 0.7), w, h, short / 200), raw = new Uint8Array(n);
  for (let i = 0; i < n; i++) raw[i] = clamp(Math.floor(t[i] * k), 0, k - 1);
  const labels = smoothLabels(raw, w, h, k, short / 200), d = borderDistance(labels, w, h), veins = crackle(w, h, short / 13, { seed: o.seed, width: 0.95, broken: 0.62 - o.crackle * 0.22, warp: 0.6 }), weave = canvasWeave(w, h, Math.max(1.6, short / 380)), noise = makeNoise(o.seed, 256), b = newBuf(w, h, dyes[k - 1]), wax = dyes[k - 1], lw = Math.max(1.1, short / 360) * o.outline, S = short / 11, P = short / 13;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, lb = labels[i], bath = 0.86 + 0.28 * fbm(noise, x / (short * 0.1), y / (short * 0.1), 4); let c = dyes[lb].map((v) => v * (lb === k - 1 ? 1 : bath)), m = 0, tint = wax;
    const inside = sstep(lw * 3.4, lw * 5, d[i]);
    if (o.motif > 0 && inside > 0) {
      if (lb <= 1) {
        if (bg.ground[i] > 0.5 || lb === 1) {                                            // kawung: four palm-fruit ovals around a point
          const u = (x + y) / 1.414 / S, v = (x - y) / 1.414 / S, fx = u - Math.round(u), fy = v - Math.round(v);
          for (const [a, q] of [[Math.abs(fx) - 0.27, fy], [Math.abs(fy) - 0.27, fx]]) { const r = Math.hypot(a / 0.2, q / 0.125); m = Math.max(m, 1 - sstep(0.09, 0.17, Math.abs(r - 0.9))); if (Math.abs(q) < 0.018 && Math.abs(a) < 0.1) m = 1; }
          if (Math.hypot(fx, fy) < 0.035) m = 1; tint = lb === 0 ? dyes[3] : wax;
        } else {                                                                         // rows of wax dots in the deepest dye
          const u = x / (short * 0.021), v = y / (short * 0.021) + (Math.floor(u) % 2) * 0.5; m = 1 - sstep(0.16, 0.27, Math.hypot(u - Math.floor(u) - 0.5, v - Math.floor(v) - 0.5)); tint = dyes[3];
        }
      } else if (lb === 2) {                                                            // parang: diagonal waves
        const u = (x + y) / P, v = (x - y) / P, f = u + 0.22 * Math.sin(v * 3.1), q = Math.abs(f - Math.round(f)); m = 1 - sstep(0.05, 0.1, q); m = Math.max(m, 1 - sstep(0.05, 0.1, Math.hypot(f - Math.floor(f) - 0.5, (v * 1.6 - Math.floor(v * 1.6) - 0.5) * 0.65))); tint = dyes[3];
      } else if (lb === 3) { const u = x / (short * 0.026) + Math.floor(y / (short * 0.026)) * 0.5, v = y / (short * 0.026); m = (1 - sstep(0.1, 0.2, Math.hypot(u - Math.floor(u) - 0.5, v - Math.floor(v) - 0.5))) * 0.8; tint = dyes[2]; }
      c = lerp3(c, tint, m * inside * 0.8 * Math.min(1, o.motif));
    }
    if (lb < k - 1 || d[i] > lw) c = lerp3(c, wax, 1 - sstep(lw * 0.75, lw * 1.35, d[i]));
    const q = Math.abs(d[i] - lw * 2.5); if (lb > 0 && lb < k - 1) c = lerp3(c, dyes[0], (1 - sstep(lw * 0.3, lw * 0.75, q)) * 0.55);                // second, darker line inside the wax line
    c = lerp3(c, dyes[lb > 1 ? 1 : 2], veins[i] * (lb >= 2 ? 0.62 : 0.4) * Math.min(1, o.crackle * 1.6)); over(b, i, c.map((v) => v * (0.9 + 0.16 * weave[i])), 1);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
