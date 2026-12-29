import { clamp, makeNoise, fbm, rampColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, gauss, hsvToRgb, sstep, hash } from '../artkit.js';

export const name = 'daguerreotype';
export const description = 'Daguerreotype (1839 to the 1850s): a cool image on polished silver with soft mirror sheen, blue solarised highlights, wipe scratches, rainbow tarnish creeping in from the edges and an oval brass mat.';
export const defaults = { tarnish: 0.7, scratches: 0.6, mat: true, sheen: 1, seed: 40 };

const SILVER = [[0, [16, 15, 18]], [0.3, [66, 64, 66]], [0.6, [146, 142, 138]], [0.85, [208, 206, 200]], [1, [226, 232, 240]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), noise = makeNoise(o.seed, 256), t = tone(img, { median: 0.42, mix: 0 }), soft = gauss(t, w, h, short / 420), glow = gauss(t, w, h, short / 40), b = newBuf(w, h), rx = w * 0.43, ry = h * 0.455;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, u = (x - w / 2) / rx, v = (y - h / 2) / ry, p = 3.1, r = Math.pow(Math.abs(u) ** p + Math.abs(v) ** p, 1 / p), oval = o.mat ? r : Math.max(Math.abs(x / w - 0.5), Math.abs(y / h - 0.5)) * 2.04;
    let l = clamp(soft[i] * 0.88 + glow[i] * 0.14, 0, 1); l = clamp(l * (1 - 0.35 * sstep(0.6, 1.05, oval)), 0, 1); let c = rampColor(SILVER, l);
    if (l > 0.8) c = [c[0] - (l - 0.8) * 90, c[1] - (l - 0.8) * 30, c[2] + (l - 0.8) * 40];                    // overexposed whites turn faintly blue
    const sheen = Math.sin((x / w) * 2.1 + (y / h) * 1.3 + fbm(noise, x / (short * 0.7), y / (short * 0.7), 2)) * 9 * o.sheen; c = c.map((q) => q + sheen);
    const ring = oval + (fbm(noise, x / (short * 0.13), y / (short * 0.13), 5) - 0.5) * 0.34, k = sstep(0.8, 1.06, ring) * o.tarnish; if (k > 0) { const hue = hsvToRgb((0.62 - (ring - 0.8) * 2.4 + 3) % 1, 0.55, 0.34 + l * 0.5); for (let z = 0; z < 3; z++) c[z] += (hue[z] - c[z]) * k * 0.62; }
    b[i * 3] = c[0]; b[i * 3 + 1] = c[1]; b[i * 3 + 2] = c[2];
    const row = Math.floor(y + x * 0.04 + noise(x / (short * 0.6), 3) * 4), sc = hash(row, 1, o.seed); if (sc > 0.93 && noise(x / (short * 0.12), row) > 0.55) over(b, i, sc > 0.965 ? [226, 228, 230] : [34, 32, 32], 0.17 * o.scratches);
    const spot = noise(x / (short * 0.009), y / (short * 0.009)); if (spot > 0.93) over(b, i, [24, 22, 26], (spot - 0.93) * 6 * o.tarnish);
    if (o.mat && r > 0.985) {                                                          // stamped brass preserver
      const e = r - 1, grain = (hash(x, y, 2) - 0.5) * 16 + (fbm(noise, x / (short * 0.012), y / (short * 0.05), 3) - 0.5) * 26, lit = 150 + 44 * Math.sin((x / w - y / h) * 2.6) + grain, bev = e < 0.012 ? -70 : e < 0.03 ? 46 : 0, bead = e > 0.045 && e < 0.085 ? 26 * Math.sin(Math.atan2(v, u) * 150) : 0, q = lit + bev + bead; over(b, i, [q * 1.02, q * 0.8, q * 0.44], sstep(-0.012, -0.004, e));
    }
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
