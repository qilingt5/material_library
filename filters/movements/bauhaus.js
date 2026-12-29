import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, retone, lab, colourfulness, paperGrain, blurBuf, sstep } from '../artkit.js';

export const name = 'bauhaus';
export const description = 'Bauhaus composition (Bayer, Moholy-Nagy, Albers): the picture rebuilt on a strict grid from circles, quarter-circles, half-squares and triangles, choosing for each cell the shape and two colours that fit best.';
export const defaults = { cells: 24, gap: 0, colours: ['#1b1a1a', '#d13a26', '#f0b429', '#1f4e9c', '#efe6d0', '#8a8f90', '#e58a5a', '#5f9aa8'], seed: 54 };

// each shape returns signed inside-ness for u,v in 0..1
const q = (cx, cy) => (u, v) => 1 - Math.hypot(u - cx, v - cy), tri = (a, b) => (u, v) => a * (u - 0.5) + b * (v - 0.5);
const SHAPES = [() => 1, (u, v) => 0.5 - Math.hypot(u - 0.5, v - 0.5), q(0, 0), q(1, 0), q(0, 1), q(1, 1), tri(1, 1), tri(1, -1), tri(1, 0), tri(0, 1), (u, v) => 0.14 - Math.abs(Math.hypot(u - 0.5, v - 0.5) - 0.34), (u, v) => 0.5 - Math.hypot(u - 0.5, v), (u, v) => 0.5 - Math.hypot(u - 0.5, v - 1), (u, v) => 0.5 - Math.hypot(u, v - 0.5), (u, v) => 0.5 - Math.hypot(u - 1, v - 0.5), (u, v) => 0.26 - Math.hypot(u - 0.5, v - 0.5)];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), nx = Math.max(1, Math.round(w / (short / o.cells))), ny = Math.max(1, Math.round(h / (short / o.cells))), sx = w / nx, sy = h / ny, t = crispen(tone(img, { median: 0.54 }), w, h, short / 8, 0.9), src = blurBuf(retone(img, t.map((v) => 0.04 + v * 0.94), 1.7), w, h, sx / 9), pal = o.colours.map(parseColor), P = pal.map((c) => lab(...c)), hue = 0.14 + 0.86 * colourfulness(src), M = 7, b = newBuf(w, h), grain = paperGrain(w, h, o.seed, 1.3), masks = SHAPES.map((f) => { const m = []; for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) m.push(f((x + 0.5) / M, (y + 0.5) / M) > 0 ? 1 : 0); return m; });
  for (let cy = 0; cy < ny; cy++) for (let cx = 0; cx < nx; cx++) {
    const L = []; for (let y = 0; y < M; y++) for (let x = 0; x < M; x++) { const i = (Math.min(h - 1, Math.floor((cy + (y + 0.5) / M) * sy)) * w + Math.min(w - 1, Math.floor((cx + (x + 0.5) / M) * sx))) * 3, p = lab(clamp(src[i]), clamp(src[i + 1]), clamp(src[i + 2])); L.push([p[0], p[1] * 1.4, p[2] * 1.4]); }
    const cost = P.map((p) => L.map((l) => (l[0] - p[0]) ** 2 + hue * ((l[1] - p[1]) ** 2 + (l[2] - p[2]) ** 2))); let best = Infinity, S = 0, A = 0, B = 0;
    masks.forEach((m, s) => { let ba = Infinity, bb = Infinity, ka = 0, kb = 0; cost.forEach((c, k) => { let a = 0, z = 0; for (let i = 0; i < m.length; i++) if (m[i]) a += c[i]; else z += c[i]; if (a < ba) { ba = a; ka = k; } if (z < bb) { bb = z; kb = k; } }); const e = (ba + bb) * (s === 0 ? 1.12 : 1); if (e < best) { best = e; S = s; A = ka; B = kb; } });
    const f = SHAPES[S], x0 = Math.floor(cx * sx), x1 = Math.min(w, Math.ceil((cx + 1) * sx)), y0 = Math.floor(cy * sy), y1 = Math.min(h, Math.ceil((cy + 1) * sy)), aa = 0.7 / sx;
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const u = (x + 0.5) / sx - cx, v = (y + 0.5) / sy - cy, i = y * w + x, g = (grain[i] - 0.5) * 14; if (u < 0 || v < 0) continue; const a = S === 0 ? 1 : sstep(-aa, aa, f(u, v)); over(b, i, [pal[B][0] + g, pal[B][1] + g, pal[B][2] + g], 1); over(b, i, [pal[A][0] + g, pal[A][1] + g, pal[A][2] + g], a); if (o.gap > 0 && Math.min(u, v, 1 - u, 1 - v) < o.gap / 2) over(b, i, [239, 230, 208], 1); }
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
