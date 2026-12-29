import { clamp, parseColor, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, retone, flatShapes, borderDistance, gauss, backdrop, contours, ellipse, fillPoly, scatter, sstep, hash } from '../artkit.js';

export const name = 'memphis';
export const description = 'Memphis Group (Sottsass, du Pasquier, 1981): flat candy colours and black outlines, areas filled with squiggle, terrazzo, stripe and dot laminates, hard offset shadows and floating confetti geometry.';
export const defaults = { patterns: true, confetti: 1, outline: 1, colours: ['#1a1a1e', '#ff6f61', '#ffd23f', '#3bceac', '#4d7cff', '#ff9ecb', '#f8f4e8', '#7a4fd0', '#ffb27a', '#b8e8f0'], seed: 71 };

/** Laminate patterns: true where the second colour shows. p = pattern pitch in pixels. */
const PATTERNS = [
  (x, y, p) => { const row = Math.floor(y / p), u = x + (row % 2) * p * 1.1, c = Math.floor(u / (p * 2.2)), dx = u - (c + 0.5) * p * 2.2, dy = y - (row + 0.5) * p; return Math.abs(dx) < p * 0.72 && Math.abs(dy - Math.sin((dx / p) * 6.5) * p * 0.17) < p * 0.115; },       // bacterio squiggles
  (x, y, p) => { const q = (x + y) / (p * 0.62); return q - Math.floor(q) < 0.36; },                                                                 // stripes
  (x, y, p) => { const s = p * 0.62, r = Math.floor(y / s), u = x / s + (r % 2) * 0.5, c = Math.floor(u); return Math.hypot((u - c - 0.5), y / s - r - 0.5) < 0.24; },        // dots
  (x, y, p) => { const s = p * 0.9, a = Math.floor(x / s), b = Math.floor(y / s), q = hash(a, b, 4) * 6.28, dx = x / s - a - 0.5, dy = y / s - b - 0.5, u = dx * Math.cos(q) + dy * Math.sin(q), v = -dx * Math.sin(q) + dy * Math.cos(q); return Math.abs(u) < 0.3 && Math.abs(v) < 0.075; },          // dashes
  (x, y, p) => { const s = p * 0.8; return x / s - Math.floor(x / s) < 0.14 || y / s - Math.floor(y / s) < 0.14; },                                 // grid
];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), bg = backdrop(img), hasBg = bg.share > 0.1, g = gauss(bg.ground, w, h, short / 110), t = crispen(tone(img, { median: 0.54 }), w, h, short / 8, 0.9), src = retone(img, t.map((v) => 0.05 + v * 0.92), 1.8), pal = o.colours.map(parseColor), lb = flatShapes(src, w, h, o.colours, { radius: short / 120, pre: short / 220, boost: 1.5 }), key = contours(t, w, h, { sigma: short / 180, amount: 15, sharp: 5, floor: 0.12, smooth: short / 40 }), ids = new Int16Array(n), b = newBuf(w, h), P = short / 34, INK = pal[0], off = Math.max(2, Math.round(short / 62));
  for (let i = 0; i < n; i++) ids[i] = hasBg && g[i] > 0.5 ? 50 : lb[i]; const d = borderDistance(ids, w, h), N = pal.length;
  const base = [5, 2, 9].map((k) => pal[k % N]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, id = ids[i]; let c;
    if (id === 50) { const z = Math.floor((x / w + y / h * 0.55) * 1.9); c = base[z % 3]; const pt = PATTERNS[z % 2 ? 2 : 0]; if (o.patterns && pt(x, y, P * 1.5)) c = z % 2 ? [255, 255, 255] : INK; const j = Math.max(0, y - off) * w + Math.max(0, x - off); if (ids[j] !== 50) c = INK; } else {
      c = pal[id]; const k = (id * 3 + 1) % PATTERNS.length, second = id === 0 ? pal[6 % N] : id === 6 ? null : id % 2 ? INK : [255, 255, 255]; if (o.patterns && second && d[i] > short / 200 && (id * 7) % 3 !== 1 && PATTERNS[k](x, y, P)) c = second;        // one laminate per colour
    }
    over(b, i, c, 1); if (id !== 50 && d[i] < short / 420 * o.outline) over(b, i, INK, 0.9); over(b, i, INK, sstep(0.16, 0.45, key[i]) * o.outline * (id === 50 ? 0 : 1));
  }
  if (o.confetti > 0) for (const [cx, cy] of scatter(w, h, short * 0.17, rand)) {                 // floating geometry with a hard shadow
    const i0 = clamp(cy | 0, 0, h - 1) * w + clamp(cx | 0, 0, w - 1); if (hasBg ? g[i0] < 0.95 : rand() > 0.25) continue; if (rand() > 0.72 * o.confetti) continue; const r = short * (0.02 + rand() * 0.026), a = rand() * 6.28, c = pal[[1, 2, 3, 4, 7, 6][Math.floor(rand() * 6)] % N], kind = Math.floor(rand() * 4), s = r * 0.28;
    const put = (dx, dy, col) => { const cb = (i, q = 1) => { if (!hasBg || g[i] > 0.5) over(b, i, col, q); }, R = (u, v) => [cx + dx + u * Math.cos(a) - v * Math.sin(a), cy + dy + u * Math.sin(a) + v * Math.cos(a)]; if (kind === 0) ellipse(w, h, cx + dx, cy + dy, r, r, 0, cb); else if (kind === 1) fillPoly(w, h, [R(0, -r * 1.2), R(r * 1.05, r * 0.7), R(-r * 1.05, r * 0.7)], (i) => cb(i)); else if (kind === 2) for (let q = 0; q <= 40; q++) { const u = q / 20 - 1, [px, py] = R(u * r * 1.9, Math.asin(Math.sin(u * 9)) * r * 0.36); ellipse(w, h, px, py, r * 0.19, r * 0.19, 0, cb); } else fillPoly(w, h, [R(-r * 1.4, -r * 0.34), R(r * 1.4, -r * 0.34), R(r * 1.4, r * 0.34), R(-r * 1.4, r * 0.34)], (i) => cb(i)); };
    put(s, s, INK); put(0, 0, c);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
