import { clamp, rampColor, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, gauss, backdrop, stoneSurface, relief, sstep } from '../artkit.js';

export const name = 'basRelief';
export const description = 'Low relief carved in stone, as on Assyrian palace walls and Achaemenid stairways: form becomes real depth under raking light. material: limestone, alabaster, basalt, or board-marked concrete for a Brutalist wall.';
export const defaults = { material: 'limestone', depth: 1, angle: 225, chips: 0.5, seed: 8 };

const STONES = {
  limestone: [[0, [58, 46, 34]], [0.35, [142, 120, 92]], [0.6, [200, 180, 148]], [1, [252, 242, 218]]],
  alabaster: [[0, [64, 54, 50]], [0.35, [160, 146, 134]], [0.6, [216, 206, 194]], [1, [255, 253, 246]]],
  basalt: [[0, [8, 9, 11]], [0.4, [44, 46, 50]], [0.65, [88, 90, 94]], [1, [200, 202, 204]]],
  concrete: [[0, [44, 45, 46]], [0.4, [122, 122, 120]], [0.65, [168, 167, 163]], [1, [232, 231, 226]]],
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const ramp = STONES[o.material];
  if (!ramp) throw new Error(`Unknown material "${o.material}". Use ${Object.keys(STONES).join(', ')}`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.5 }), bg = backdrop(img), useBg = bg.share > 0.12 ? 1 : 0, surf = stoneSurface(w, h, o.seed), noise = makeNoise(o.seed, 256);
  const a = gauss(t, w, h, short / 420), m = gauss(t, w, h, short / 90), l = gauss(t, w, h, short / 26), g = gauss(bg.ground, w, h, short / 300), hgt = new Float32Array(n), board = Math.max(10, short / 14);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, fig = 1 - g[i] * useBg;
    // carved depth: fine detail, modelling and large masses are compressed separately, the way a sculptor flattens form
    let v = ((a[i] - m[i]) * 1.6 + (m[i] - l[i]) * 1.5 + l[i] * 0.5) * (0.25 + 0.75 * fig) + fig * 0.42;
    const chip = sstep(0.66, 0.74, fbm(noise, x / (short * 0.07), y / (short * 0.07), 5) * (0.8 + 0.35 * o.chips));
    v -= chip * 0.14 * o.chips; v += (surf[i] - 0.5) * (o.material === 'alabaster' ? 0.1 : 0.22);
    if (o.material === 'concrete') { const f = (x + Math.sin(y / short * 3) * 2) / board, e = Math.min(f - Math.floor(f), Math.ceil(f) - f) * board; v += (1 - sstep(0.5, 2.4, e)) * 0.1 + (fbm(noise, x / 2.2, y / (short * 0.2), 2) - 0.5) * 0.08; }
    hgt[i] = v;
  }
  const A = (o.angle * Math.PI) / 180, s1 = relief(hgt, w, h, { angle: A, depth: 6.5 * o.depth * short / 480 }), s2 = gauss(relief(gauss(hgt, w, h, short / 130), w, h, { angle: A, depth: 26 * o.depth * short / 480 }), w, h, 1), occ = gauss(hgt, w, h, short / 45), b = newBuf(w, h);
  for (let i = 0; i < n; i++) over(b, i, rampColor(ramp, clamp(0.56 + s1[i] * 0.36 + s2[i] * 0.3 + clamp(hgt[i] - occ[i], -0.4, 0.2) * 0.6 + (surf[i] - 0.5) * 0.3 + (a[i] - 0.5) * 0.12, 0, 1)), 1);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
