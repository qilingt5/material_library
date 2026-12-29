import { clamp, makeNoise, fbm, luma, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, gauss, contours, flowField, crackle, hash, sstep, relief, light, edgeDistance } from '../artkit.js';

export const name = 'azulejo';
export const description = 'Blue-and-white tin-glazed tile panel (Portuguese azulejo, Delft): cobalt brushed in watery layers over white glaze, set tile by tile with small shade differences and an ornamental border. mode "porcelain" drops the tile grid for a Ming-style glazed vessel surface.';
export const defaults = { mode: 'tiles', tiles: 9, border: true, warmth: 0, cobalt: '#1d3f94', seed: 27 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!['tiles', 'porcelain'].includes(o.mode)) throw new Error(`Unknown mode "${o.mode}". Use tiles or porcelain`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, tiled = o.mode !== 'porcelain', S = short / o.tiles, noise = makeNoise(o.seed, 256), t = tone(img, { median: 0.6 }), soft = gauss(t, w, h, short / 190), flow = flowField(t, w, h, short / 70);
  const ink = contours(t, w, h, { sigma: short / 330, amount: 17, sharp: 4, along: flow.angle, smooth: 6 }), b = newBuf(w, h, [244, 245, 240]), hgt = new Float32Array(n).fill(1), craze = crackle(w, h, short / (tiled ? 26 : 16), { seed: o.seed, width: 0.55, broken: 0.5 }), cob = parseColor(o.cobalt);
  const ox = tiled ? (w % S) / 2 : 0, oy = tiled ? (h % S) / 2 : 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, tx = Math.floor((x - ox) / S), ty = Math.floor((y - oy) / S), fx = (x - ox) / S - tx, fy = (y - oy) / S - ty, k = hash(tx, ty, o.seed), white = tiled ? (k - 0.5) * 15 : 0;
    for (let c = 0; c < 3; c++) b[i * 3 + c] += white - (c === 2 ? o.warmth * 12 : 0);
    // four watery washes with brush-dark edges, then the fine drawing
    const d = clamp(1 - soft[i] + (fbm(noise, x / (short * 0.05), y / (short * 0.05), 4) - 0.5) * 0.16, 0, 1), q = d * 4.4 - 0.5, f = q - Math.floor(q), a = clamp((Math.max(0, Math.floor(q)) + sstep(0.2, 0.55, f)) / 4, 0, 1), rim = q > 0.2 ? Math.exp(-((f - 0.22) ** 2) / 0.008) * 0.12 : 0;
    let amt = Math.pow(a, 1.15) * 0.93 + rim, line = ink[i];
    if (tiled && o.border) {
      const cols = Math.floor((w - ox) / S + 0.001), rows = Math.floor((h - oy) / S + 0.001), edgeX = tx <= 0 && x < ox + S ? 1 : tx >= cols - 1 ? 2 : 0, edgeY = ty <= 0 && y < oy + S ? 1 : ty >= rows - 1 ? 2 : 0;
      if (edgeX || edgeY) {                                                             // border tiles: quatrefoil with corner leaves
        const u = fx - 0.5, v = fy - 0.5, r = Math.hypot(u, v), an = Math.atan2(v, u), pet = 0.25 + 0.11 * Math.cos(an * 4), corner = Math.hypot(0.5 - Math.abs(u), 0.5 - Math.abs(v)); amt = 0; line = 0;
        if (r < pet) amt = r < 0.07 ? 0.15 : 0.62 + 0.3 * sstep(pet - 0.12, pet, r); if (Math.abs(r - pet) < 0.018 || Math.abs(corner - 0.3) < 0.02 || Math.abs(corner - 0.2) < 0.012) line = 1; if (corner < 0.2) amt = 0.35; if (corner < 0.09) amt = 0.9;
        if (Math.abs(Math.max(Math.abs(u), Math.abs(v)) - 0.455) < 0.014) line = 0.9;
      }
    }
    stain(b, i, cob, clamp(amt, 0, 0.97)); over(b, i, cob.map((c) => c * 0.55), clamp(line * 0.85, 0, 0.9));
    if (o.warmth > 0 && luma(img.data[i * 4], img.data[i * 4 + 1], img.data[i * 4 + 2]) > 0 && img.data[i * 4] - img.data[i * 4 + 2] > 60) stain(b, i, [240, 190, 70], o.warmth * 0.6);
    over(b, i, [120, 112, 100], craze[i] * 0.22);
    if (tiled) { const e = Math.min(fx, fy, 1 - fx, 1 - fy) * S, gap = 1 - sstep(0.4, 1.5, e); over(b, i, [116, 110, 100], gap * 0.85); hgt[i] = sstep(0, S * 0.05, e) + (k - 0.5) * 0.2 + 0.06 * Math.sin((fx + k) * 5) * Math.sin(fy * 4); }
  }
  light(b, relief(gauss(hgt, w, h, 0.8), w, h, { depth: 1.8 }), 60);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const g = tiled ? Math.max(0, Math.sin((x * 0.7 + y) / (S * 1.9) + hash(Math.floor((x - ox) / S), Math.floor((y - oy) / S), 5) * 1.4)) ** 10 * 0.16 : Math.exp(-((x / w - 0.3) ** 2) / 0.004) * 0.3 * sstep(0, 0.2, edgeDistance(x, y, w, h) / short); over(b, y * w + x, [255, 255, 255], g); }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
