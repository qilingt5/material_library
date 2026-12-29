import { clamp, makeNoise, fbm, rampColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, contours, flowField, backdrop, hsvToRgb, voronoi, hash, relief, light, sstep } from '../artkit.js';

export const name = 'makie';
export const description = 'Japanese maki-e lacquer: gold and silver powder sprinkled onto deep black urushi, denser where the picture is lighter, with raised gold lines and mother-of-pearl (raden) inlay in the brightest passages.';
export const defaults = { density: 1, inlay: 0.35, lines: 1, gloss: 1, lacquer: '#0d0908', seed: 15 };

const GOLD = [[0, [110, 66, 18]], [0.4, [186, 128, 42]], [0.75, [236, 190, 92]], [1, [255, 238, 178]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), bg = backdrop(img), dark = bg.share > 0.1 ? 1 : 0;
  let t = tone(img, { median: 0.42 }); const ground = gauss(bg.ground, w, h, short / 130); t = crispen(t, w, h, short / 10, 0.7);
  const flow = flowField(t, w, h, short / 70), ln = contours(t, w, h, { sigma: short / 260, floor: 0.16, amount: 17, sharp: 5, along: flow.angle, smooth: short / 110 }), b = newBuf(w, h, o.lacquer), hgt = new Float32Array(n), grit = Math.max(1, short / 620), chips = voronoi(w, h, Math.max(4, short / 58), { seed: o.seed, jitter: 1 });
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, gx = Math.floor(x / grit), gy = Math.floor(y / grit), r = hash(gx, gy, o.seed), r2 = hash(gx, gy, o.seed + 3), v = t[i] * (1 - 0.82 * ground[i] * dark);
    const sheen = o.gloss * (Math.exp(-(((x / w) * 0.8 + (y / h) * 0.6 - 0.42) ** 2) / 0.02) * 16 + (1 - y / h) * 9); over(b, i, [60, 48, 46], sheen / 120);
    // powder: the chance that a grain lands grows with tone; clouds of finer dust drift around it
    const cloud = (fbm(noise, x / (short * 0.12), y / (short * 0.12), 4) - 0.5) * 0.35, p = clamp(Math.pow(v, 1.5) * 1.12 + cloud * v, 0, 1) * o.density;
    if (r < p) { over(b, i, rampColor(GOLD, clamp(0.12 + v * 0.62 + (r2 - 0.5) * 0.5, 0, 1)), 0.55 + 0.42 * r2); hgt[i] = 0.35; }
    else if (r2 > 0.991 - 0.012 * ground[i]) over(b, i, [168, 118, 46], 0.7);              // stray flakes on open lacquer
    const c = chips.id[i], cut = chips.edge[i] * 2;
    if (o.inlay > 0 && v > 0.7 && cut > short / 420 && hash(c, 1, o.seed) < o.inlay * sstep(0.7, 0.92, v)) {
      const hue = 0.38 + 0.42 * fbm(noise, x / (short * 0.05) + hash(c, 2) * 9, y / (short * 0.05), 2) + hash(c, 3) * 0.12; over(b, i, hsvToRgb(hue % 1, 0.34, 0.95), 0.86); hgt[i] = 0.7;
    }
    const L = clamp(ln[i] * 1.2, 0, 1) * o.lines * (1 - ground[i] * 0.4); if (L > 0.05) { over(b, i, v > 0.45 ? [58, 30, 12] : [240, 196, 100], L * (v > 0.45 ? 0.75 : 0.9)); if (v <= 0.45) hgt[i] = Math.max(hgt[i], L); }
  }
  light(b, relief(gauss(hgt, w, h, 0.7), w, h, { depth: 1.3 }), 60);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
