import { clamp, parseColor, luma } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, retone, shrink, lab, colourfulness, stoneSurface, sstep } from '../artkit.js';

export const name = 'deStijl';
export const description = 'De Stijl (Mondrian, van Doesburg): the picture divided by black horizontals and verticals where its content changes most, and filled with red, yellow, blue, white, grey and black. Set diagonal: true for van Doesburg\'s tilted Elementarism.';
export const defaults = { cells: 150, line: 1, diagonal: false, white: 0.3, seed: 53 };

const PAINT = ['#f3efe4', '#cf2a1e', '#1f4da0', '#f2c52a', '#1a1817', '#d9d6cc', '#a9a8a2'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), t = crispen(tone(img, { median: 0.56 }), w, h, short / 7, 0.8), src = retone(img, t.map((v) => 0.04 + v * 0.94), 1.8), pal = PAINT.map(parseColor), P = pal.map((c) => lab(...c)), hue = 0.2 + 0.8 * colourfulness(src), rot = o.diagonal ? Math.PI / 4 : 0, c = Math.cos(rot), s = Math.sin(rot), W = o.diagonal ? Math.ceil((w + h) * 0.7072) : w, H = W === w ? h : W;
  // work in a (possibly rotated) frame at low resolution with summed tables for quick variance tests
  const N = 150, k = Math.max(1, Math.max(W, H) / N), gw = Math.max(2, Math.round(W / k)), gh = Math.max(2, Math.round(H / k)), small = shrink(src, w, h, Math.round(Math.max(w, h) / k)), T = [0, 1, 2, 3].map(() => new Float64Array((gw + 1) * (gh + 1)));
  for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
    const u = (x + 0.5) * W / gw - W / 2, v = (y + 0.5) * H / gh - H / 2, px = clamp(Math.round((w / 2 + u * c - v * s) * small.w / w - 0.5), 0, small.w - 1), py = clamp(Math.round((h / 2 + u * s + v * c) * small.h / h - 0.5), 0, small.h - 1), j = (py * small.w + px) * 3, q = [small.buf[j], small.buf[j + 1], small.buf[j + 2]], e = q[0] * q[0] + q[1] * q[1] + q[2] * q[2], a = (y + 1) * (gw + 1) + x + 1; [q[0], q[1], q[2], e].forEach((z, m) => { T[m][a] = z + T[m][a - 1] + T[m][a - gw - 1] - T[m][a - gw - 2]; });
  }
  const sum = (m, r) => T[m][r[3] * (gw + 1) + r[2]] - T[m][r[1] * (gw + 1) + r[2]] - T[m][r[3] * (gw + 1) + r[0]] + T[m][r[1] * (gw + 1) + r[0]], sse = (r) => { const a = (r[2] - r[0]) * (r[3] - r[1]); return a <= 0 ? 0 : sum(3, r) - (sum(0, r) ** 2 + sum(1, r) ** 2 + sum(2, r) ** 2) / a; };
  const split = (r) => { const base = sse(r); let best = { gain: 0 }; for (let ax = 0; ax < 2; ax++) { const lo = r[ax], hi = r[ax + 2], len = hi - lo, min = Math.max(2, Math.round(len * 0.14)); for (let q = lo + min; q <= hi - min; q++) { const A = [...r], B = [...r]; A[ax + 2] = q; B[ax] = q; const g = (base - sse(A) - sse(B)) * (0.72 + 0.28 * Math.sin(Math.PI * (q - lo) / len)); if (g > best.gain) best = { gain: g, A, B }; } } return best; };
  const list = [{ r: [0, 0, gw, gh] }]; list[0].s = split(list[0].r);
  while (list.length < o.cells) { let m = 0; for (let i = 1; i < list.length; i++) if (list[i].s.gain > list[m].s.gain) m = i; const q = list[m].s; if (!(q.gain > 0)) break; list[m] = { r: q.A, s: split(q.A) }; list.push({ r: q.B, s: split(q.B) }); }
  const own = new Int16Array(gw * gh); list.forEach((e, id) => { const a = (e.r[2] - e.r[0]) * (e.r[3] - e.r[1]), m = [0, 1, 2].map((q) => sum(q, e.r) / a), L = lab(...m), l = luma(...m); let b = Infinity; P.forEach((p, q) => { const d = (L[0] - p[0]) ** 2 * 1.2 + hue * ((L[1] * 1.7 - p[1]) ** 2 + (L[2] * 1.7 - p[2]) ** 2) - (q === 0 && l > 120 ? 1400 * o.white : 0) - (q > 0 && q < 4 ? 350 : 0); if (d < b) { b = d; e.k = q; } }); for (let y = e.r[1]; y < e.r[3]; y++) for (let x = e.r[0]; x < e.r[2]; x++) own[y * gw + x] = id; });
  const b = newBuf(w, h), surf = stoneSurface(w, h, o.seed), sx = W / gw, sy = H / gh, lw = short / 150 * o.line;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, dx = x + 0.5 - w / 2, dy = y + 0.5 - h / 2, u = dx * c + dy * s + W / 2, v = -dx * s + dy * c + H / 2, e = list[own[clamp(Math.floor(v / sy), 0, gh - 1) * gw + clamp(Math.floor(u / sx), 0, gw - 1)]], r = e.r, d = Math.min(r[0] ? u - r[0] * sx : 1e9, r[1] ? v - r[1] * sy : 1e9, r[2] < gw ? r[2] * sx - u : 1e9, r[3] < gh ? r[3] * sy - v : 1e9), q = (surf[i] - 0.5) * 16, k2 = pal[e.k]; over(b, i, [k2[0] + q, k2[1] + q, k2[2] + q], 1); over(b, i, [22 + q * 0.4, 20 + q * 0.4, 20 + q * 0.4], 1 - sstep(lw * 0.5 - 0.5, lw * 0.5 + 0.6, d));
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
