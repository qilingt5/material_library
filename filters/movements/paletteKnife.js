import { clamp, rng, makeNoise } from '../utils.js';
import { flatten, fromBuf, over, at3, tone, crispen, retone, blurBuf, scatter, flowField, relief, light, gauss, sstep } from '../artkit.js';

export const name = 'paletteKnife';
export const description = 'Palette-knife painting (de Staël, Riopelle, Auerbach): thick slabs of paint pressed on with a blade, flat and smeared in the middle with sharp ridges where the knife lifted, larger in calm areas and small around detail.';
export const defaults = { size: 1, thickness: 1, colour: 1.35, mix: 0.6, seed: 62 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), noise = makeNoise(o.seed, 256), t = crispen(tone(img, { median: 0.5 }), w, h, short / 9, 0.7), src = retone(img, t.map((v) => 0.05 + v * 0.9), o.colour), flow = flowField(t, w, h, short / 45), b = blurBuf(src, w, h, short / 40), hgt = new Float32Array(n);
  [short / 9, short / 17, short / 32, short / 58].forEach((size0, layer) => {
    const size = size0 * o.size, ref = blurBuf(src, w, h, size * 0.22), T = [-1, 34, 46, 56][layer];
    for (const [x, y] of scatter(w, h, size * [0.62, 0.62, 0.6, 0.6][layer], rand)) {
      const i = (y | 0) * w + (x | 0), c = at3(ref, i); if (T > 0 && Math.abs(c[0] - b[i * 3]) + Math.abs(c[1] - b[i * 3 + 1]) + Math.abs(c[2] - b[i * 3 + 2]) < T * (0.7 + rand() * 0.6)) continue;
      const a = flow.coherence[i] > 0.45 ? flow.angle[i] + (rand() - 0.5) * 0.3 : [0.35, -0.5, 1.4, 2.2][Math.floor(rand() * 4)] + (rand() - 0.5) * 0.5, L = size * (0.75 + rand() * 0.6), W = size * (0.3 + rand() * 0.26), ca = Math.cos(a), sa = Math.sin(a), R = Math.ceil(Math.hypot(L, W)) + 1, tint = (rand() - 0.5) * 26, seed = rand() * 900, ox = clamp(x - ca * L * 0.8, 0, w - 1), oy = clamp(y - sa * L * 0.8, 0, h - 1), second = at3(ref, (oy | 0) * w + (ox | 0));
      for (let yy = Math.max(0, (y | 0) - R); yy <= Math.min(h - 1, (y | 0) + R); yy++) for (let xx = Math.max(0, (x | 0) - R); xx <= Math.min(w - 1, (x | 0) + R); xx++) {
        const dx = xx - x, dy = yy - y, u = (dx * ca + dy * sa) / L, v = (-dx * sa + dy * ca) / W; if (Math.abs(v) > 1.05 || Math.abs(u) > 1.1) continue; const lane = noise(v * 7 + seed, u * 0.9 + 3), end = 0.86 + 0.24 * noise(v * 4 + seed, 7), start = -0.96 + 0.1 * noise(v * 3 + seed, 20); if (u > end || u < start || Math.abs(v) > 0.93 + 0.07 * noise(u * 3 + seed, 2)) continue;
        const j = yy * w + xx, dry = u > 0.35 ? sstep(0.2 + 0.7 * (1 - (u - 0.35) / 0.65), 0.16 + 0.7 * (1 - (u - 0.35) / 0.65), 1 - lane) : 1, streak = clamp((lane - 0.52) * 3 * o.mix, 0, 0.75) * sstep(-0.9, 0.3, -u + 0.2), al = u > 0.35 && lane < (u - 0.35) * 0.62 ? 0.12 : 0.97 - 0.06 * (1 - dry); over(b, j, [c[0] + (second[0] - c[0]) * streak + tint, c[1] + (second[1] - c[1]) * streak + tint, c[2] + (second[2] - c[2]) * streak + tint * 0.8], al);
        if (al > 0.5) hgt[j] = hgt[j] * 0.25 + (0.5 + 0.35 * lane * 0.5 + 0.9 * Math.exp(-((1 - Math.abs(v)) ** 2) * 90) + 1.1 * Math.exp(-((end - u) ** 2) * 160)) * Math.min(1.5, size / short * 22);
      }
    }
  });
  light(b, relief(gauss(hgt, w, h, 0.7), w, h, { depth: 0.75 * o.thickness }), 74);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
