import { clamp, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, crispen, retone, sampleBuf, samplePlane, backdrop, sstep, lerp3, rgbToHsv, hsvToRgb, hash, over, gauss, relief, light, contours } from '../artkit.js';

export const name = 'futurism';
export const description = 'Italian Futurism (Balla, Boccioni, Severini): the subject repeats along its path of motion with trailing outlines, while straight lines of force slice the air into bright divided wedges. angle sets the direction of travel.';
export const defaults = { angle: 8, speed: 1, echoes: 6, force: 1, colour: 1, seed: 49 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), bg = backdrop(img), hasBg = bg.share > 0.1, solid = hasBg ? gauss(bg.ground.map((v) => 1 - v), w, h, short / 300) : new Float32Array(n).fill(0.5), t = crispen(tone(img, { median: 0.5 }), w, h, short / 8, 0.7), src = retone(img, t.map((v) => 0.06 + v * 0.9), 1.35), key = contours(t, w, h, { sigma: short / 200, amount: 15, sharp: 5, floor: 0.12, smooth: short / 60 }), A = (o.angle * Math.PI) / 180, vx = Math.cos(A), vy = Math.sin(A), N = Math.max(1, Math.round(o.echoes)), step = short * 0.062 * o.speed, b = newBuf(w, h), hgt = new Float32Array(n), dim = hasBg && dark(t, bg.ground), HUES = [0.07, 0.58, 0.13, 0.95, 0.46, 0.78];
  // straight lines of force: three fans of rays from points outside the frame, their overlaps cut the picture into planes
  const F = [[-0.35, 1.25, 0.15], [1.4, 1.1, 0.17], [bg.cx + vx * 1.3, bg.cy - 0.9, 0.2]].map(([x, y, s]) => [x * w, y * h, s]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x; let id = 0, grad = 0, edge = 9; F.forEach(([fx, fy, s], k) => { const a = Math.atan2(y - fy, x - fx) / s + 40, c = Math.floor(a), f = a - c; id = id * 31 + c; grad += (f - 0.5) * (k === 2 ? 0.7 : 1); edge = Math.min(edge, Math.min(f, 1 - f) * s * Math.hypot(x - fx, y - fy)); });
    const pull = hash(id, 3, o.seed), body = solid[i], jump = (pull - 0.5) * step * 0.5 * o.force;
    let c = sampleBuf(src, w, h, x + vx * jump, y + vy * jump), trail = 0, ghost = 0;
    for (let k = N; k >= 1; k--) {                                                                // oldest echo first, newer ones painted over it
      const d = k * step + jump, yy = y + vy * d + Math.sin(k * 1.15) * step * 0.3, xx = x + vx * d, fade = 1 - k / (N + 1.5), s = samplePlane(solid, w, h, xx, yy) * (hasBg ? 1 : 0.55), a = s * fade * (1 - body * (hasBg ? 0.86 : 0.5)), q = sampleBuf(src, w, h, xx, yy); c = lerp3(c, q, a * 0.85); trail = Math.max(trail, a); ghost = Math.max(ghost, samplePlane(key, w, h, xx, yy) * fade * (1 - body * 0.75));
    }
    const [H, S, V] = rgbToHsv(clamp(c[0]), clamp(c[1]), clamp(c[2])), air = (1 - body) * (hasBg ? 1 : 0.8) + 0.12, tint = hsvToRgb((HUES[Math.floor(pull * 6)] + (hash(id, 8, 1) - 0.5) * 0.05 + 1) % 1, 0.74, clamp(V * 0.8 + 0.2, 0, 1)); c = lerp3(hsvToRgb(H, clamp(S * 1.2, 0, 0.95), V), tint, clamp((0.34 + 0.24 * (1 - S)) * o.colour * air, 0, 0.8));
    const dab = 1 + (noise(x / 5 + y / 9, y / 2.4 - x / 7) - 0.5) * 0.2, g = grad * 0.36 * o.force * (0.3 + 0.7 * air); c = c.map((q) => q * (1 + g) * dab + g * 22); over(b, i, c, 1);
    over(b, i, dim ? [250, 232, 196] : [26, 22, 44], sstep(0.16, 0.7, ghost) * (dim ? 0.55 : 0.7)); over(b, i, [250, 240, 212], (1 - sstep(0.2, short / 420 + 0.9, edge)) * 0.5 * o.force * clamp(air, 0, 1)); hgt[i] = noise(x / 3, y / 3) * 0.4 + trail * 0.2;
  }
  light(b, relief(gauss(hgt, w, h, 0.8), w, h, { depth: 1 }), 14);
  return fromBuf(b, w, h);
}

/** True when the backdrop is dark, so trailing outlines are drawn light. */
function dark(t, mask) { let s = 0, m = 1e-6; for (let i = 0; i < t.length; i += 7) if (mask[i] > 0.5) { s += t[i]; m++; } return s / m < 0.42; }

export default { name, description, defaults, apply };
