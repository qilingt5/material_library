import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, backdrop, maskDistance, paperGrain, contours, foliage, sstep, otsu, percentile } from '../artkit.js';

export const name = 'papercut';
export const description = 'Folk papercut (Chinese jianzhi, Polish wycinanki): the subject cut from one sheet of coloured paper, with sawtooth edges and crescent, dot and leaf openings snipped into the solid areas, lifted slightly off a pale mount.';
export const defaults = { paper: '#c3202a', mount: '#f6efe0', openings: 1, teeth: 1, frame: true, shadow: 1, seed: 3 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, bg = backdrop(img), t = gauss(crispen(tone(img, { median: 0.5 }), w, h, short / 9, 1), w, h, short / 190), hasBg = bg.share > 0.1;
  const inside = t.filter((_, i) => bg.ground[i] < 0.5), th = hasBg && inside.length > 50 ? clamp(percentile(inside, 0.55), 0.3, 0.85) : clamp(otsu(t), 0.35, 0.65), solid = new Float32Array(n), ink = contours(t, w, h, { sigma: short / 240, amount: 16, sharp: 5 });
  // whichever way round the subject reads, it becomes paper; lights inside it are cut away, and a rim holds the shape together
  const g = gauss(bg.ground, w, h, short / 200), rim = maskDistance(g, w, h);
  for (let i = 0; i < n; i++) solid[i] = hasBg ? (g[i] > 0.5 ? 0 : t[i] < th || ink[i] > 0.4 || rim[i] < short * 0.012 ? 1 : 0) : t[i] < th || ink[i] > 0.5 ? 1 : 0;
  let mass = gauss(solid, w, h, short / 260); for (let i = 0; i < n; i++) mass[i] = mass[i] > 0.5 ? 1 : 0;
  const inv = mass.map((v) => 1 - v), deep = maskDistance(inv, w, h), S = short / 15, leaf = foliage(S * 5, o.seed, { stem: 0.1, leaf: 1.35 }), hold = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x; let v = mass[i];
    if (v && deep[i] > short * 0.007 && o.openings > 0) {
      const cx = Math.floor(x / S), cy = Math.floor(y / S), fx = x / S - cx - 0.5, fy = y / S - cy - 0.5, kind = (cx * 7 + cy * 13) % 4, r = Math.hypot(fx, fy); let cut = 0;
      const q = (rim[i] - short * 0.014) / (short * 0.03);
      if (hasBg && q < 1.15) {                                                          // row of teeth following the outer edge
        const u = (Math.atan2(y - bg.cy * h, x - bg.cx * w) * Math.hypot(x - bg.cx * w, y - bg.cy * h)) / (short * 0.03), f = Math.abs(u - Math.floor(u) - 0.5) * 2; if (o.teeth > 0 && q > 0 && q < o.teeth && f < (1 - q / o.teeth) * 0.78) cut = 1;
      } else if (kind === 0) cut = r < 0.36 && Math.hypot(fx - 0.13, fy - 0.1) > 0.33 ? 1 : 0;                              // crescent
      else if (kind === 1) { const a = Math.atan2(fy, fx); cut = (r > 0.12 && r < 0.38 * Math.abs(Math.cos(a * 2.5)) + 0.04) || r < 0.06 ? 1 : 0; }      // five-petal flower
      else if (kind === 2) cut = Math.abs(fx) < 0.36 && Math.abs(fy) < 0.17 * Math.cos(fx * 4.2) ? 1 : 0;                       // eye-shaped slit
      else { const q = leaf.at(x, y); cut = q === 2 || q === 4 ? 1 : 0; }
      if (cut) v = 1 - Math.min(1, o.openings);
    }
    if (o.frame) { const e = Math.min(x, y, w - 1 - x, h - 1 - y), m = short * 0.034; if (e < m) v = 1; else if (e < m * 1.9) { const side = Math.min(x, w - 1 - x) < Math.min(y, h - 1 - y), u = (side ? y : x) / (short * 0.032), f = Math.abs(u - Math.floor(u) - 0.5) * 2; if (f < 1 - (e - m) / (m * 0.9)) v = 1; } }
    hold[i] = v;
  }
  const a = gauss(hold, w, h, 0.7), off = Math.max(2, Math.round(short / 95)), sh = gauss(hold, w, h, short / 110), b = newBuf(w, h, o.mount), grain = paperGrain(w, h, o.seed, 1.3), col = parseColor(o.paper);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, q = Math.max(0, y - off) * w + Math.max(0, x - off), e = sstep(0.35, 0.65, a[i]), gr = (grain[i] - 0.5) * 22;
    over(b, i, [b[i * 3] + gr, b[i * 3 + 1] + gr, b[i * 3 + 2] + gr], 1); over(b, i, [70, 44, 40], sh[q] * 0.5 * o.shadow);
    const lit = clamp((a[i] - a[q]) * 60, -26, 34) * (e < 1 || Math.abs(a[i] - a[q]) > 0.02 ? 1 : 0); over(b, i, col.map((c) => c + gr * 0.9 + lit), e);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
