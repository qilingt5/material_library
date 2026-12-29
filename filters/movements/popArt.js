import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, backdrop, contours, inkCoverage, samplePlane, sstep, hash } from '../artkit.js';

export const name = 'popArt';
export const description = 'Pop Art silkscreen (Warhol): the picture repeated in a grid, each panel in its own acid colourway of flat, slightly misregistered fields under a grainy black photographic screen. panels sets the grid, e.g. 1, 2 or 3.';
export const defaults = { panels: 2, register: 1, screen: 1, seed: 63 };

// ground, subject light, subject mid, accent, key
const WAYS = [['#f2559b', '#ffe14d', '#f7941d', '#2fb6e0', '#1a1420'], ['#28b7c9', '#ff7ab0', '#e5243b', '#ffe45c', '#141a2c'], ['#ffd21f', '#f7f0e4', '#7fd069', '#e5243b', '#23142e'], ['#e63a2e', '#7fe0d8', '#2d6fc4', '#ffc928', '#160f16'], ['#6f3fa8', '#ffb3c8', '#f2559b', '#b6e04a', '#120f22'], ['#49b85c', '#ffd9a8', '#ff7a3c', '#5a2fa0', '#0f1a18'], ['#1f56b4', '#ffe14d', '#3fc3d8', '#f2559b', '#100f1e'], ['#ff8f2b', '#c9f0ff', '#58a8f0', '#d61f69', '#1a1020'], ['#f7f0e4', '#ff6f91', '#28b7c9', '#ffd21f', '#1c1620']];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), N = clamp(Math.round(o.panels), 1, 5), bg = backdrop(img), hasBg = bg.share > 0.1, t = crispen(tone(img, { median: 0.5 }), w, h, short / 8, 1), f = short / 200 * N * 0.5, soft = gauss(t, w, h, short / 110), fine = gauss(t, w, h, Math.max(0.6, f * 0.8)), g = gauss(bg.ground, w, h, short / 90), key = contours(t, w, h, { sigma: short / 190 * Math.sqrt(N), amount: 15, sharp: 5, floor: 0.1 }), b = newBuf(w, h), cov = inkCoverage(w, h, o.seed, 0.32);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, px = Math.min(N - 1, Math.floor(x * N / w)), py = Math.min(N - 1, Math.floor(y * N / h)), id = py * N + px, W = WAYS[(id + Math.floor(o.seed)) % WAYS.length].map(parseColor), sx = (x * N) % w, sy = (y * N) % h, m = short / 85 * o.register * Math.sqrt(N), d1x = (hash(id, 1, o.seed) - 0.5) * m, d1y = (hash(id, 2, o.seed) - 0.5) * m, d2x = (hash(id, 3, o.seed) - 0.5) * m * 1.6, d2y = (hash(id, 4, o.seed) - 0.5) * m * 1.6;
    // three flat colour screens first, each printed a little off
    const back = hasBg ? samplePlane(g, w, h, sx + d1x, sy + d1y) : 0, a = samplePlane(soft, w, h, sx + d1x, sy + d1y), c2 = samplePlane(soft, w, h, sx + d2x, sy + d2y), aa = 0.02 * N; over(b, i, W[0], 1); over(b, i, W[1], hasBg ? 1 - sstep(0.42, 0.58, back) : sstep(0.62 - aa, 0.62 + aa, a)); const inside = hasBg ? 1 - sstep(0.4, 0.6, samplePlane(g, w, h, sx + d2x, sy + d2y)) : 1;
    over(b, i, W[2], inside * (sstep(0.22, 0.24 + aa, c2) - sstep(0.5 - aa, 0.5 + aa, c2)) * 0.96); over(b, i, W[3], inside * (1 - sstep(0.27 - aa, 0.27 + aa, c2)) * 0.96);
    // black photo screen: grainy threshold with a coarse ragged edge
    const wall = hasBg ? samplePlane(g, w, h, sx, sy) : 0, l = samplePlane(fine, w, h, sx, sy) + wall * 0.34, kn = samplePlane(key, w, h, sx, sy) * (1 - wall), gr = (hash(x, y, o.seed) - 0.5) * 0.24 + (hash(x >> 1, y >> 1, 7) - 0.5) * 0.18, k = Math.max(sstep(0.05, -0.05, l - 0.33 + gr), sstep(0.28, 0.6, kn + gr * 0.4)); over(b, i, W[4], clamp(k * (0.7 + 0.4 * cov[i]), 0, 1) * o.screen);
    if (N > 1) { const ex = Math.min(sx, w - sx) / N, ey = Math.min(sy, h - sy) / N, e = Math.min(px === 0 && sx < w / 2 ? 1e9 : px === N - 1 && sx > w / 2 ? 1e9 : ex, py === 0 && sy < h / 2 ? 1e9 : py === N - 1 && sy > h / 2 ? 1e9 : ey); if (e < short / 300) over(b, i, [246, 242, 232], 1); }
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
