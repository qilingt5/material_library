import { clamp, parseColor, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, stain, tone, crispen, gauss, samplePlane, paperGrain, line, hash } from '../artkit.js';

export const name = 'plotter';
export const description = 'Pen-plotter drawing (Vera Molnár, Frieder Nake, computer art of the 1960s onward): one continuous pen line per row whose wobble grows with darkness. mode: waves, spiral (a single line from the centre) or zigzag.';
export const defaults = { mode: 'waves', rows: 74, ink: '#14213a', paper: '#f7f5ee', amplitude: 1, seed: 77 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!['waves', 'spiral', 'zigzag'].includes(o.mode)) throw new Error(`Unknown mode "${o.mode}". Use waves, spiral or zigzag`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), P = Math.max(4, short / o.rows), t = crispen(tone(img, { median: 0.52 }), w, h, short / 8, 1), soft = gauss(t, w, h, P * 0.45), ink = parseColor(o.ink), b = newBuf(w, h, o.paper), grain = paperGrain(w, h, o.seed, 1.2), cov = new Float32Array(n), pen = Math.max(0.95, short / 620), dark = (x, y) => clamp((0.94 - samplePlane(soft, w, h, x, y)) * 1.12, 0, 1);
  for (let i = 0; i < n; i++) { const g = (grain[i] - 0.5) * 9; b[i * 3] += g; b[i * 3 + 1] += g; b[i * 3 + 2] += g; }
  const seg = (x0, y0, x1, y1) => line(w, h, x0, y0, x1, y1, pen, (i, a) => { cov[i] = Math.max(cov[i], a); });
  const run = (at, length, spacing) => {                                                          // at(s) → [x, y, normal x, normal y]; frequency and height follow the tone
    let phase = 0, px = null, py = null; for (let s = 0; s <= length;) { const [x, y, nx, ny] = at(s), d = dark(x, y), A = spacing * (0.05 + 0.6 * Math.sqrt(d)) * o.amplitude * (d < 0.05 ? 0.2 : 1), q = o.mode === 'zigzag' ? Math.asin(Math.sin(phase)) * 0.6366 : Math.sin(phase), X = x + nx * A * q, Y = y + ny * A * q; if (px !== null) seg(px, py, X, Y); px = X; py = Y; const step = Math.max(0.6, spacing * 0.13); phase += step / spacing * (1.1 + 9.4 * d * d + 2.4 * d); s += step; }
  };
  if (o.mode === 'spiral') { const R = Math.hypot(w, h) / 2, k = P / (2 * Math.PI), th = R / k; let a = 0.5, cum = 0; const table = []; while (a < th) { table.push([cum, a]); const step = P * 0.13 / (k * a); a += Math.min(step, 0.3); cum += k * a * Math.min(step, 0.3); } let j = 0; run((s) => { while (j < table.length - 2 && table[j + 1][0] < s) j++; const A = table[j][1], r = k * A, c = Math.cos(A), z = Math.sin(A); return [w / 2 + c * r, h / 2 + z * r, c, z]; }, cum - 1, P); } else for (let y = P / 2; y < h; y += P) { const drift = (hash(Math.round(y), 1, o.seed) - 0.5) * P * 0.06; run((s) => [s, y + drift, 0, 1], w - 1, P); }
  for (let i = 0; i < n; i++) if (cov[i] > 0) { const x = i % w, y = (i / w) | 0; stain(b, i, ink, cov[i] * (0.86 + 0.2 * (noise(x / 3, y / 3) - 0.5))); }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
