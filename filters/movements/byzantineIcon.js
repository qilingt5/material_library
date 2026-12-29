import { clamp, makeNoise, fbm, rampColor } from '../utils.js';
import { kuwahara } from '../oilpaint.js';
import { flatten, fromBuf, toBuf, over, at3, tone, retone, gauss, contours, flowField, lic, backdrop, crackle, relief, light, sstep, lerp3, withLuma, saturate, edgeDistance, hash } from '../artkit.js';

export const name = 'byzantineIcon';
export const description = 'Byzantine icon: burnished gold-leaf ground with a tooled halo around the subject, egg-tempera modelling built from dark olive up to light, fine dark contours, and gold striations (chrysography) on the highlights.';
export const defaults = { halo: true, striations: 0.6, craquelure: 0.4, frame: true, seed: 6 };

const GOLD = [[0, [84, 52, 14]], [0.35, [168, 116, 36]], [0.62, [220, 172, 72]], [0.85, [248, 214, 124]], [1, [255, 242, 190]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.42 }), bg = backdrop(img), noise = makeNoise(o.seed, 256);
  const b = toBuf(kuwahara(fromBuf(retone(img, t, 1.35), w, h), Math.max(2, Math.round(short / 140)))), soft = gauss(t, w, h, short / 200), flow = flowField(t, w, h, short / 60);
  const speck = new Float32Array(n); for (let i = 0; i < n; i++) speck[i] = hash(i % w, (i / w) | 0, 4);
  const hair = lic(gauss(speck, w, h, 0.6), flow.angle, w, h, short / 45), ink = contours(t, w, h, { sigma: short / 330, amount: 16, sharp: 5, along: flow.angle, smooth: 5 });
  const ground = bg.ground, useBg = bg.share > 0.06, leaf = short / 7, hx = bg.cx * w, hy = Math.max(short * 0.2, (bg.cy - 0.1) * h), R = short * 0.3, hgt = new Float32Array(n);
  let mean = 0, dev = 0; for (let i = 0; i < n; i++) mean += hair[i]; mean /= n; for (let i = 0; i < n; i++) dev += (hair[i] - mean) ** 2; dev = Math.sqrt(dev / n) || 1;
  const crack = crackle(w, h, short / 22, { seed: o.seed, width: 0.9, broken: 0.62 - o.craquelure * 0.2, warp: 0.25 });
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, g = useBg ? ground[i] : sstep(0.86, 0.95, soft[i]);
    // tempera: four stepped tones over an olive underpaint, ending in near-white lights
    const q = soft[i] * 4.2, k = (Math.floor(q) + sstep(0.25, 0.75, q - Math.floor(q))) / 4.2, c = at3(b, i);
    let v = withLuma(saturate(c, 1.25), k * 232 + 10);
    v = lerp3(v, [74, 66, 34], 0.42 * (1 - sstep(0.1, 0.5, k))); v = lerp3(v, [250, 236, 204], 0.4 * sstep(0.72, 0.98, k));
    const stripe = sstep(0.75, 1.5, (hair[i] - mean) / dev) * sstep(0.45, 0.8, soft[i]) * o.striations;
    v = lerp3(v, [252, 214, 118], stripe * 0.85); v = lerp3(v, [38, 22, 16], ink[i] * 0.85);
    // gold leaf laid in overlapping squares
    const lx = Math.floor(x / leaf + (hash(Math.floor(y / leaf), 3) - 0.5) * 0.3), ly = Math.floor(y / leaf), fx = x / leaf - Math.floor(x / leaf), fy = y / leaf - ly, seam = Math.min(fx, fy) * leaf < 1.1 ? 0.1 : 0;
    let gt = 0.6 + (hash(lx, ly, o.seed) - 0.5) * 0.12 + (fbm(noise, x / (short * 0.3), y / (short * 0.3), 4) - 0.5) * 0.55 + seam - (hash(x, y, 2) - 0.5) * 0.05, red = 0;
    if (o.halo && useBg) {
      const dx = x - hx, dy = y - hy, r = Math.hypot(dx, dy) / R, a = Math.atan2(dy, dx) / (Math.PI * 2);
      if (r < 1.03) {
        gt += (r < 1 ? 0.1 : 0) + 0.07 * Math.sin(a * Math.PI * 2 * 36) * (r > 0.74 && r < 0.86 ? 1 : 0.25);
        for (const [rr, cnt] of [[0.92, 64], [0.68, 44]]) { const f = a * cnt - Math.floor(a * cnt) - 0.5, dd = Math.hypot(f * rr * R * 2 * Math.PI / cnt, (r - rr) * R) / (short * 0.0065); if (dd < 1) hgt[i] -= (1 - dd) * 0.8 * g; }
        if (Math.abs(r - 1) < 0.014) red = 0.8; if (Math.abs(r - 0.84) < 0.005 || Math.abs(r - 0.76) < 0.005) hgt[i] -= 0.4 * g;
      }
    }
    let gold = rampColor(GOLD, clamp(gt, 0, 1)); if (red) gold = lerp3(gold, [142, 34, 22], red);
    v = lerp3(v, gold, g); b[i * 3] = v[0]; b[i * 3 + 1] = v[1]; b[i * 3 + 2] = v[2];
    over(b, i, [44, 26, 16], crack[i] * 0.5);
    if (o.frame) { const e = edgeDistance(x, y, w, h) / short; if (e < 0.028) over(b, i, [128, 30, 22], 0.92); else if (e < 0.034) over(b, i, [250, 226, 160], 0.8); }
  }
  light(b, relief(hgt, w, h, { depth: 1.4 }), 90);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
