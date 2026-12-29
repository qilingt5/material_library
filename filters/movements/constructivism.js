import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, crispen, gauss, backdrop, paperGrain, inkCoverage, contours, fillPoly, ellipse, sstep } from '../artkit.js';

export const name = 'constructivism';
export const description = 'Constructivist poster (Rodchenko, Klutsis, the Stenbergs): a hard black line-screen photograph on raw stock, driven by a red disc, diagonal beams and bars behind and across the subject.';
export const defaults = { red: '#c9281c', ink: '#17130f', paper: '#ecdfc3', second: '#8f8a7c', angle: -32, geometry: true, screen: 1, seed: 52 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, bg = backdrop(img), hasBg = bg.share > 0.1, g = gauss(bg.ground, w, h, short / 260), t = crispen(tone(img, { median: 0.52 }), w, h, short / 8, 1), soft = gauss(t, w, h, short / 300), key = contours(t, w, h, { sigma: short / 260, amount: 16, sharp: 5, floor: 0.12 }), red = parseColor(o.red), ink = parseColor(o.ink), second = parseColor(o.second), b = newBuf(w, h, o.paper), A = (o.angle * Math.PI) / 180, c = Math.cos(A), s = Math.sin(A), cx = bg.cx * w, cy = bg.cy * h, plate = new Float32Array(n), plate2 = new Float32Array(n), front = new Float32Array(n), black = new Float32Array(n);
  const bar = (dist, thick, from, to, cb) => { const p = (u, v) => [cx + u * c - v * s, cy + u * s + v * c]; fillPoly(w, h, [p(from, dist - thick / 2), p(to, dist - thick / 2), p(to, dist + thick / 2), p(from, dist + thick / 2)], cb); }, L = Math.hypot(w, h);
  if (o.geometry) {
    ellipse(w, h, cx + short * 0.1 * Math.sign(0.5 - bg.cx || 1), cy - short * 0.1, short * 0.4, short * 0.4, 0, (i, a) => { plate[i] = Math.max(plate[i], a); });
    for (const [d, k] of [[-0.62, 0.05], [-0.54, 0.022], [0.52, 0.09]]) bar(short * d, short * k, -L, L, (i) => { plate[i] = 1; });
    for (const [d, k] of [[-0.46, 0.03], [0.62, 0.03]]) bar(short * d, short * k, -L, L, (i) => { plate2[i] = 1; });
    bar(short * 0.43, short * 0.075, -L, short * 0.12, (i) => { front[i] = 1; }); for (let k = 0; k < 7; k++) bar(short * (0.3 + k * 0.018), short * 0.008, short * 0.26, L, (i) => { black[i] = 1; });
  }
  const P = Math.max(3, short / 105), cov = inkCoverage(w, h, o.seed, 0.24), cov2 = inkCoverage(w, h, o.seed + 1, 0.2), grain = paperGrain(w, h, o.seed, 1.4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, gr = (grain[i] - 0.5) * 20, back = hasBg ? g[i] : sstep(0.72, 0.86, soft[i]); b[i * 3] += gr; b[i * 3 + 1] += gr; b[i * 3 + 2] += gr; stain(b, i, second, plate2[i] * 0.8 * back); over(b, i, red, plate[i] * back * cov2[i]);
    // photograph as a single-direction line screen: solid blacks, open lights
    const u = (x * -s + y * c) / P, f = Math.abs(u - Math.floor(u) - 0.5) * 2, d = 1 - soft[i], a0 = sstep(-0.12, 0.12, clamp((d - 0.2) * 1.75, 0, 1.2) * o.screen + (o.screen < 0.5 ? 0.4 : 0) - f) * (d > 0.2 ? 1 : 0), a = Math.max(a0, sstep(0.72, 0.8, d), sstep(0.3, 0.6, key[i])) * (1 - back);
    over(b, i, [246, 236, 212], (1 - back) * 0.9 * (hasBg ? 1 : 0.4)); over(b, i, ink, a * cov[i]); over(b, i, ink, black[i] * cov[i] * 0.95); over(b, i, red, front[i] * cov2[i] * 0.97); if (front[i]) stain(b, i, ink, a * 0.28);
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
