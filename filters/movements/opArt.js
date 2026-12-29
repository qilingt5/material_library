import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, sstep } from '../artkit.js';

export const name = 'opArt';
export const description = 'Op Art (Bridget Riley, Vasarely): hard-edged black and white bands whose bending and thickness alone model the subject, so it swells out of a flat field and hums. mode: waves, rings or discs.';
export const defaults = { mode: 'waves', bands: 62, bulge: 1, angle: 90, ink: '#0f0f12', paper: '#f6f4ee' };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!['waves', 'rings', 'discs'].includes(o.mode)) throw new Error(`Unknown mode "${o.mode}". Use waves, rings or discs`);
  const { width: w, height: h } = img, short = Math.min(w, h), t = crispen(tone(img, { median: 0.5 }), w, h, short / 7, 0.9), P = short / o.bands, form = gauss(t, w, h, short / 38), fine = gauss(t, w, h, Math.max(0.8, P * 0.34)), ink = parseColor(o.ink), b = newBuf(w, h, o.paper), A = (o.angle * Math.PI) / 180, ca = Math.cos(A), sa = Math.sin(A);
  if (o.mode === 'discs') {                                                                        // Vasarely: a warped lattice of discs that swell with tone
    const C = P * 1.35, nx = Math.ceil(w / C) + 1, ny = Math.ceil(h / C) + 1;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; let best = 0; for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { const gx = clamp(Math.floor(x / C) + u, 0, nx), gy = clamp(Math.floor(y / C) + v, 0, ny), cx = (gx + 0.5) * C, cy = (gy + 0.5) * C, j = clamp(cy | 0, 0, h - 1) * w + clamp(cx | 0, 0, w - 1), l = fine[j], q = (gx + gy) % 2 ? 1 : 0.94, r = C * 0.7 * Math.sqrt(clamp(l * 1.02, 0.012, 1)) * q, gxs = form[Math.min(w * h - 1, j + 2)] - form[Math.max(0, j - 2)], sq = 1 - clamp(Math.abs(gxs) * 6 * o.bulge, 0, 0.45); best = Math.max(best, sstep(0.7, -0.7, Math.hypot((x - cx) / sq, y - cy) - r)); } over(b, i, ink, 1 - best); }
    return fromBuf(b, w, h);
  }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, d = o.mode === 'rings' ? Math.hypot(x - w / 2, y - h / 2) : x * ca + y * sa, along = -x * sa + y * ca, wave = o.mode === 'waves' ? Math.sin(along / short * 13) * P * 0.9 : 0;
    // tone lifts the band (displacement) and sets its black share (width)
    const u = (d + wave - form[i] * P * 5.2 * o.bulge) / P + 1000, f = Math.abs(u - Math.floor(u) - 0.5) * 2, share = clamp(0.94 - fine[i] * 0.9, 0.05, 0.95), gx = form[i] - form[Math.max(0, i - 1)], gy = form[i] - form[Math.max(0, i - w)], aa = clamp((2 / P) * (1 + Math.hypot(gx, gy) * P * 5.2 * o.bulge), 0.02, 0.9); over(b, i, ink, sstep(aa * 0.6, -aa * 0.6, f - share));
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
