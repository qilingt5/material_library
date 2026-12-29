import { clamp, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, retone, gauss, ellipse, relief, light, canvasWeave, lab, colourfulness } from '../artkit.js';

export const name = 'actionPainting';
export const description = 'Action painting (Pollock, Krasner): thin enamel flung over raw canvas in looping skeins, pools and splashes. Black, cream, silver and a few source colours build up exactly where the picture needs them.';
export const defaults = { density: 1, splatter: 1, colour: 1, canvas: '#c9b48c', seed: 60 };

const ENAMEL = [[22, 20, 20], [240, 234, 218], [142, 146, 146], [192, 52, 36], [226, 172, 44], [38, 84, 116], [44, 104, 78], [188, 116, 62]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), t = crispen(tone(img, { median: 0.5 }), w, h, short / 8, 0.9), src = retone(img, t, 1.7), b = newBuf(w, h, o.canvas), hgt = new Float32Array(n), weave = canvasWeave(w, h, Math.max(2, short / 260)), hue = (0.1 + 0.5 * colourfulness(src)) * o.colour, E = ENAMEL.map((c) => lab(...c));
  for (let i = 0; i < n; i++) { const g = (weave[i] - 0.5) * 22; b[i * 3] += g; b[i * 3 + 1] += g; b[i * 3 + 2] += g; }
  // which paint does each place want?
  const want = new Uint8Array(n); for (let i = 0; i < n; i++) { const q = lab(clamp(src[i * 3]), clamp(src[i * 3 + 1]), clamp(src[i * 3 + 2])); let best = Infinity; for (let k = 0; k < E.length; k++) { const d = (q[0] - E[k][0]) ** 2 + hue * ((q[1] - E[k][1]) ** 2 + (q[2] - E[k][2]) ** 2) + (k > 2 ? 90 : 0); if (d < best) { best = d; want[i] = k; } } }
  const drop = (x, y, r, k, a = 1) => ellipse(w, h, x, y, r, r * (0.8 + rand() * 0.4), rand() * 3, (i, cov, u, v) => { over(b, i, ENAMEL[k], cov * a); if (cov > 0.4) hgt[i] = Math.max(hgt[i] * 0.55, (1 - (u * u + v * v)) * Math.min(1.6, r * 0.45)); });
  const order = [2, 7, 5, 6, 4, 3, 1, 0, 1, 0, 3, 4], total = 2.35 * n * o.density / (short / 200);
  for (let pass = 0; pass < order.length; pass++) {
    const k = order[pass], main = k < 2, fine = pass > 7; let budget = total / order.length * (main ? 1.8 : 0.8);
    while (budget > 0) {
      let x = rand() * w, y = rand() * h, tries = 0; while (want[(y | 0) * w + (x | 0)] !== k && tries++ < 14) { x = rand() * w; y = rand() * h; } if (tries > 14 && !main && rand() < 0.8) { budget -= short * 0.05; continue; }
      let a = rand() * 6.283, bend = (rand() - 0.5) * 0.24, wd = short / (fine ? 420 : 260) * (0.7 + rand() * 1.1), on = 0; const len = short * (0.15 + rand() * (fine ? 0.35 : 0.6)), step = Math.max(1, wd * 0.8);
      for (let s = 0; s < len; s += step) {                                                       // a thrown line: loops, thickens where the hand slows, stays near its colour
        if (rand() < 0.035) bend = (rand() - 0.5) * 0.42; const probe = short * 0.028; let best = -1, turn = 0; for (const q of [-0.55, 0, 0.55]) { const px = x + Math.cos(a + q) * probe, py = y + Math.sin(a + q) * probe; if (px < 0 || py < 0 || px >= w || py >= h) continue; const j = (py | 0) * w + (px | 0), ok = (want[j] === k ? 1 : 0) + rand() * 0.45 + (q ? 0 : 0.15); if (ok > best) { best = ok; turn = q; } }
        a += bend * step * 0.35 + turn * 0.2; x += Math.cos(a) * step; y += Math.sin(a) * step; if (x < 0 || y < 0 || x >= w || y >= h) break; const hit = want[(y | 0) * w + (x | 0)] === k; on = on * 0.93 + (hit ? 0.07 : 0); const r = wd * (0.55 + 0.6 * Math.abs(Math.sin(s / short * 17 + bend * 40))) * (hit ? 1.12 : 0.5); if (r > 0.35) drop(x, y, r, k, hit ? 1 : 0.8); if (rand() < 0.012 * o.splatter) drop(x + (rand() - 0.5) * wd * 9, y + (rand() - 0.5) * wd * 9, wd * (0.3 + rand()), k);
      }
      budget -= len;
    }
  }
  for (let q = 0; q < 26 * o.splatter; q++) { const x = rand() * w, y = rand() * h, k = want[(y | 0) * w + (x | 0)], R = short * (0.01 + rand() * 0.012); drop(x, y, R, k); for (let s = 0; s < 16; s++) { const a = rand() * 6.283, d = R * (1.2 + rand() * rand() * 7); drop(x + Math.cos(a) * d, y + Math.sin(a) * d, R * (0.08 + rand() * 0.24), k); } }
  light(b, relief(gauss(hgt, w, h, 0.6), w, h, { depth: 0.55 }), 44);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
