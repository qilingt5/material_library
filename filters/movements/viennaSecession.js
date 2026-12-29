import { clamp, makeNoise, fbm, rampColor, parseColor } from '../utils.js';
import { kuwahara } from '../oilpaint.js';
import { flatten, fromBuf, toBuf, over, at3, tone, retone, gauss, backdrop, voronoi, hash, relief, light, sstep, lerp3, contours, flowField } from '../artkit.js';

export const name = 'viennaSecession';
export const description = 'Vienna Secession, golden phase (Klimt): the setting and dark clothing turn into gold and silver leaf packed with spirals, eyes, triangles, chequers and mosaic discs, while the lit parts of the subject stay softly painted.';
export const defaults = { ornament: 1, gold: 1, scale: 1, seed: 30 };

const GOLD = [[0, [70, 42, 12]], [0.35, [156, 106, 30]], [0.62, [214, 164, 62]], [0.85, [246, 212, 118]], [1, [255, 244, 196]]], GEMS = ['#1c1a1e', '#f4ecd8', '#2f5aa0', '#b5352c', '#3f8a5a', '#e8a13a', '#8a5a9a', '#c9ced2'].map(parseColor);

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), t = tone(img, { median: 0.5 }), soft = gauss(t, w, h, short / 34), bg = backdrop(img), g = gauss(bg.ground, w, h, short / 160), paint = toBuf(kuwahara(fromBuf(retone(img, t.map((v) => 0.08 + v * 0.9), 0.9), w, h), Math.max(2, Math.round(short / 150)))), S = short / 13 * o.scale, cells = voronoi(w, h, S, { seed: o.seed, jitter: 0.75 }), flow = flowField(t, w, h, short / 60), ink = contours(t, w, h, { sigma: short / 330, amount: 16, sharp: 4, along: flow.angle, smooth: 7 }), b = new Float32Array(n * 3), hgt = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, k = cells.id[i], sx = cells.sites[k * 2], sy = cells.sites[k * 2 + 1], dx = (x - sx) / S, dy = (y - sy) / S, r = Math.hypot(dx, dy), a = Math.atan2(dy, dx), pick = hash(k, 1, o.seed), c1 = GEMS[Math.floor(hash(k, 2, o.seed) * GEMS.length)], c2 = GEMS[Math.floor(hash(k, 3, o.seed) * GEMS.length)], wear = fbm(noise, x / (short * 0.13), y / (short * 0.13), 4);
    const cover = clamp(Math.max(g[i], bg.share > 0.1 ? 1 - sstep(0.24, 0.36, soft[i]) : 1 - sstep(0.34, 0.46, soft[i])), 0, 1) * o.ornament;
    const lv = clamp(0.38 + soft[i] * 0.36 + (wear - 0.5) * 0.6 + (hash(Math.floor(x / (short / 9)), Math.floor(y / (short / 9)), 8) - 0.5) * 0.07, 0, 1); let c = rampColor(GOLD, lv), up = 0;
    if (cover > 0.01) {
      const edge = cells.edge[i] / S;
      if (pick < 0.3) { const sp = (r * 3.6 - a / (2 * Math.PI) + 10) % 1; if (r < 0.52 && sp < 0.3) { c = pick < 0.1 ? GEMS[0] : rampColor(GOLD, 0.96); up = 0.9; } }          // spirals
      else if (pick < 0.48) { const ey = Math.abs(dy) < 0.2 * Math.cos(clamp(dx * 3.4, -1.57, 1.57)) && Math.abs(dx) < 0.45; if (ey) { c = r < 0.075 ? GEMS[0] : r < 0.14 ? c1 : GEMS[1]; up = 0.7; if (r > 0.14 && Math.abs(dy) > 0.165 * Math.cos(dx * 3.4)) c = GEMS[0]; } }      // eyes
      else if (pick < 0.66) { const u = Math.floor((x / S) * 5), v = Math.floor((y / S) * 5); if (edge > 0.06) { c = (u + v) % 2 ? (hash(k, 4) > 0.5 ? GEMS[0] : c1) : hash(u, v, 3) > 0.7 ? c2 : rampColor(GOLD, 0.8); up = 0.4; } }                    // chequers
      else if (pick < 0.82) { const u = (x / S) * 3.2, v = (y / S) * 3.2, fu = u - Math.floor(u), fv = v - Math.floor(v); if (edge > 0.05 && Math.abs(fu - 0.5) * 2 < fv * 0.92) { c = Math.floor(v) % 2 ? c1 : GEMS[1]; up = 0.5; } }                                 // triangles
      else { const ring = Math.floor(r * 9); if (r < 0.44) { const N = 5 + ring * 5, q = ((a / (2 * Math.PI) + 0.5) * N) % 1; c = ring === 0 ? c1 : q < 0.12 ? rampColor(GOLD, 0.3) : ring % 2 ? c2 : c1; up = 0.6; } }                                      // mosaic discs
      if (edge < 0.025) { c = rampColor(GOLD, 0.2); up = -0.3; }
    }
    let p = at3(paint, i); p = lerp3(p, [238, 206, 158], 0.16); p = lerp3(p, [40, 30, 34], clamp(ink[i], 0, 1) * 0.6); const v = lerp3(p, c, cover); b[i * 3] = v[0]; b[i * 3 + 1] = v[1]; b[i * 3 + 2] = v[2]; hgt[i] = up * cover + wear * 0.5 * cover;
    if (cover > 0.15 && cover < 0.85) over(b, i, [60, 38, 16], 0.5 * (1 - Math.abs(cover - 0.5) / 0.35));
  }
  light(b, relief(gauss(hgt, w, h, 0.8), w, h, { depth: 1.5 }), 62 * o.gold);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
