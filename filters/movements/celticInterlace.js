import { parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, at3, tone, crispen, retone, blurBuf, gauss, paletteMatcher, sstep, hash, lerp3, lumaAt, withLuma } from '../artkit.js';

export const name = 'celticInterlace';
export const description = 'Insular interlace, after the Book of Kells and Lindisfarne: the picture woven from over-and-under knotwork ribbons. Ribbon width and colour follow the image; broken crossings turn the plait into knots.';
export const defaults = { cells: 34, knots: 0.3, ribbon: 1, ground: '#1c1512', seed: 7 };

const DYES = ['#6b2a22', '#b23a22', '#d98a2b', '#edc552', '#f4e6bd', '#2f6e4e', '#7fae7c', '#2c4a7c', '#7d9cc0', '#6d3f68'];
const T = 40;       // resolution of the ribbon distance tables

/** Distance from each point of a unit cell to a ribbon that runs corner to corner; a broken end leaves parallel to the wall. */
const table = (sa, sb) => {
  // A = (0,0), B = (1,1). state 0 = crossing (leaves diagonally), 1 = wall horizontal, 2 = wall vertical
  const off = 0.2, dir = [[0.45, 0.45], [0.62, 0], [0, 0.62]], A = sa === 1 ? [0, off] : sa === 2 ? [off, 0] : [0, 0], B = sb === 1 ? [1, 1 - off] : sb === 2 ? [1 - off, 1] : [1, 1];
  const c1 = [A[0] + dir[sa][0], A[1] + dir[sa][1]], c2 = [B[0] - dir[sb][0], B[1] - dir[sb][1]], P = [];
  for (let k = 0; k <= 40; k++) { const t = k / 40, u = 1 - t; P.push([0, 1].map((q) => u * u * u * A[q] + 3 * u * u * t * c1[q] + 3 * u * t * t * c2[q] + t * t * t * B[q])); }
  const d = new Float32Array(T * T);
  for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) { let m = 9; for (const p of P) m = Math.min(m, Math.hypot((x + 0.5) / T - p[0], (y + 0.5) / T - p[1])); d[y * T + x] = m; }
  return d;
};
let TABLES = null;

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!TABLES) TABLES = [0, 1, 2].map((a) => [0, 1, 2].map((b) => table(a, b)));
  const { width: w, height: h } = img, short = Math.min(w, h), S = Math.max(5, short / o.cells), t = crispen(tone(img, { median: 0.5 }), w, h, short / 12, 1.2), src = blurBuf(retone(img, t, 1.6), w, h, S * 0.45), tt = gauss(t, w, h, S * 0.4);
  const b = newBuf(w, h, o.ground), ground = parseColor(o.ground), pick = paletteMatcher(DYES, { source: src, boost: 1.4 }), pal = DYES.map(parseColor);
  // node (i,j) with i+j odd is a crossing; some are broken by a wall, so ribbons turn back and form knots
  const state = (i, j) => (hash(i, j, o.seed) < o.knots ? (hash(i, j, o.seed + 9) < 0.5 ? 1 : 2) : 0);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = x / S, v = y / S, i = Math.floor(u), j = Math.floor(v), fx = u - i, fy = v - j, p = y * w + x, flip = (i + j) % 2 === 0;   // flip: ribbon runs top-right to bottom-left
    const ax = flip ? 1 - fx : fx, A = flip ? state(i + 1, j) : state(i, j), B = flip ? state(i, j + 1) : state(i + 1, j + 1), tx = Math.min(T - 1, (ax * T) | 0), ty = Math.min(T - 1, (fy * T) | 0);
    const lum = tt[p], half = (0.13 + 0.2 * lum) * o.ribbon, aa = 1 / S;
    let d = TABLES[A][B][ty * T + tx], cut = 0;
    // at a true crossing one ribbon lies on top: in the lower ribbon's cell draw the upper one across, with a gap beside it
    for (const [nx, ny, st, near] of [[flip ? i + 1 : i, j, A, Math.hypot(ax, fy)], [flip ? i : i + 1, j + 1, B, Math.hypot(1 - ax, 1 - fy)]]) {
      if (st || near > 0.72 || flip === (nx % 2 === 0)) continue;
      const q = Math.abs(flip ? (u - nx) - (v - ny) : (u - nx) + (v - ny)) * 0.7071;
      if (q < half + aa) { d = q; cut = 0; } else cut = Math.max(cut, 1 - sstep(half + 0.06, half + 0.06 + aa * 1.4, q));
    }
    const body = (1 - sstep(half - aa * 0.7, half + aa * 0.7, d)) * (1 - cut);
    if (body <= 0) { over(b, p, lerp3(ground, at3(src, p), 0.22 * lum), 1); continue; }
    const c = at3(src, p), dye = pal[pick(c[0], c[1], c[2])], col = lerp3(dye, withLuma(dye, 40 + lum * 205), 0.6), core = 1 - sstep(0, half, d);
    over(b, p, lerp3(ground, at3(src, p), 0.22 * lum), 1);
    over(b, p, lerp3([24, 16, 12], lerp3(col, [255, 246, 220], 0.22 * core), sstep(half * 0.98, half * 0.76, d)), body);
    if (d < half * 0.16) over(b, p, lumaAt(b, p) > 120 ? [70, 40, 24] : [246, 226, 170], 0.42 * body);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
