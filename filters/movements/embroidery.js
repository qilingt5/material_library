import { parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, retone, gauss, flatShapes, borderDistance, components, backdrop, canvasWeave, relief, light, sstep, hash, lerp3 } from '../artkit.js';

export const name = 'embroidery';
export const description = 'Wool embroidery on linen in the manner of the Bayeux Tapestry: each shape filled with laid threads in its own direction, tied down by couching stitches, and edged with a dark stem stitch. The backdrop stays as bare linen.';
export const defaults = { thread: 1, simplify: 1, couching: true, bareLinen: true, seed: 17 };

const WOOL = ['#26303f', '#2f5470', '#6f97a0', '#2f5a41', '#7f8f4a', '#a83d2c', '#cf7646', '#d9a648', '#ead9ae', '#7a4b33'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.5 }), src = retone(img, t, 1.5), pal = WOOL.map(parseColor), bg = backdrop(img), bare = o.bareLinen && bg.share > 0.12;
  let labels = flatShapes(src, w, h, WOOL, { radius: Math.max(1.2, short / 210) * o.simplify, pre: short / 300, boost: 1.5 });
  if (bare) for (let i = 0; i < n; i++) if (bg.ground[i] > 0.5) labels[i] = 10;
  const comp = components(labels, w, h), d = borderDistance(labels, w, h), weave = canvasWeave(w, h, Math.max(2, short / 260)), b = newBuf(w, h, [226, 208, 170]), hgt = new Float32Array(n), th = Math.max(2, short / 230) * o.thread;
  const angle = comp.areas.map((a, k) => [0.35, 1.1, -0.5, 1.57, 0, -1.05, 0.8][Math.floor(hash(a.label, k, o.seed) * 7)]), stem = th * 1.5;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, lb = labels[i], k = comp.id[i]; over(b, i, [168, 142, 100], (0.72 - weave[i]) * 0.75);
    hgt[i] = weave[i] * 0.4;
    if (lb < 10) {
      const a = angle[k], u = x * Math.cos(a) + y * Math.sin(a), v = -x * Math.sin(a) + y * Math.cos(a), row = Math.floor(v / th), f = v / th - row, ply = Math.sin((u / th + f * 1.2) * 2.2) * 0.07;
      const shade = 0.6 + 0.45 * Math.sin(Math.PI * f) + ply + (hash(row, k, 5) - 0.5) * 0.2 + (t[i] - 0.5) * 0.35;
      over(b, i, pal[lb].map((q) => q * shade), 0.98); hgt[i] = 0.7 + 0.5 * Math.sin(Math.PI * f);
      if (o.couching) { const g = u / (th * 7.5), e = Math.abs(g - Math.round(g)) * th * 7.5; if (e < th * 0.55) { const s = 1 - e / (th * 0.55); over(b, i, pal[lb].map((q) => q * 0.72 + 34 * s), 0.75 * Math.min(1, s * 2)); hgt[i] += 0.35 * s; } }
    }
    if (d[i] < stem && !(lb === 10 && d[i] > stem * 0.6)) {                              // stem stitch: short slanted twists along the outline
      const tw = Math.sin((x * 0.8 + y * 0.6 + d[i] * 1.6) / th * 2.1), s = 1 - sstep(stem * 0.6, stem, d[i]);
      over(b, i, lerp3([26, 24, 34], [92, 84, 92], 0.5 + 0.5 * tw), s * 0.94); hgt[i] = 1.25 + 0.3 * tw;
    }
  }
  light(b, relief(gauss(hgt, w, h, 0.6), w, h, { depth: 1.1 }), 58);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
