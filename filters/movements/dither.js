import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, crispen, retone, shrink, colourfulness, lab } from '../artkit.js';

export const name = 'dither';
export const description = 'Early computer graphics: the picture at the resolution and palette of an old machine. palette: mac, gameboy, cga, c64, ega or a list of colours; pattern: bayer, atkinson or floyd error diffusion.';
export const defaults = { palette: 'c64', pattern: 'bayer', width: 240 };

const PALETTES = {
  mac: ['#101014', '#f4f4ee'], gameboy: ['#0f380f', '#306230', '#8bac0f', '#c6d44a'], cga: ['#0a0a10', '#55ffff', '#ff55ff', '#ffffff'],
  c64: ['#000000', '#ffffff', '#813338', '#75cec8', '#8e3c97', '#56ac4d', '#2e2c9b', '#edf171', '#8e5029', '#553800', '#c46c71', '#4a4a4a', '#7b7b7b', '#a9ff9f', '#706deb', '#b2b2b2'],
  ega: ['#000000', '#0000aa', '#00aa00', '#00aaaa', '#aa0000', '#aa00aa', '#aa5500', '#aaaaaa', '#555555', '#5555ff', '#55ff55', '#55ffff', '#ff5555', '#ff55ff', '#ffff55', '#ffffff'],
};
const BAYER = [0, 32, 8, 40, 2, 34, 10, 42, 48, 16, 56, 24, 50, 18, 58, 26, 12, 44, 4, 36, 14, 46, 6, 38, 60, 28, 52, 20, 62, 30, 54, 22, 3, 35, 11, 43, 1, 33, 9, 41, 51, 19, 59, 27, 49, 17, 57, 25, 15, 47, 7, 39, 13, 45, 5, 37, 63, 31, 55, 23, 61, 29, 53, 21];
const KERNELS = { floyd: [[1, 0, 7 / 16], [-1, 1, 3 / 16], [0, 1, 5 / 16], [1, 1, 1 / 16]], atkinson: [[1, 0, 1 / 8], [2, 0, 1 / 8], [-1, 1, 1 / 8], [0, 1, 1 / 8], [1, 1, 1 / 8], [0, 2, 1 / 8]] };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const list = Array.isArray(o.palette) ? o.palette : PALETTES[o.palette];
  if (!list) throw new Error(`Unknown palette "${o.palette}". Use ${Object.keys(PALETTES).join(', ')} or a list of colours`);
  if (o.pattern !== 'bayer' && !KERNELS[o.pattern]) throw new Error(`Unknown pattern "${o.pattern}". Use bayer, atkinson or floyd`);
  const { width: w, height: h } = img, short = Math.min(w, h), pal = list.map(parseColor), few = pal.length <= 4, t = crispen(tone(img, { median: 0.48 }), w, h, short / 9, 0.7), src = retone(img, t, 1.5), s = shrink(src, w, h, Math.min(Math.max(w, h), Math.round(o.width * (w >= h ? 1 : h / w)))), W = s.w, H = s.h, P = pal.map((c) => lab(...c)), hue = few ? 0.12 * colourfulness(src) : 1, buf = s.buf, pick = new Uint8Array(W * H), spread = few ? 255 / pal.length * 1.05 : 74;
  const nearest = (r, g, b) => { const q = lab(clamp(r), clamp(g), clamp(b)); let best = Infinity, k = 0; for (let p = 0; p < P.length; p++) { const d = (q[0] - P[p][0]) ** 2 + hue * ((q[1] - P[p][1]) ** 2 + (q[2] - P[p][2]) ** 2); if (d < best) { best = d; k = p; } } return k; };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = y * W + x, j = i * 3;
    if (o.pattern === 'bayer') { const d = ((BAYER[(y & 7) * 8 + (x & 7)] + 0.5) / 64 - 0.5) * spread; pick[i] = nearest(buf[j] + d, buf[j + 1] + d, buf[j + 2] + d); } else { const k = nearest(buf[j], buf[j + 1], buf[j + 2]), e = [0, 1, 2].map((z) => clamp(buf[j + z], -60, 315) - pal[k][z]); pick[i] = k; for (const [dx, dy, f] of KERNELS[o.pattern]) { const nx = x + dx, ny = y + dy; if (nx < 0 || nx >= W || ny >= H) continue; const q = (ny * W + nx) * 3; for (let z = 0; z < 3; z++) buf[q + z] += e[z] * f; } }
  }
  const b = newBuf(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = pal[pick[Math.min(H - 1, Math.floor(y * H / h)) * W + Math.min(W - 1, Math.floor(x * W / w))]], i = (y * w + x) * 3; b[i] = c[0]; b[i + 1] = c[1]; b[i + 2] = c[2]; }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
