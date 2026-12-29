import { clamp, makeNoise, fbm, rampColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, gauss, paperGrain, sstep, edgeDistance, hash } from '../artkit.js';

export const name = 'cyanotype';
export const description = 'Cyanotype (Anna Atkins, 1843 onward): a continuous-tone Prussian-blue print on brushed-on emulsion, with ragged coating edges and watercolour-paper texture. photogram: true inverts it to a white shadow on blue.';
export const defaults = { photogram: false, brushEdge: true, contrast: 1.1, texture: 1, seed: 41 };

const BLUE = [[0, [8, 26, 62]], [0.28, [18, 62, 118]], [0.55, [66, 122, 172]], [0.8, [168, 200, 218]], [1, [242, 242, 230]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), noise = makeNoise(o.seed, 256), t = gauss(tone(img, { median: 0.46, contrast: o.contrast }), w, h, short / 620), grain = paperGrain(w, h, o.seed, 1.7), b = newBuf(w, h, [240, 236, 220]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, side = Math.min(x, w - 1 - x) < Math.min(y, h - 1 - y), along = side ? y : x, e = edgeDistance(x, y, w, h);
    // the coating brush leaves streaks that end at different lengths
    const streak = noise(along / (short * 0.006), side ? (x < w / 2 ? 3 : 9) : (y < h / 2 ? 15 : 21)), reach = o.brushEdge ? short * (0.026 + 0.05 * streak * fbm(noise, along / (short * 0.09), side ? 40 : 60, 3)) : -9, coat = sstep(reach - 1.5, reach + short * 0.007, e), thin = coat * (0.86 + 0.14 * sstep(reach, reach + short * 0.05, e));
    let v = o.photogram ? 1 - t[i] : t[i]; v = clamp(v + (grain[i] - 0.5) * 0.13 * o.texture + (fbm(noise, x / (short * 0.3), y / (short * 0.02), 3) - 0.5) * 0.08 + (hash(x, y, 3) - 0.5) * 0.03, 0, 1);
    over(b, i, b[i * 3] ? [240 + (grain[i] - 0.5) * 18, 236 + (grain[i] - 0.5) * 18, 220 + (grain[i] - 0.5) * 18] : [240, 236, 220], 1); over(b, i, rampColor(BLUE, v), thin);
    if (coat > 0.1 && coat < 0.95) over(b, i, [24, 74, 128], 0.35 * (1 - Math.abs(coat - 0.5) * 2));
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
