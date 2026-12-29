import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, retone, gauss, flatShapes, paletteMatcher, contours, flowField, backdrop, woodGrain, paperGrain, inkCoverage, sstep } from '../artkit.js';

export const name = 'ukiyoe';
export const description = 'Japanese colour woodblock print (ukiyo-e, Edo period): flat Prussian blue, indigo, ochre, rose and grey-green blocks, a dark key-block outline, bokashi shading wiped across the top, and wood grain printing through.';
export const defaults = { outline: 1, bokashi: 0.85, grain: 0.5, registration: 0.4, simplify: 1, seed: 9 };

const BLOCKS = ['#1b2433', '#23436b', '#4a7396', '#8fb0b5', '#cfd9cc', '#f3e8cf', '#e6c98f', '#cf9a55', '#c2583b', '#e3a189', '#6f7f56', '#a7b083', '#7a6a58'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), t = tone(img, { median: 0.58 }), src = retone(img, t, 1.4), bg = backdrop(img), pal = BLOCKS.map(parseColor);
  const labels = flatShapes(src, w, h, BLOCKS, { radius: Math.max(1.2, short / 170) * o.simplify, pre: short / 210, boost: 1.35 }), flow = flowField(t, w, h, short / 70);
  const key = contours(t, w, h, { sigma: short / 330, amount: 19, sharp: 6, along: flow.angle, smooth: short / 90, fill: 0.5, level: 0.12 }), wood = woodGrain(w, h, o.seed, Math.max(4, short / 90)), paper = paperGrain(w, h, o.seed, 1.6), cover = inkCoverage(w, h, o.seed, 0.16), b = newBuf(w, h, [246, 236, 212]);
  const off = Math.round(o.registration * short / 260), ground = gauss(bg.ground, w, h, short / 260);
  // the backdrop is printed from one block, not stepped
  const sum = [0, 0, 0, 1e-6]; for (let i = 0; i < w * h; i++) if (bg.ground[i] > 0.9) { sum[0] += src[i * 3]; sum[1] += src[i * 3 + 1]; sum[2] += src[i * 3 + 2]; sum[3]++; }
  const field = sum[3] > w * h * 0.1 ? paletteMatcher(BLOCKS, { source: src })(sum[0] / sum[3], sum[1] / sum[3], sum[2] / sum[3]) : -1;
  if (field >= 0) for (let i = 0; i < w * h; i++) if (bg.ground[i] > 0.5) labels[i] = field;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, q = Math.min(h - 1, y + off) * w + clamp(x - off, 0, w - 1), c = pal[labels[q]];
    stain(b, i, c, clamp(0.97 * cover[i] * (1 - (wood[i] - 0.42) * o.grain * 0.36), 0, 1));
    const by = y / h; if (by < 0.34) stain(b, i, [32, 62, 112], o.bokashi * (1 - sstep(0.02, 0.34, by)) * (0.25 + 0.75 * ground[i]) * (1 - (wood[i] - 0.5) * 0.5 * o.grain) * 0.92);
    const lo = h - y; if (lo < h * 0.1) stain(b, i, [60, 78, 96], o.bokashi * 0.35 * (1 - sstep(0, 0.1, lo / h)));
    over(b, i, [28, 28, 38], clamp(key[i] * 1.2 * o.outline, 0, 0.93)); stain(b, i, [214, 196, 160], (paper[i] - 0.35) * 0.35);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
