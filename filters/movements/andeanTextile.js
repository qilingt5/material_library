import { parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, tone, crispen, retone, shrink, at3, paletteMatcher, smoothLabels, colourfulness, hash } from '../artkit.js';

export const name = 'andeanTextile';
export const description = 'Andean tapestry weave (Paracas, Wari, Inca): the picture resolved into stepped blocks of cochineal red, ochre, indigo and natural camelid fibre, every colour change outlined in dark yarn, between bands of stepped-fret motifs.';
export const defaults = { columns: 74, outline: 1, bands: true, seed: 6 };

const YARN = ['#231815', '#5a1720', '#a3202c', '#cf5a3a', '#d98f2f', '#edc56a', '#f2e4c4', '#23395c', '#5b7f96', '#4f6a3c', '#a89a5c', '#7a5236', '#d79a94'];
const FRET = ['1111111100000000', '1000000100000000', '1011110100000011', '1010010100001111', '1010000100111111', '1011111111111111', '1000000000000000', '1111111111111111'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), cell = Math.max(3, short / o.columns), W = Math.ceil(w / cell), H = Math.ceil(h / cell), t = crispen(tone(img, { median: 0.5 }), w, h, short / 10, 0.8), src = retone(img, t, 1.7), small = shrink(src, w, h, Math.max(W, H)), pick = paletteMatcher(YARN, { source: src, boost: 1.45, hue: 0.14 + 0.86 * colourfulness(src) }), pal = YARN.map(parseColor);
  let lab = new Uint8Array(W * H); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const q = Math.min(small.h - 1, y) * small.w + Math.min(small.w - 1, x), c = at3(small.buf, q); lab[y * W + x] = pick(c[0], c[1], c[2]); }
  lab = smoothLabels(lab, W, H, YARN.length, 0.62);
  if (o.bands) {                                                                       // two bands of stepped frets frame the scene
    const bh = 10; for (const y0 of [0, H - bh]) for (let r = 0; r < bh; r++) for (let x = 0; x < W; x++) {
      const y = y0 + r; if (y < 0 || y >= H) continue; const unit = Math.floor(x / 16), inv = unit % 2, schemes = [[2, 6], [7, 5], [1, 4], [9, 6]], [a, c] = schemes[unit % 4];
      lab[y * W + x] = r === 0 || r === bh - 1 ? (Math.floor(x / 2) % 2 ? 0 : 5) : FRET[r - 1][inv ? 15 - (x % 16) : x % 16] === '1' ? a : c;
    }
  }
  const b = newBuf(w, h), lw = Math.max(0.9, cell * 0.17) * o.outline, rib = cell / 3, weft = Math.max(1, cell / 6);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const cx = Math.min(W - 1, Math.floor(x / cell)), cy = Math.min(H - 1, Math.floor(y / cell)), v = lab[cy * W + cx], fx = x - cx * cell, fy = y - cy * cell, i = (y * w + x) * 3; let edge = 0;
    if (o.outline > 0) { if (fx < lw && cx > 0 && lab[cy * W + cx - 1] !== v) edge = 1; if (fy < lw && cy > 0 && lab[(cy - 1) * W + cx] !== v) edge = 1; }
    const wy = Math.floor(y / weft), k = 0.8 + 0.26 * Math.sin(Math.PI * ((x / rib + (wy & 1) * 0.5) % 1)) + 0.07 * Math.sin(y / weft * Math.PI * 2) + (hash(cx >> 1, wy, o.seed) - 0.5) * 0.17, c = edge ? pal[0] : pal[v];
    b[i] = c[0] * k + 5; b[i + 1] = c[1] * k + 4; b[i + 2] = c[2] * k + 3;
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
