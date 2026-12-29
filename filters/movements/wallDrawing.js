import { clamp, parseColor, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, crispen, gauss, stoneSurface, sstep, hash } from '../artkit.js';

export const name = 'wallDrawing';
export const description = 'Conceptual wall drawing (Sol LeWitt): the picture carried out by instruction. Straight lines in four directions, one colour each, are added module by module as the tone gets darker, on a white plaster wall.';
export const defaults = { modules: 40, colours: ['#e0ac00', '#1d49a0', '#c4241c', '#1c1c1e'], line: 1, seed: 67 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), noise = makeNoise(o.seed, 256), t = crispen(tone(img, { median: 0.5 }), w, h, short / 8, 1), M = short / o.modules, cell = gauss(t, w, h, M * 0.42), wall = stoneSurface(w, h, o.seed), cols = o.colours.map(parseColor), b = newBuf(w, h, [244, 241, 233]), P = Math.max(3.4, M / 4), DIR = [[0, 1], [1, 0], [0.7071, 0.7071], [-0.7071, 0.7071]];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, gx = Math.floor(x / M), gy = Math.floor(y / M), j = clamp(((gy + 0.5) * M) | 0, 0, h - 1) * w + clamp(((gx + 0.5) * M) | 0, 0, w - 1), d = clamp(1 - cell[j], 0, 1), g = (wall[i] - 0.5) * 13; b[i * 3] += g; b[i * 3 + 1] += g; b[i * 3 + 2] += g;
    // instruction: one more line direction for every quarter of darkness, closer together as it deepens
    for (let k = 0; k < 4; k++) {
      const need = [0.14, 0.3, 0.46, 0.6][k], a = clamp((d - need) / 0.3, 0, 1); if (a <= 0) continue; const [dx, dy] = DIR[k], wob = (noise(x / (short * 0.02) + k * 9, y / (short * 0.02)) - 0.5) * 0.7, u = (x * dx + y * dy + wob) / P, line = Math.floor(u), f = Math.abs(u - line - 0.5) * P, skip = a < 0.5 && line % 2 !== 0; if (skip) continue; const wd = Math.max(0.4, short / 1700) * o.line * (0.8 + 0.7 * a) * (0.8 + 0.4 * hash(line, k, o.seed)), press = 0.72 + 0.28 * noise((x * dy - y * dx) / 7, line * 3.3 + k); { const q = (1 - sstep(wd - 0.3, wd + 0.7, f)) * press; over(b, i, cols[k % cols.length], q * 0.72); stain(b, i, cols[k % cols.length], q * 0.4); }
    }
    if (d > 0.88) over(b, i, cols[cols.length - 1], (d - 0.88) * 3);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
