import { clamp, rampColor, rng, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, gauss, crispen, percentile, voronoi, hash, sstep } from '../artkit.js';

export const name = 'emberGlow';
export const description = 'Lit only by fire: the brightest area burns out to white and throws orange light that dies away fast, the half-tones break into glowing rose and violet coals with sparks, and everything else sinks into black.';
export const defaults = { fire: 1, reach: 1, coals: 1, violet: 1, grit: 1, sparks: 1, smoke: 1, dark: 1, grain: 1, seed: 31 };

/** Brightness -> colour, measured on a photograph of open fire (FIRE) and of glowing charcoal (COAL, VIOLET). */
const FIRE = [[0, [4, 2, 2]], [0.045, [24, 9, 6]], [0.085, [44, 15, 9]], [0.14, [79, 25, 12]], [0.22, [126, 41, 15]], [0.35, [180, 72, 24]], [0.53, [228, 116, 42]], [0.72, [251, 176, 72]], [0.88, [255, 232, 160]], [1, [255, 255, 248]]];
const COAL = [[0, [4, 2, 4]], [0.045, [21, 8, 12]], [0.085, [40, 15, 21]], [0.14, [74, 22, 34]], [0.22, [122, 35, 52]], [0.35, [180, 54, 78]], [0.53, [232, 92, 112]], [0.72, [250, 158, 152]], [1, [255, 236, 222]]];
const VIOLET = [[0, [4, 2, 4]], [0.045, [20, 8, 14]], [0.085, [38, 14, 25]], [0.14, [72, 21, 42]], [0.22, [120, 33, 68]], [0.35, [180, 51, 100]], [0.53, [231, 90, 136]], [0.72, [250, 158, 178]], [1, [255, 236, 232]]];
const table = (stops) => Array.from({ length: 512 }, (_, k) => rampColor(stops, k / 511));
const TF = table(FIRE), TC = table(COAL), TV = table(VIOLET);

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, n = w * h, short = Math.min(w, h), t = crispen(tone(img, { median: 0.36, mix: 0.3 }), w, h, short / 40, 0.6), b = newBuf(w, h, [0, 0, 0]);

  // the fire is the brightest area of the picture; its light is the sum of a tight, a middle and a wide glow
  const soft = gauss(t, w, h, short / 110), top = percentile(soft, 0.995), from = percentile(soft, 0.93), core = soft.map((v) => sstep(from, Math.max(from + 0.02, top), v) ** 1.8);
  const light = new Float32Array(n);
  for (const [s, k] of [[40, 0.34], [13, 0.4], [5, 0.5]]) { const g = gauss(core, w, h, short * o.reach / s), m = Math.max(1e-4, percentile(g, 0.998)); for (let i = 0; i < n; i++) light[i] += k * g[i] / m; }

  // coals: irregular lumps in two sizes. Most are burnt out, a few are hot, and they gather in drifting beds
  const noise = makeNoise(o.seed, 256), px = Math.max(1, short / 640), size = Math.max(3, short / 88);
  const warp = (x, y) => [(noise(x / size * 0.5, y / size * 0.5) - 0.5) * size * 0.9 + (noise(x / size * 2, y / size * 2) - 0.5) * size * 0.28, (noise(x / size * 0.5 + 40, y / size * 0.5 + 80) - 0.5) * size * 0.9 + (noise(x / size * 2 + 9, y / size * 2 + 5) - 0.5) * size * 0.28];
  const lumps = (s, seed) => {
    const c = voronoi(w, h, s, { jitter: 1, seed, warp }), p = new Float32Array(n);
    for (let i = 0; i < n; i++) { const a = hash(c.id[i], 3, seed); p[i] = (0.1 + 2.6 * a ** 3.6) * sstep(-0.04, 0.3, c.edge[i] / s) * (0.5 + 0.75 * clamp(1 - c.d1[i] / (0.8 * s), 0, 1)); }
    return gauss(p, w, h, px * 0.7);
  };
  const big = lumps(size, o.seed + 1), little = lumps(Math.max(2, size * 0.5), o.seed + 2), beds = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, v = t[i], F = Math.min(1.25, light[i]) * o.fire, nx = x / short, ny = y / short;
    const mixed = sstep(0.4, 0.6, noise(nx * 6 + 3, ny * 6 + 9)), heat = big[i] + (little[i] - big[i]) * mixed, bed = beds[i] = sstep(0.4, 0.66, fbm(noise, nx * 2.9 + 7, ny * 2.9 + 3, 4)), away = 1 - sstep(0.2, 0.75, F), g = o.grit * (0.35 + 0.65 * bed);
    const coal = o.coals * 0.5 * v ** 1.7 * (0.07 + 0.93 * bed) * (1 - g + g * 1.75 * heat) * (0.12 + 0.88 * away);
    const crumb = 1 + o.grit * 0.34 * (clamp(heat, 0, 1.4) - 0.6) * (1 - core[i]), burn = v ** 1.7 * F * 0.72 * crumb + core[i] * v * 0.62 * F;
    const rest = 0.05 * v * (1.9 - o.dark) + (1 - o.dark) * 0.3 * v ** 1.4, L = clamp(burn + coal + rest, 0, 1), share = burn / (burn + coal + 0.3 * rest + 1e-5), ripe = Math.max(share, 0.6 * sstep(0.3, 0.62, coal));
    const vio = clamp(o.violet * 0.6 * sstep(0.44, 0.66, fbm(noise, nx * 1.5 + 31, ny * 1.5 + 17, 2)), 0, 1), q = Math.round(L * 511), f = TF[q], c = TC[q], u = TV[q];
    // smoke drifts through the dark, mostly near the light
    const haze = o.smoke * 0.17 * sstep(0.38, 0.85, fbm(noise, nx * 2.3 + ny * 0.9, ny * 1.5 + 50, 4)) * (1 - 0.6 * y / h) * (0.3 + Math.min(1, light[i] * 1.5)) * (1 - L), gr = (hash(x, y, o.seed + 2) - 0.5) * 9 * o.grain * (0.35 + 0.65 * (1 - L));
    for (let z = 0; z < 3; z++) { let p = c[z] + (u[z] - c[z]) * vio; p += (f[z] - p) * ripe; p += [150, 92, 70][z] * haze; b[i * 3 + z] = clamp(p + gr); }
  }

  // sparks: small round points of light, mostly among the coals
  const R = rng(o.seed + 9), area = n / (short * short);
  for (let k = Math.round(900 * o.sparks * area); k > 0; k--) {
    const x = R() * w, y = R() * h, size2 = Math.max(0.55, short * (0.0007 + 0.0015 * R() ** 4)), power = 0.35 + 0.65 * R(), keep = R(), i = (y | 0) * w + (x | 0);
    if (keep > (0.06 + 0.94 * beds[i]) * sstep(0.15, 0.6, t[i])) continue;
    const q = Math.ceil(size2 * 3);
    for (let yy = Math.max(0, Math.round(y) - q); yy <= Math.min(h - 1, Math.round(y) + q); yy++) for (let xx = Math.max(0, Math.round(x) - q); xx <= Math.min(w - 1, Math.round(x) + q); xx++) {
      const a = power * Math.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * size2 * size2)), m = (yy * w + xx) * 3;
      b[m] += (255 - b[m]) * a; b[m + 1] += (204 - b[m + 1]) * a; b[m + 2] += (184 - b[m + 2]) * a;
    }
  }

  // light spills over edges, as in a lens
  const hot = new Float32Array(n); for (let i = 0; i < n; i++) hot[i] = clamp((b[i * 3] + b[i * 3 + 1] + b[i * 3 + 2] - 420) / 345, 0, 1);
  const near = gauss(hot, w, h, short / 70), wide = gauss(hot, w, h, short / 16);
  for (let i = 0; i < n; i++) { const g = o.fire * (0.22 * near[i] + 0.26 * wide[i]); for (let z = 0; z < 3; z++) b[i * 3 + z] += (255 - b[i * 3 + z]) * clamp(g * [1, 0.5, 0.18][z], 0, 1); }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
