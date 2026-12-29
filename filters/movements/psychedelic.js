import { clamp, parseColor, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, backdrop, maskDistance, contours, samplePlane, inkCoverage, sstep } from '../artkit.js';

export const name = 'psychedelic';
export const description = 'Psychedelic poster (Wes Wilson, Moscoso, Haight-Ashbury 1967): melting contour bands ripple out from the subject in vibrating complementary colours, with the image itself held in a few swimming flat inks.';
export const defaults = { bands: 1, ripple: 1, scheme: 'fillmore', seed: 68 };

const SCHEMES = {
  fillmore: { key: '#2a0f4a', body: ['#5a1a9a', '#e6127d', '#ff6a1a', '#ffd21a', '#fff2b0'], rings: ['#ff2f6e', '#17b79a', '#ff8a14', '#4a2bd0'] },
  avalon: { key: '#0e1f4d', body: ['#1238a8', '#0f9ad6', '#22c98a', '#d6ee3a', '#fbfbd0'], rings: ['#ff4a1f', '#1557e0', '#ffc40f', '#e0128a'] },
  electric: { key: '#1b0a2a', body: ['#6a0fd0', '#c81ad6', '#ff3a9a', '#ff9ad0', '#fff0fa'], rings: ['#18e0c0', '#ff2a4a', '#d6ff2a', '#3a2af0'] },
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const S = SCHEMES[o.scheme]; if (!S) throw new Error(`Unknown scheme "${o.scheme}". Use ${Object.keys(SCHEMES).join(', ')}`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, noise = makeNoise(o.seed, 256), bg = backdrop(img), hasBg = bg.share > 0.1, t0 = gauss(crispen(tone(img, { median: 0.5 }), w, h, short / 8, 0.9), w, h, short / 200), g = gauss(bg.ground, w, h, short / 110), t = new Float32Array(n), back = new Float32Array(n), amp = short * 0.012 * o.ripple;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, dx = Math.sin(y / (short * 0.05) + x / (short * 0.2)) * amp, dy = Math.cos(x / (short * 0.06) + y / (short * 0.17)) * amp * 0.7; t[i] = samplePlane(t0, w, h, x + dx, y + dy); back[i] = samplePlane(g, w, h, x + dx, y + dy); }
  const subject = back.map((v) => (hasBg ? 1 - v : 0)), d = hasBg ? gauss(maskDistance(subject, w, h), w, h, short / 70) : null, key = contours(t, w, h, { sigma: short / 190, amount: 15, sharp: 5, floor: 0.12, smooth: short / 40 }), body = S.body.map(parseColor), rings = S.rings.map(parseColor), K = parseColor(S.key), b = newBuf(w, h), cov = inkCoverage(w, h, o.seed, 0.14), L = body.length;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, r = clamp(t[i] * 1.02 * L, 0, L - 0.001), k = Math.floor(r), f = r - k, px = 0.03 * L; let c = body[k]; over(b, i, c, 1); if (k + 1 < L && f > 1 - px) over(b, i, body[k + 1], (f - 1 + px) / px * 0.5);
    if (hasBg && back[i] > 0.02) {                                                                // rings follow the outline, swelling and pinching as they travel
      const warp = (fbm(noise, x / (short * 0.24), y / (short * 0.24), 3) - 0.5) * short * 0.2 * o.ripple + Math.sin(Math.atan2(y - bg.cy * h, x - bg.cx * w) * 9) * short * 0.009, q = (d[i] + warp * sstep(0, short * 0.16, d[i])) / (short * 0.032 / o.bands) + (1 - t[i]) * 0.7, m = Math.floor(q), fr = q - m, col = rings[((m % rings.length) + rings.length) % rings.length], edge = Math.min(fr, 1 - fr) * short * 0.032 / o.bands; c = col.map((v) => v); const a = sstep(0.4, 0.6, back[i]); over(b, i, c, a); over(b, i, K, a * (1 - sstep(short / 900, short / 900 + 1.1, edge)) * 0.9);
      over(b, i, K, (1 - sstep(0.16, 0.42, Math.abs(back[i] - 0.5))) * 0.95);
    }
    over(b, i, K, sstep(0.18, 0.5, key[i]) * (1 - sstep(0.3, 0.6, back[i] * (hasBg ? 1 : 0)))); const v = cov[i]; for (let z = 0; z < 3; z++) b[i * 3 + z] = 255 - (255 - b[i * 3 + z]) * v;
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
