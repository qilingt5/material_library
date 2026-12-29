import { makeNoise, fbm, parseColor, toGray } from '../utils.js';
import { flatten, fromBuf, newBuf, over, retone, tone, gauss, flatShapes, borderDistance, contours, backdrop, stoneSurface, relief, light, sstep, edgeDistance } from '../artkit.js';

export const name = 'egyptianRelief';
export const description = 'Egyptian painted tomb relief: flat zones of Egyptian blue, malachite, ochre and gypsum white cut into sandstone with sunk contours, framed by the coloured block border of temple walls. Paint is worn.';
export const defaults = { wear: 0.45, relief: 1, simplify: 1, border: true, seed: 11 };

const PAINT = ['#241c1a', '#1f5796', '#3f9fb0', '#3f8559', '#9b3f28', '#c9782f', '#dfae4c', '#efe3c4'];
const STONE = [214, 182, 134];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.5 }), src = retone(img, t, 1.5);
  const labels = flatShapes(src, w, h, PAINT, { radius: Math.max(1, short / 150) * o.simplify, pre: short / 220, boost: 1.6 }), d = borderDistance(labels, w, h), bg = backdrop(img), useBg = bg.share > 0.12 ? 1 : 0;
  const b = newBuf(w, h, STONE), surf = stoneSurface(w, h, o.seed), noise = makeNoise(o.seed, 256), hgt = new Float32Array(n), cut = Math.max(1.6, short / 190), incised = contours(t, w, h, { sigma: short / 300, amount: 18, sharp: 5 }), pal = PAINT.map(parseColor), g = gauss(toGray(img), w, h, short / 90);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, off = bg.ground[i] * useBg;
    const worn = sstep(o.wear - 0.16, o.wear + 0.06, fbm(noise, x / (short * 0.13), y / (short * 0.13), 5) * 0.75 + surf[i] * 0.35);   // 1 = paint survives
    over(b, i, pal[labels[i]], (0.35 + 0.55 * worn) * (1 - off * 0.86));
    hgt[i] = (1 - off) * -0.35 + sstep(0, cut * 1.7, d[i]) * 0.9 * (1 - off * 0.85) + off * 0.7 - incised[i] * 0.5 * (1 - off) + surf[i] * 0.5 + g[i] / 255 * 0.8 * (1 - off);
    over(b, i, [70, 42, 28], Math.max((1 - sstep(cut * 0.25, cut * 0.95, d[i])) * 0.62, incised[i] * 0.6) * (1 - off * 0.9));
  }
  if (o.border) {
    const m = short * 0.062, seq = [1, 6, 4, 7, 3, 6];
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const e = edgeDistance(x, y, w, h); if (e > m * 1.12) continue;
      const i = y * w + x, side = Math.min(x, w - 1 - x) < Math.min(y, h - 1 - y), u = (side ? y - h / 2 : x - w / 2) / (m * 1.5), k = Math.floor(u + 600), f = u + 600 - k, v = e / m;
      const inBar = v > 0.2 && v < 0.82, worn = 0.62 + 0.38 * sstep(0.3, 0.6, fbm(noise, x / (short * 0.05), y / (short * 0.05) + 50, 4));
      let c = pal[0]; if (inBar) c = f < 0.12 ? pal[0] : f < 0.2 || f > 0.92 ? pal[7] : pal[seq[k % 6]]; else if (v <= 0.2 || v > 0.94) c = STONE;
      over(b, i, c, v > 1 ? 0 : worn); hgt[i] = v > 0.94 || v < 0.06 ? -0.1 : 0.55 + (inBar && f > 0.12 ? 0.2 : 0) + surf[i] * 0.5;
    }
  }
  light(b, relief(gauss(hgt, w, h, 0.8), w, h, { depth: 1.7 * o.relief }), 74);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
