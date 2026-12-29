import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, crispen, retone, blurBuf, at3, lab, colourfulness, hash } from '../artkit.js';

export const name = 'kente';
export const description = 'Strip-woven cloth inspired by Asante and Ewe kente: narrow strips sewn edge to edge, alternating blocks of stepped, chequered, zigzag and barred weave in gold, green, crimson, blue and black silk. The motifs themselves dither the picture.';
export const defaults = { strips: 9, picks: 20, mix: 1, seed: 5 };

const SILK = ['#14110f', '#7a1420', '#c4212b', '#e0662a', '#efb21e', '#f7dd7a', '#1f6b3a', '#54a04a', '#1d3f8f', '#3f86c6', '#5a2a5e', '#f6eedb'];
const MOTIFS = [
  (u, v) => ((Math.floor(u * 6) + Math.floor(v * 6)) % 2 ? 0.75 : 0.25),                                       // chequer
  (u, v) => (Math.abs(u - 0.5) + Math.abs(Math.floor(v * 8) / 8 + 0.06 - 0.5) < 0.42 ? 0.72 : 0.22),              // stepped diamond
  (u, v) => { const z = Math.abs(((Math.floor(u * 12) / 12 * 2) % 1) - 0.5) * 2; return (v * 3 + z * 0.9) % 1 < 0.5 ? 0.7 : 0.3; },   // zigzag
  (u, v) => ((v * 7) % 1 < 0.5 ? 0.68 : 0.32),                                                              // weft bars
  (u, v) => (Math.abs(u - 0.5) < Math.floor(v * 7) / 14 + 0.05 ? 0.7 : 0.28),                                     // stepped triangle
];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), strip = short / o.strips, blockH = strip * 1.0, th = Math.max(2, strip / o.picks), t = crispen(tone(img, { median: 0.5 }), w, h, short / 10, 0.4).map((v) => 0.08 + v * 0.8), src = blurBuf(retone(img, t, 1.8), w, h, th * 0.9), b = newBuf(w, h), pal = SILK.map(parseColor), L = SILK.map((c) => lab(...parseColor(c))), hue = 0.1 + 0.9 * colourfulness(src), cache = new Map();
  const pair = (r, g, bl) => {                                                         // the two silks whose mixture comes closest to the colour, and their proportion
    const key = (r >> 4) * 256 + (g >> 4) * 16 + (bl >> 4); let v = cache.get(key); if (v) return v; const c = lab(r, g, bl); c[1] *= 1.35; c[2] *= 1.35; let best = Infinity;
    for (let a = 0; a < L.length; a++) for (let q = a; q < L.length; q++) {
      const d = [L[q][0] - L[a][0], L[q][1] - L[a][1], L[q][2] - L[a][2]], dd = d[0] ** 2 + hue * (d[1] ** 2 + d[2] ** 2) || 1, f = clamp(((c[0] - L[a][0]) * d[0] + hue * ((c[1] - L[a][1]) * d[1] + (c[2] - L[a][2]) * d[2])) / dd, 0, 1);
      const e = (c[0] - L[a][0] - d[0] * f) ** 2 + hue * ((c[1] - L[a][1] - d[1] * f) ** 2 + (c[2] - L[a][2] - d[2] * f) ** 2) + dd * 0.05 * o.mix * f * (1 - f) * 4; if (e < best) { best = e; v = [a, q, f]; }
    }
    cache.set(key, v); return v;
  };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const s = Math.floor(x / strip), u = x / strip - s, off = (s % 2) * 0.5, by = Math.floor(y / blockH + off), v = y / blockH + off - by, cx = Math.floor(x / th), cy = Math.floor(y / th), i = y * w + x, weft = (s + by) % 2 === 0;
    const c = at3(src, clamp(Math.round((cy + 0.5) * th), 0, h - 1) * w + clamp(Math.round((cx + 0.5) * th), 0, w - 1)), [p, q, f] = pair(c[0] | 0, c[1] | 0, c[2] | 0);
    // weft-faced blocks carry a motif; the blocks between show warp stripes
    const qu = (Math.floor(u * strip / th) + 0.5) * th / strip, qv = (Math.floor(v * blockH / th) + 0.5) * th / blockH, m = weft ? MOTIFS[Math.floor(hash(s, by, o.seed) * MOTIFS.length)](qu, qv) : [0.2, 0.62, 0.38, 0.8][Math.floor(qu * 10) % 4];
    let col = pal[f > m ? q : p]; const fx = x / th - cx, fy = y / th - cy, sheen = weft ? 0.72 + 0.4 * Math.sin(Math.PI * fy) + 0.06 * Math.sin(fx * 6.28) : 0.74 + 0.36 * Math.sin(Math.PI * fx) * (0.8 + 0.2 * Math.sin(fy * 6.28));
    const seam = Math.min(u, 1 - u) * strip, k = (sheen + (hash(cx, cy, 2) - 0.5) * 0.1 + (t[i] - 0.5) * 0.3) * (seam < 1.4 ? 0.45 : seam < 2.6 ? 0.8 : 1) * (Math.min(v, 1 - v) * blockH < 0.8 ? 0.7 : 1);
    b[i * 3] = col[0] * k + 5; b[i * 3 + 1] = col[1] * k + 4; b[i * 3 + 2] = col[2] * k + 4;
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
