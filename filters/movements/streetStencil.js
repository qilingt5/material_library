import { clamp, parseColor, makeNoise, fbm, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, backdrop, smoothLabels, stoneSurface, sstep, hash, brush } from '../artkit.js';

export const name = 'streetStencil';
export const description = 'Street-art stencil (Blek le Rat, Banksy, Obey): two or three spray layers through cut card onto a weathered concrete or brick wall, with soft overspray, drips from the heaviest areas and one red accent.';
export const defaults = { wall: 'concrete', accent: '#c8231c', layers: 3, drips: 1, wear: 0.5, seed: 70 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!['concrete', 'brick'].includes(o.wall)) throw new Error(`Unknown wall "${o.wall}". Use concrete or brick`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), rand = rng(o.seed), bg = backdrop(img), hasBg = bg.share > 0.1, g = gauss(bg.ground, w, h, short / 160), t = gauss(crispen(tone(img, { median: 0.52 }), w, h, short / 8, 1), w, h, short / 170), surf = stoneSurface(w, h, o.seed), b = newBuf(w, h), K = clamp(Math.round(o.layers), 1, 4), raw = new Uint8Array(n), bw = short / 7, bh = short / 17;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {                              // the wall
    const i = y * w + x, st = fbm(noise, x / (short * 0.5), y / (short * 0.7), 4), damp = fbm(noise, x / (short * 0.05), y / (short * 0.9) + 7, 3); let c;
    if (o.wall === 'brick') { const row = Math.floor(y / bh), u = x / bw + (row % 2) * 0.5, col = Math.floor(u), m = Math.min((u - col) * bw, (1 - u + col) * bw, y - row * bh, (row + 1) * bh - y), r = hash(col, row, o.seed), q = 0.82 + 0.3 * r + (surf[i] - 0.5) * 0.5, mortar = 1 - sstep(short / 210, short / 130, m + (surf[i] - 0.5) * 2); c = [168 * q, 96 * q, 76 * q]; c = c.map((v, z) => v + ([176, 168, 154][z] - v) * mortar); } else { const q = 176 + (st - 0.5) * 60 + (surf[i] - 0.5) * 52 - sstep(0.6, 0.8, damp) * 16; c = [q, q * 0.985, q * 0.95]; const seam = Math.abs(((x / short + 0.31) % 0.9) - 0.45) * short; if (seam < short / 330 + 0.5) c = c.map((v) => v * 0.78); }
    over(b, i, c, 1); raw[i] = clamp(Math.floor(clamp(t[i] - 0.06, 0, 0.999) * (K + 1)), 0, K);
  }
  // cut card: smooth islands only, no slivers
  const lb = smoothLabels(raw, w, h, K + 1, short / 150), inks = [[20, 19, 21], [92, 92, 96], [158, 158, 160], [206, 205, 200]].slice(0, K);
  const white = new Float32Array(n); for (let i = 0; i < n; i++) white[i] = hasBg ? 1 - sstep(0.4, 0.6, g[i]) : 1; const halo = gauss(white, w, h, short / 55);
  if (hasBg) for (let i = 0; i < n; i++) { const speck = hash(i % w, (i / w) | 0, 3) < halo[i] * 0.55 ? 0.5 : 0; over(b, i, [238, 236, 230], clamp(white[i] * 0.9 + (halo[i] * 0.4 + speck * halo[i]) * (1 - white[i]), 0, 1) * (0.8 + 0.2 * surf[i])); }
  for (let k = K - 1; k >= 0; k--) {
    const m = new Float32Array(n); for (let i = 0; i < n; i++) m[i] = lb[i] <= k && (hasBg ? g[i] < 0.5 : true) ? 1 : 0; const soft = gauss(m, w, h, Math.max(0.6, short / 700)), spray = gauss(m, w, h, short / 85);
    for (let i = 0; i < n; i++) { const x = i % w, y = (i / w) | 0, dust = hash(x, y, k + 11) < spray[i] * spray[i] * 0.5 ? 0.45 : 0, dens = 0.9 + 0.16 * (noise(x / (short * 0.06), y / (short * 0.06) + k * 9) - 0.5) * 2, a = Math.max(soft[i] * dens, (spray[i] * 0.16 + dust) * (1 - soft[i]) * (k === 0 ? 1 : 0.6)); over(b, i, inks[k], clamp(a, 0, 1) * (1 - 0.6 * o.wear * sstep(0.62, 0.78, surf[i] * 0.55 + fbm(noise, x / (short * 0.12), y / (short * 0.12) + 30, 4) * 0.55))); }
    if (k === 0 && o.drips > 0) {                                                                 // heavy black runs
      const hgt = new Float32Array(n); let left = Math.round(15 * o.drips);
      for (let q = 0; q < 500 && left > 0; q++) { const x = Math.floor(rand() * w), y = Math.floor(rand() * h * 0.86); if (!m[y * w + x]) continue; let e = y; while (e < h - 1 && m[e * w + x]) e++; if (e >= h - 4 || e - y < short * 0.035) continue; const len = short * (0.04 + rand() * rand() * 0.24), path = []; for (let s = 0; s <= 8; s++) path.push(x + (noise(s * 0.4, q) - 0.5) * 2, e - 3 + len * s / 8); const wd = short / 230 * (0.8 + rand() * 0.8); brush(b, hgt, w, h, path, { width: wd * 2, color: inks[0], alpha: 0.93, bristle: 0, taper: 0.08, rand }); left--; }
    }
  }
  if (o.accent) {                                                                                 // one red element: a sprayed disc behind the subject, or a tag bar where there is no backdrop
    const c = parseColor(o.accent), r = short * 0.15, cx = clamp(bg.cx * w + short * (bg.cx > 0.5 ? -0.32 : 0.32), r, w - r), cy = clamp(bg.cy * h - short * 0.3, r, h - r); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, d = Math.hypot(x - cx, y - cy) - r * 0.72, free = hasBg ? sstep(0.4, 0.7, g[i]) * (1 - clamp(halo[i], 0, 1) * 0.5) : t[i] > 0.5 ? 0.8 : 0, a = Math.max(sstep(1, -1.2, d), clamp(1 - d / (r * 0.5), 0, 1) ** 2 * 0.3 + (hash(x, y, 77) < clamp(1 - d / (r * 0.7), 0, 1) ** 2 * 0.4 ? 0.4 : 0)); over(b, i, c, a * free * 0.93); }
  }
  for (let i = 0; i < n; i++) { const s = (surf[i] - 0.5) * 20; b[i * 3] += s; b[i * 3 + 1] += s; b[i * 3 + 2] += s; }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
