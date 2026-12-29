import { clamp, parseColor, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, retone, shrink, fillPoly, ellipse, lab, colourfulness, stoneSurface, backdrop, relief, light, paperGrain } from '../artkit.js';

export const name = 'suprematism';
export const description = 'Suprematism (Malevich, El Lissitzky): the image reduced to a limited number of floating bars, tilted squares, discs and wedges on white, in black, red, yellow, blue and a few greys, all leaning along two shared diagonals.';
export const defaults = { shapes: 130, tilt: -24, ground: 'auto', seed: 51 };

const PAINT = ['#161414', '#c8281e', '#e9b824', '#1f4a94', '#2f6b4a', '#8f8a80', '#4a4744', '#d98a7c', '#e4a35a', '#8fb0c4', '#cfc8b8', '#f1ece0'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), rand = rng(o.seed), bg = backdrop(img), hasBg = bg.share > 0.12, t = crispen(tone(img, { median: 0.6 }), w, h, short / 7, 0.7), src = retone(img, t.map((v) => 0.05 + v * 0.93), 1.7), s = shrink(src, w, h, 84), W = s.w, H = s.h, n = W * H, pal = PAINT.map(parseColor), PL = pal.map((c) => lab(...c)), hue = 0.12 + 0.88 * colourfulness(src);
  const want = new Float32Array(n * 3), have = new Float32Array(n * 3), paper = o.ground === 'auto' ? (hasBg && night(t, bg.ground) ? '#1b1a1c' : '#f1ece0') : o.ground, g = lab(...parseColor(paper)); for (let i = 0; i < n; i++) { const q = lab(clamp(s.buf[i * 3]), clamp(s.buf[i * 3 + 1]), clamp(s.buf[i * 3 + 2])); const back = hasBg ? bg.ground[Math.min(h - 1, Math.floor(((i / W | 0) + 0.5) * h / H)) * w + Math.min(w - 1, Math.floor((i % W + 0.5) * w / W))] : 0; want.set([q[0], q[1] * 1.3, q[2] * 1.3].map((v, z) => v + (g[z] - v) * back), i * 3); have.set(g, i * 3); }        // the void stays empty: backdrops turn into bare ground
  const A = (o.tilt * Math.PI) / 180, short0 = Math.min(W, H), err = (i, p) => (want[i * 3] - p[0]) ** 2 + hue * ((want[i * 3 + 1] - p[1]) ** 2 + (want[i * 3 + 2] - p[2]) ** 2), placed = [], b = newBuf(w, h, paper);
  const poly = (S) => { const c = Math.cos(S.a), z = Math.sin(S.a), pts = S.kind === 2 ? [[-1, -1], [1, 0], [-1, 1]] : [[-1, -1], [1, -1], [1, 1], [-1, 1]]; return pts.map(([u, v]) => [S.x + u * S.l * c - v * S.t * z, S.y + u * S.l * z + v * S.t * c]); };
  const each = (S, ww, hh, k, cb) => { const T = { ...S, x: S.x * k, y: S.y * k, l: S.l * k, t: S.t * k }; if (S.kind === 1) ellipse(ww, hh, T.x, T.y, T.l, T.l, 0, (i, a) => { if (a > 0.5 || k > 1) cb(i, a); }); else fillPoly(ww, hh, poly(T), (i) => cb(i, 1)); };
  const make = (big) => { const i = pick(), r = rand(), kind = r < 0.76 ? 0 : r < 0.88 ? 1 : 2, l = short0 * (0.04 + rand() * 0.17 * big), thin = rand(); return { kind, x: i % W + 0.5, y: ((i / W) | 0) + 0.5, l, t: kind === 0 ? l * (thin < 0.6 ? 0.12 + rand() * 0.2 : 0.4 + rand() * 0.5) : l * (0.5 + rand() * 0.5), a: A + (rand() < 0.5 ? 0 : Math.PI / 2) + (rand() < 0.16 ? 0.5 : 0) }; };
  const pick = () => { let best = 0, k = 0; for (let q = 0; q < 6; q++) { const i = Math.floor(rand() * n), e = err(i, [have[i * 3], have[i * 3 + 1], have[i * 3 + 2]]); if (e >= best) { best = e; k = i; } } return k; };
  // greedy: try many shapes, keep the one that brings the canvas closest to the picture
  const trial = (S) => { const px = []; each(S, W, H, 1, (i) => px.push(i)); if (px.length < 2) return null; const m = [0, 0, 0]; let before = 0; for (const i of px) { m[0] += want[i * 3]; m[1] += want[i * 3 + 1]; m[2] += want[i * 3 + 2]; before += err(i, [have[i * 3], have[i * 3 + 1], have[i * 3 + 2]]); } for (let z = 0; z < 3; z++) m[z] /= px.length; let k = 0, best = Infinity; for (let p = 0; p < PL.length; p++) { const d = (m[0] - PL[p][0]) ** 2 + hue * ((m[1] - PL[p][1]) ** 2 + (m[2] - PL[p][2]) ** 2); if (d < best) { best = d; k = p; } } let after = 0; for (const i of px) after += err(i, PL[k]); return { S, k, px, gain: before - after }; };
  for (let q = 0; q < o.shapes; q++) {
    const big = 1 - 0.62 * q / o.shapes; let top = null; for (let c = 0; c < 46; c++) { const r = trial(make(big)); if (r && (!top || r.gain > top.gain)) top = r; }
    for (let c = 0; c < 26 && top; c++) { const S = { ...top.S, x: top.S.x + (rand() - 0.5) * 5, y: top.S.y + (rand() - 0.5) * 5, l: top.S.l * (0.8 + rand() * 0.5), t: top.S.t * (0.8 + rand() * 0.5) }, r = trial(S); if (r && r.gain > top.gain) top = r; }
    if (!top || top.gain <= 0) continue; for (const i of top.px) have.set(PL[top.k], i * 3); placed.push(top);
  }
  const surf = stoneSurface(w, h, o.seed), grain = paperGrain(w, h, o.seed, 1.2), hgt = new Float32Array(w * h);
  for (const { S, k } of placed) { const c = pal[k], j = (rand() - 0.5) * 12; each({ ...S, l: S.l * 0.94, t: S.t * 0.9 }, w, h, w / W, (i, a) => { const v = (surf[i] - 0.5) * 26 + j; over(b, i, [c[0] + v, c[1] + v, c[2] + v], a); hgt[i] += 0.12; }); }
  for (let i = 0; i < w * h; i++) { const v = (grain[i] - 0.5) * 12; b[i * 3] += v; b[i * 3 + 1] += v; b[i * 3 + 2] += v; hgt[i] += surf[i] * 0.5; }
  light(b, relief(hgt, w, h, { depth: 1.2 }), 30);
  return fromBuf(b, w, h);
}

/** Dark backdrops get a black ground so that a light subject still stands out. */
function night(t, mask) { let s = 0, m = 1e-6; for (let i = 0; i < t.length; i += 7) if (mask[i] > 0.5) { s += t[i]; m++; } return s / m < 0.36; }

export default { name, description, defaults, apply };
