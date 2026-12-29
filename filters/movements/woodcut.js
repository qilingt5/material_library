import { clamp, parseColor, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, contours, flowField, lic, inkCoverage, sstep, hash, lerp3 } from '../artkit.js';

export const name = 'woodcut';
export const description = 'Northern Renaissance woodcut (Dürer, Holbein): black relief lines that swell and taper as they wrap around form, open whites, solid blacks and a firm outline. tones: 1 adds the coloured block of a chiaroscuro woodcut, with highlights cut out of it.';
export const defaults = { spacing: 1, tones: 0, block: '#b99a5e', outline: 1, contrast: 1.15, ink: '#1a1613', paper: '#efe4cb', seed: 14 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, sp = Math.max(1, short / 420) * o.spacing, t = crispen(tone(img, { median: 0.56, contrast: o.contrast }), w, h, short / 8, 0.7), soft = gauss(t, w, h, short / 200), flow = flowField(t, w, h, short / 34), noise = makeNoise(o.seed, 256);
  // where form gives no direction, lines fall back to a gentle curve across the block
  const ang = new Float32Array(n); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, k = sstep(0.25, 0.6, flow.coherence[i]), base = 0.18 + (noise(x / (short * 0.5), y / (short * 0.5)) - 0.5) * 0.9, a = flow.angle[i]; ang[i] = 0.5 * Math.atan2(Math.sin(2 * base) * (1 - k) + Math.sin(2 * a) * k, Math.cos(2 * base) * (1 - k) + Math.cos(2 * a) * k); }
  // band-passed noise smeared along the form gives evenly spaced lines; thresholding it by tone sets their weight
  const seedN = new Float32Array(n); for (let i = 0; i < n; i++) seedN[i] = hash(i % w, (i / w) | 0, o.seed);
  const a = gauss(seedN, w, h, sp * 1.05), c = gauss(seedN, w, h, sp * 2.1), band = new Float32Array(n); for (let i = 0; i < n; i++) band[i] = a[i] - c[i];
  let ln = lic(band, ang, w, h, short / 22); ln = lic(ln, ang, w, h, short / 60); const step = Math.max(1, Math.floor(n / 20000)), s = []; for (let i = 0; i < n; i += step) s.push(ln[i]); s.sort((p, q) => p - q);
  const rank = (v) => { let lo = 0, hi = s.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (s[m] < v) lo = m + 1; else hi = m; } return lo / s.length; };
  const key = contours(t, w, h, { sigma: short / 300, amount: 18, sharp: 5, along: flow.angle, smooth: short / 100 }), cover = inkCoverage(w, h, o.seed, 0.22), b = newBuf(w, h, o.paper), ink = parseColor(o.ink), paper = parseColor(o.paper), block = parseColor(o.block), spread = Math.max(0.02, 0.09 / sp);
  for (let i = 0; i < n; i++) {
    const d = 1 - soft[i], w0 = sstep(0.1, 0.86, d) * 0.96, r = rank(ln[i]); let v = sstep(-spread, spread, w0 - r) * (w0 > 0.02 ? 1 : 0); v = Math.max(v, sstep(0.84, 0.92, d)); v = Math.max(v, clamp(key[i] * 1.25 * o.outline, 0, 1));
    if (o.tones > 0) { const light = sstep(0.66, 0.74, soft[i] + (0.5 - r) * 0.22), mid = sstep(0.5, 0.56, d + (r - 0.5) * 0.06); over(b, i, lerp3(block, paper, light), 0.95 * cover[i]); if (o.tones > 1) over(b, i, block.map((q) => q * 0.62), mid * 0.9); }
    over(b, i, ink, v * clamp(cover[i] * 1.06, 0, 0.98));
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
