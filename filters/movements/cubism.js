import { clamp, rng, makeNoise, rampColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, retone, sampleBuf, fillPoly, line, gauss, lerp3, lumaAt, canvasWeave, relief, light, backdrop } from '../artkit.js';

export const name = 'cubism';
export const description = 'Analytical Cubism (Picasso, Braque): the picture shattered into tilted planes, each showing the subject from a slightly shifted viewpoint, shaded from one edge, in umber, ochre and grey. palette "synthetic" keeps strong colour.';
export const defaults = { facets: 130, shift: 1, palette: 'analytic', edges: 1, shading: 1, seed: 48 };

const EARTH = [[0, [24, 20, 18]], [0.25, [78, 62, 46]], [0.5, [142, 118, 86]], [0.75, [196, 176, 138]], [1, [238, 226, 198]]];

const area = (p) => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1]; } return Math.abs(s / 2); };
/** Cuts a convex polygon with the line through (x,y) at angle a. */
const cut = (poly, x, y, a) => {
  const nx = -Math.sin(a), ny = Math.cos(a), A = [], B = [];
  for (let i = 0; i < poly.length; i++) { const p = poly[i], q = poly[(i + 1) % poly.length], d = (p[0] - x) * nx + (p[1] - y) * ny, e = (q[0] - x) * nx + (q[1] - y) * ny; (d >= 0 ? A : B).push(p); if (d * e < 0) { const t = d / (d - e), m = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; A.push(m); B.push(m); } }
  return [A, B];
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!['analytic', 'synthetic'].includes(o.palette)) throw new Error(`Unknown palette "${o.palette}". Use analytic or synthetic`);
  const { width: w, height: h } = img, short = Math.min(w, h), rand = rng(o.seed), bg = backdrop(img), t = crispen(tone(img, { median: 0.48 }), w, h, short / 8, 0.7), synth = o.palette === 'synthetic', src = retone(img, t, synth ? 1.5 : 0.8), detail = gauss(t.map((v, i) => Math.abs(v - t[Math.max(0, i - 2)]) + Math.abs(v - t[Math.max(0, i - 2 * w)])), w, h, short / 26);
  // split the plane again and again along a few preferred directions, more finely where there is detail
  const dirs = [1.15, 1.95, 0.35, 2.75, 1.5], polys = [[[-1, -1], [w + 1, -1], [w + 1, h + 1], [-1, h + 1]]], score = (p) => { let x = 0, y = 0; for (const q of p) { x += q[0]; y += q[1]; } x = clamp(x / p.length, 0, w - 1); y = clamp(y / p.length, 0, h - 1); return area(p) * (0.25 + 14 * detail[(y | 0) * w + (x | 0)]) * (1.35 - bg.ground[(y | 0) * w + (x | 0)] * 0.7); };
  const heap = polys.map((p) => [score(p), p]);
  while (heap.length < o.facets) {
    let k = 0; for (let i = 1; i < heap.length; i++) if (heap[i][0] > heap[k][0]) k = i; const p = heap[k][1]; let x = 0, y = 0; for (const q of p) { x += q[0]; y += q[1]; } x = x / p.length + (rand() - 0.5) * short * 0.05; y = y / p.length + (rand() - 0.5) * short * 0.05;
    const [A, B] = cut(p, x, y, dirs[Math.floor(rand() * dirs.length)] + (rand() - 0.5) * 0.5); if (A.length < 3 || B.length < 3) { heap[k][0] *= 0.5; if (heap[k][0] < 1) break; continue; } heap[k] = [score(A), A]; heap.push([score(B), B]);
  }
  const b = newBuf(w, h), noise = makeNoise(o.seed, 256), edge = new Float32Array(w * h);
  for (const [, p] of heap) {
    let x0 = 0, y0 = 0; for (const q of p) { x0 += q[0]; y0 += q[1]; } x0 /= p.length; y0 /= p.length; const size = Math.sqrt(area(p)), a = (rand() - 0.5) * 0.5 * o.shift, z = 1 + (rand() - 0.5) * 0.36 * o.shift, ox = (rand() - 0.5) * size * 0.34 * o.shift, oy = (rand() - 0.5) * size * 0.34 * o.shift, ga = dirs[Math.floor(rand() * dirs.length)], gx = Math.cos(ga), gy = Math.sin(ga), lift = (rand() - 0.5) * 0.16, c = Math.cos(a), s = Math.sin(a);
    fillPoly(w, h, p, (i, x, y) => {
      const dx = x - x0, dy = y - y0; let q = sampleBuf(src, w, h, x0 + (dx * c - dy * s) * z + ox, y0 + (dx * s + dy * c) * z + oy); const g = clamp((dx * gx + dy * gy) / size + 0.5, 0, 1), l = lumaAt(q, 0) / 255, v = clamp(Math.round((l + lift) * 9) / 9 * 0.6 + (l + lift) * 0.4 + (g - 0.55) * 0.42 * o.shading, 0.02, 1);
      const e = rampColor(EARTH, v); q = synth ? lerp3(q.map((u) => u * (0.62 + 0.62 * g)), e, 0.22) : lerp3(e, q.map((u) => u * (0.7 + 0.5 * g)), 0.24); const n = (noise(x / 2.3, y / 5) - 0.5) * 16; over(b, i, [q[0] + n, q[1] + n, q[2] + n], 1);
    });
    for (let i = 0; i < p.length; i++) { const q = p[(i + 1) % p.length], wd = short / 420 * (0.6 + rand() * 1.5); if (rand() < 0.86) line(w, h, p[i][0], p[i][1], q[0], q[1], wd, (j, k) => { edge[j] = Math.max(edge[j], k * 0.85); }); }
  }
  for (let i = 0; i < edge.length; i++) over(b, i, [26, 20, 18], edge[i] * o.edges * 0.8); const wv = canvasWeave(w, h, Math.max(2, short / 270)); light(b, relief(wv, w, h, { depth: 0.4 }), 12);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
