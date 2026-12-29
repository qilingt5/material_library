import { clamp, parseColor, makeNoise, fbm, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, retone, flatShapes, borderDistance, gauss, backdrop, relief, light, scatter, sstep } from '../artkit.js';

export const name = 'gouacheCutout';
export const description = 'Gouache cut-outs (late Matisse): scissors-smooth shapes in hand-painted paper, pinned over bright blocks of colour, with visible brush marks, thin paper shadows and drifting seaweed leaves around the subject.';
export const defaults = { smooth: 1, leaves: 1, colours: ['#1f3f9e', '#f4efe2', '#e8452c', '#f6b81f', '#1f8f5a', '#16151a', '#ee7fa6', '#59b3d8', '#f07f2a', '#7a4aa0'], seed: 64 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), noise = makeNoise(o.seed, 256), bg = backdrop(img), hasBg = bg.share > 0.1, t = crispen(tone(img, { median: 0.52 }), w, h, short / 7, 0.8), src = retone(img, t.map((v) => 0.05 + v * 0.92), 1.8), pal = o.colours.map(parseColor), lb = flatShapes(src, w, h, o.colours, { radius: short / 62 * o.smooth, pre: short / 110, boost: 1.5 }), b = newBuf(w, h), ids = new Int16Array(n), g = gauss(bg.ground, w, h, short / 90);
  // the backdrop becomes a wall of a few large sheets
  const cols = Math.max(2, Math.round(w / short * 2)), rows = Math.max(2, Math.round(h / short * 2)), WALL = [0, 6, 3, 4, 7, 8, 2, 9].filter((k) => k < pal.length), sheet = (x, y) => { const c = Math.floor(x / w * cols + (noise(y / short, 3) - 0.5) * 0.06), r = Math.floor(y / h * rows + (noise(x / short, 8) - 0.5) * 0.06); return WALL[(Math.max(0, c) * 3 + Math.max(0, r) * 2) % WALL.length]; };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; ids[i] = hasBg && g[i] > 0.5 ? 100 + sheet(x, y) : lb[i]; }
  // seaweed leaves: a stem with rounded lobes, cut from one sheet
  if (o.leaves > 0) for (const [cx, cy] of scatter(w, h, short * 0.24, rand)) {
    const i0 = clamp(cy | 0, 0, h - 1) * w + clamp(cx | 0, 0, w - 1), R = short * (0.055 + rand() * 0.035); if (!(hasBg && g[i0] > 0.97) || rand() > 0.8 * o.leaves) continue; const under = ids[i0] - 100, k = [1, 1, 5, 2, 3, 0].filter((q) => q !== under && q < pal.length)[Math.floor(rand() * 4)] ?? 1, a = rand() * 6.283, lobes = 4 + Math.floor(rand() * 2), ph = rand() * 6;
    for (let y = Math.max(0, Math.floor(cy - R * 1.5)); y < Math.min(h, cy + R * 1.5); y++) for (let x = Math.max(0, Math.floor(cx - R * 1.5)); x < Math.min(w, cx + R * 1.5); x++) { const i = y * w + x, dx = (x - cx) / R, dy = (y - cy) / R, u = dx * Math.cos(a) + dy * Math.sin(a), v = -dx * Math.sin(a) + dy * Math.cos(a) + 0.12 * Math.sin(u * 1.9 + ph), s = (u - Math.abs(v) * 0.75 + 1.3) * lobes / 2.4, f = s - Math.floor(s), wd = u > 1.12 ? 0.1 : 0.12 + 0.66 * Math.pow(Math.sin(Math.PI * clamp((f - 0.1) / 0.9, 0, 1)), 0.55) * clamp(Math.sin(Math.PI * clamp((Math.floor(s) + 0.6) / (lobes + 0.6), 0, 1)), 0.25, 1); if (Math.abs(u) < 1.2 && Math.abs(v) < wd && g[i] > 0.5) ids[i] = 200 + k; }
  }
  const dist = borderDistance(ids, w, h), lift = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, id = ids[i], c = pal[id % 100], horizontal = (id * 7) % 3 === 0, m = horizontal ? fbm(noise, x / (short * 0.16) + id, y / (short * 0.012), 3) : fbm(noise, x / (short * 0.012) + id, y / (short * 0.16), 3), q = (m - 0.5) * 34 + (fbm(noise, x / (short * 0.2), y / (short * 0.2) + id, 2) - 0.5) * 20; over(b, i, [c[0] + q, c[1] + q, c[2] + q], 1);
    const off = Math.max(1, Math.round(short / 300)), j = Math.max(0, y - off) * w + Math.max(0, x - off); if (ids[j] !== id && (ids[j] < 100 || ids[j] >= 200) && (id >= 100 || ids[j] > id)) over(b, i, [30, 24, 34], 0.34); lift[i] = (id >= 200 ? 1 : id >= 100 ? 0 : 0.6) + 0.3 * sstep(0, 2, dist[i]) + (m - 0.5) * 0.4;
  }
  light(b, relief(gauss(lift, w, h, 0.8), w, h, { depth: 0.8 }), 26);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
