import { clamp, makeNoise, fbm, rampColor, rng } from '../utils.js';
import { flatten, fromBuf, at3, over, tone, retone, blurBuf, gauss, sampleBuf, paintLayers, relief, light, lerp3, sstep, lumaAt, withLuma, backdrop, crispen, flowField } from '../artkit.js';

export const name = 'romanticism';
export const description = 'Romantic sublime (Turner, Friedrich, Aivazovsky): light bursts from the brightest part of the scene and turns the air into a golden vortex; forms dissolve into mist, spray and violet-brown shadow.';
export const defaults = { vortex: 1, glow: 1, mist: 0.6, scumble: 1, seed: 25 };

const AIR = [[0, [34, 26, 40]], [0.25, [86, 62, 62]], [0.5, [176, 124, 70]], [0.75, [240, 196, 112]], [1, [255, 248, 214]]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), t = crispen(tone(img, { median: 0.44 }), w, h, short / 9, 0.7), src = retone(img, t, 1.1), near = gauss(t, w, h, short / 45), flow = flowField(t, w, h, short / 70), broad = gauss(t, w, h, short / 9), bg = backdrop(img);
  let sx = 0, sy = 0, best = -1; for (let y = 0; y < h; y += 4) for (let x = 0; x < w; x += 4) { const s = (broad[y * w + x] + 0.25) * (1.1 - 0.7 * y / h) * (1 - 0.5 * Math.abs(x / w - 0.5)) * (0.3 + 0.7 * bg.ground[y * w + x]); if (s > best) { best = s; sx = x; sy = y; } }
  const warm = blurBuf(src, w, h, short / 420), mid = new Float32Array(n * 3), angle = new Float32Array(n), R = Math.hypot(w, h) * 0.6;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, dx = x - sx, dy = y - sy, r = Math.hypot(dx, dy), a = Math.atan2(dy, dx), q = r / R, turb = fbm(noise, x / (short * 0.2), y / (short * 0.2), 4) - 0.5;
    // smear along rings around the sun: a short arc average, stronger where detail is low
    const arc = (0.03 + 0.09 * sstep(0.05, 0.5, q)) * o.vortex, acc = [0, 0, 0]; let ws = 0;
    for (let k = -4; k <= 4; k++) { const f = Math.exp(-k * k / 8), b = a + (k / 4) * arc + turb * 0.1 * o.vortex, rr = r * (1 + (k / 4) * 0.035 * o.vortex), c = sampleBuf(warm, w, h, sx + Math.cos(b) * rr, sy + Math.sin(b) * rr); acc[0] += c[0] * f; acc[1] += c[1] * f; acc[2] += c[2] * f; ws += f; }
    const keep = 0.66 + 0.32 * clamp(Math.abs(t[i] - near[i]) * 9 + sstep(0.5, 0.9, flow.coherence[i]) * 0.5, 0, 1); let c = lerp3(acc.map((v) => v / ws), at3(warm, i), keep);
    const rays = 0.5 + 0.5 * fbm(noise, a * 3.2 + 50, q * 1.3, 4), sun = Math.exp(-q * 5.2) * 1.1 * o.glow, halo = Math.exp(-q * 2.1) * (0.45 + 0.75 * rays) * o.glow, fog = o.mist * clamp(fbm(noise, x / (short * 0.45) + q * 2, y / (short * 0.16) + 20, 5) * 1.6 - 0.45, 0, 1) * (0.35 + 0.65 * sstep(0.35, 0.8, broad[i]));
    let v = lumaAt(c, 0) / 255; v = clamp(v * (0.72 + 0.42 * halo) + sun * 0.42 * (0.1 + 0.9 * bg.ground[i]) + fog * 0.18, 0, 1); c = lerp3(withLuma(c.map((z) => Math.max(1, z)), v * 255), rampColor(AIR, v), 0.6); if (q > 0.35 && v < 0.6) c = lerp3(c, withLuma([112, 122, 158], v * 255), 0.24 * sstep(0.35, 0.9, q));
    mid[i * 3] = c[0]; mid[i * 3 + 1] = c[1]; mid[i * 3 + 2] = c[2]; { const p = a + Math.PI / 2 + turb * 1.5, k = sstep(0.35, 0.7, flow.coherence[i]); angle[i] = 0.5 * Math.atan2(Math.sin(2 * p) * (1 - k) + Math.sin(2 * flow.angle[i]) * k, Math.cos(2 * p) * (1 - k) + Math.cos(2 * flow.angle[i]) * k); }
  }
  const b = Float32Array.from(mid), hgt = new Float32Array(n), rand = rng(o.seed);
  if (o.scumble > 0) paintLayers(b, hgt, mid, w, h, { sizes: [short / 80, short / 190], length: 5, angle, rand, alpha: 0.3 * o.scumble, bristle: 0.7, dry: 0.75, tolerance: 14, spacing: 1.2, taper: 0.4, colour: (c, r) => { const z = (r() - 0.42) * 38; return [c[0] + z, c[1] + z * 0.9, c[2] + z * 0.6]; } });
  light(b, relief(hgt, w, h, { depth: 0.9 }), 26);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const q = Math.hypot(x - sx, y - sy) / short; over(b, y * w + x, [255, 252, 232], 0.85 * Math.exp(-q * q * 220) * (0.25 + 0.75 * bg.ground[y * w + x]) * o.glow + 0.22 * Math.exp(-q * q * 18) * (0.2 + 0.8 * bg.ground[y * w + x]) * o.glow); }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
