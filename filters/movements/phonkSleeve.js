import { clamp, parseColor, makeNoise, fbm, rng } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, gauss, line, hash, edgeDistance, sstep } from '../artkit.js';

export const name = 'phonkSleeve';
export const description = 'Phonk cover art on a worn record sleeve: hard black-to-magenta duotone, glowing highlights, a light leak, grain, scratches, fold creases and a frayed pale edge.';
export const defaults = { ink: '#c608b9', contrast: 1, glow: 1, leak: 1, grain: 1, scratches: 1, creases: 1, border: 1, seed: 66 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), ink = parseColor(o.ink), t0 = tone(img, { median: 0.31, mix: 0.2 });
  const t = t0.map((v) => clamp(v + o.contrast * 0.8 * (sstep(0.12, 0.9, v) - v), 0, 1)), hi = t.map((v) => sstep(0.62, 0.95, v)), near = gauss(hi, w, h, short / 130), wide = gauss(hi, w, h, short / 28);
  const noise = makeNoise(o.seed, 256), b = newBuf(w, h);
  // black -> deep ink -> ink -> pale, all taken from the one ink colour
  const mixc = (a, c, k) => [a[0] + (c[0] - a[0]) * k, a[1] + (c[1] - a[1]) * k, a[2] + (c[2] - a[2]) * k], black = [9, 0, 12], pale = mixc(ink, [255, 255, 255], 0.9);
  const stops = [[0, black], [0.3, mixc(black, ink, 0.2)], [0.55, mixc(black, ink, 0.52)], [0.82, ink], [0.95, mixc(ink, pale, 0.45)], [1, pale]];
  const colourAt = (v) => { let k = 1; while (k < stops.length - 1 && v > stops[k][0]) k++; return mixc(stops[k - 1][1], stops[k][1], clamp((v - stops[k - 1][0]) / (stops[k][0] - stops[k - 1][0]), 0, 1)); };
  const table = Array.from({ length: 256 }, (_, k) => colourAt(k / 255)), grit = Math.max(1, short / 900);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, u = x / w, v = y / h;
    // one side of the sleeve is lit, the opposite corner falls into black
    const lit = 1 + o.leak * (0.34 * Math.max(0, 1 - u * 1.3) - 0.5 * sstep(0.45, 1.1, u * 0.8 + (1 - v) * 0.5)), mottle = (fbm(noise, (x * 0.8 + y * 0.6) / (short * 0.11), (y * 0.8 - x * 0.6) / (short * 0.11), 4) - 0.5) * 0.11 + (hash(x >> 1, y >> 1, o.seed + 5) - 0.5) * 0.03;
    const c = table[Math.round(clamp(t[i] * lit + 0.1 * o.leak * Math.max(0, 1 - u * 1.6) + mottle, 0, 1) * 255)], gx = Math.floor(x / grit), gy = Math.floor(y / grit), gr = (hash(gx, gy, o.seed) + hash(gx, gy, o.seed + 1) - 1) * 20 * o.grain, glow = clamp((near[i] * 0.4 + wide[i] * 0.6) * o.glow, 0, 1);
    const speck = hash(gx, gy, o.seed + 2) < 0.0016 * o.scratches ? 120 * hash(gx, gy, o.seed + 3) : 0;
    for (let z = 0; z < 3; z++) { const p = c[z] + (255 - c[z]) * glow * (ink[z] / 255) * 0.8 + speck; b[i * 3 + z] = clamp(p + gr * (0.35 + 0.65 * (ink[z] / 255))); }
  }

  const pale3 = mixc(ink, [255, 250, 255], 0.82);
  const mark = (i, a) => { const q = i * 3; for (let z = 0; z < 3; z++) b[q + z] += (pale3[z] - b[q + z]) * a; };
  const R = rng(o.seed + 7);
  /** A wandering, broken crack from (x, y) heading `dir`. */
  const crack = (x, y, dir, len, width, strength) => {
    const steps = Math.max(3, Math.round(len / (short * 0.012)));
    for (let s = 0; s < steps; s++) {
      dir += (R() - 0.5) * 0.55; const nx = x + Math.cos(dir) * len / steps, ny = y + Math.sin(dir) * len / steps, fade = strength * (0.35 + 0.65 * R()) * Math.sin(Math.PI * (s + 0.5) / steps) ** 0.5;
      if (R() > 0.14) line(w, h, x, y, nx, ny, width, (i, a) => mark(i, a * fade));
      x = nx; y = ny;
    }
  };
  const px = Math.max(0.8, short / 750);
  // cracks start near the edges, where a sleeve is handled
  for (let k = 0; k < Math.round(34 * o.scratches); k++) {
    const side = Math.floor(R() * 4), p = R(), inset = R() ** 2 * 0.16, x = side < 2 ? p * w : side === 2 ? inset * w : (1 - inset) * w, y = side >= 2 ? p * h : side === 0 ? inset * h : (1 - inset) * h;
    crack(x, y, R() * Math.PI * 2, short * (0.04 + 0.16 * R()), px * (0.6 + R()), 0.5 + 0.45 * R());
  }
  // fold creases: two long vertical ones near the right edge, one faint horizontal one
  if (o.creases) {
    for (const [at, from, to, s] of [[0.925, 0, 1, 0.95], [0.975, 0.05, 0.95, 0.75], [0.03, 0.45, 1, 0.45]]) crack(w * (at + (R() - 0.5) * 0.02), h * from, Math.PI / 2, h * (to - from), px * 1.5, s * o.creases);
    crack(0, h * (0.08 + 0.1 * R()), 0, w, px, 0.22 * o.creases);
  }
  // the edge of the sleeve has lost its ink
  if (o.border) for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const e = edgeDistance(x, y, w, h) / short, ragged = (noise(x / (short * 0.03), y / (short * 0.03)) - 0.42) * 0.022 + (noise(x / (short * 0.006), y / (short * 0.006)) - 0.5) * 0.008, corner = sstep(0.7, 1, x / w) * sstep(0.82, 1, y / h) * 0.07 * noise(x / (short * 0.045), y / (short * 0.045));
    const a = clamp((0.0035 * o.border + ragged * 0.6 * o.border + corner * o.border - e) * short * 0.6, 0, 1);
    if (a) mark(y * w + x, a * (0.72 + 0.28 * hash(x, y, o.seed + 9)));
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
