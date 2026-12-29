import { clamp, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, crispen, retone, sampleBuf, sstep, hash, over, hsvToRgb, rgbToHsv, gauss, lerp3 } from '../artkit.js';

export const name = 'videoArt';
export const description = 'Video-wall installation (Nam June Paik, Dara Birnbaum): the image spread over a stack of cathode-ray monitors with bulging glass, phosphor stripes and rolling sync, each set drifting off in its own hue.';
export const defaults = { screens: 3, drift: 1, bulge: 1, phosphor: 0.7, seed: 74 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), noise = makeNoise(o.seed, 256), N = clamp(Math.round(o.screens), 1, 8), nx = Math.max(1, Math.round(w / (short / N) / 1.12)), ny = Math.max(1, Math.round(h / (short / N) * 1.02)), sw = w / nx, sh = h / ny, t = crispen(tone(img, { median: 0.46 }), w, h, short / 8, 0.7), src = retone(img, t.map((v) => 0.03 + v * 0.97), 1.6), b = newBuf(w, h, [16, 15, 17]), light = new Float32Array(w * h * 3), pitch = Math.max(3, Math.round(short / 210));
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, cx = Math.min(nx - 1, Math.floor(x / sw)), cy = Math.min(ny - 1, Math.floor(y / sh)), u = (x / sw - cx - 0.5) * 2, v = (y / sh - cy - 0.5) * 2, id = cy * nx + cx, r = hash(id, 1, o.seed), bez = 0.9, p = 5, d = Math.pow(Math.abs(u / bez) ** p + Math.abs(v / bez) ** p, 1 / p);
    if (d > 1) { const q = 26 + 20 * (1 - Math.abs(v)) + (noise(x / 3, y / 3) - 0.5) * 8, rim = d < 1.035 ? -18 : 0, bevel = Math.max(Math.abs(u), Math.abs(v)) > 0.985 ? -20 : v < -0.93 ? 22 : 0; over(b, i, [q + rim + bevel, q + rim + bevel, q + rim + bevel + 3], 1); if (v > 0.93 && u > 0.7 && Math.hypot(u - 0.84, (v - 0.955) * sh / sw) < 0.014) over(b, i, [255, 60, 40], 1); continue; }
    // curved glass, a slowly rolling picture on some sets, and sideways tearing near the roll bar
    const k = 1 + 0.06 * o.bulge * (u * u + v * v), roll = r > 0.72 ? (hash(id, 2, o.seed) - 0.5) * 0.7 * o.drift : 0; let vv = v * k / (1.06) + roll * 2; const wrap = vv > 1 ? 1 : vv < -1 ? -1 : 0; vv -= wrap * 2; const near = Math.exp(-((vv * wrap + 1) ** 2) * 30), tear = Math.sin(y * 0.9) * 0.012 * near + (hash(y, id, 3) - 0.5) * 0.008 * (r > 0.5 ? o.drift : 0.2);
    const sx = (cx + 0.5 + (u * k / 1.06 / 2 + tear)) * sw, sy = (cy + 0.5 + vv / 2) * sh, ca = 0.004 * short; let c = [sampleBuf(src, w, h, sx - ca, sy)[0], sampleBuf(src, w, h, sx, sy)[1], sampleBuf(src, w, h, sx + ca, sy)[2]];
    const [H, S, V] = rgbToHsv(clamp(c[0]), clamp(c[1]), clamp(c[2])), turn = (hash(id, 5, o.seed) - 0.5) * 0.9 * o.drift, tint = hash(id, 6, o.seed); let q = hsvToRgb((H + turn + 2) % 1, clamp(S * 1.15 + 0.12, 0, 1), V); if (hash(id, 7, o.seed) > 0.62) q = lerp3(q, hsvToRgb(tint, 0.85, V), 0.6 * o.drift); if (hash(id, 8, o.seed) > 0.86) q = q.map((z) => 255 - z); c = lerp3(c, q, clamp(o.drift, 0, 1) * 0.85);
    const m = x % pitch / pitch, tri = [m < 0.34 ? 1 : 0.34, m >= 0.34 && m < 0.67 ? 1 : 0.34, m >= 0.67 ? 1 : 0.34], scan = 0.74 + 0.26 * Math.abs(Math.sin((y / pitch) * Math.PI)), vig = 1 - 0.3 * sstep(0.62, 1, d), gain = 1.5; for (let z = 0; z < 3; z++) { const f = (1 - o.phosphor) + o.phosphor * tri[z] * scan * gain; light[i * 3 + z] = c[z] * 0.9; b[i * 3 + z] = (c[z] * f + 7) * vig; }
    const glare = Math.exp(-((u * 0.9 + v * 0.8 + 0.95) ** 2) * 16) * 0.1 * sstep(1, 0.8, d); over(b, i, [220, 232, 255], glare);
  }
  for (let z = 0; z < 3; z++) { const p = new Float32Array(w * h); for (let i = 0; i < p.length; i++) p[i] = light[i * 3 + z]; const g = gauss(p, w, h, short / 55); for (let i = 0; i < p.length; i++) b[i * 3 + z] += g[i] * 0.17; }       // glow spills over the cabinets
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
