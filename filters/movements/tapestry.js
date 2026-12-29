import { clamp, parseColor, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, at3, tone, retone, blurBuf, paletteMatcher, hash, lerp3 } from '../artkit.js';

export const name = 'tapestry';
export const description = 'Woven wool tapestry, from the Lady and the Unicorn to the Gobelins: a limited range of plant-dyed yarns on visible warp ribs, with toothed hatching (hachures) where one colour passes into the next.';
export const defaults = { ribs: 170, hachure: 1, fade: 0.2, seed: 13 };

const WOOL = ['#1d2030', '#28406a', '#4f7391', '#93aeb0', '#23432f', '#5d7a45', '#a3a662', '#6e1f24', '#a8372f', '#cf7a5c', '#8a5a2c', '#c99a4a', '#e6cf95', '#f0e4c8', '#6a5148', '#b79a80'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), rib = Math.max(2.4, short / o.ribs), weft = rib * 0.62, t = tone(img, { median: 0.5 }), src = blurBuf(retone(img, t, 1.35), w, h, rib * 0.5);
  const b = newBuf(w, h), pick = paletteMatcher(WOOL, { source: src, boost: 1.25 }), pal = WOOL.map(parseColor), noise = makeNoise(o.seed, 256), cache = new Map();
  const yarn = (cx, cy) => {
    const key = cx * 65536 + cy; let v = cache.get(key); if (v) return v;
    // comb-shaped teeth: neighbouring wefts reach different distances into the next colour area
    const tooth = ((cy % 8) < 4 ? cy % 4 : 3 - (cy % 4)) / 3 - 0.5, x = clamp(Math.round((cx + 0.5) * rib + tooth * rib * 2.6 * o.hachure), 0, w - 1), y = clamp(Math.round((cy + 0.5) * weft), 0, h - 1), c = at3(src, y * w + x), k = tooth * 30 * o.hachure;
    const dye = pal[pick(c[0] + k, c[1] + k, c[2] + k)], n = 1 + (hash(cx >> 2, cy, o.seed) - 0.5) * 0.16 + (fbm(noise, cx / 60, cy / 7, 2) - 0.5) * 0.3;
    v = lerp3(dye.map((q) => q * n), [206, 190, 158], o.fade * 0.55); cache.set(key, v); return v;
  };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const cx = Math.floor(x / rib), odd = cx & 1, cy = Math.floor(y / weft + odd * 0.5), fx = x / rib - cx, fy = y / weft + odd * 0.5 - cy, c = yarn(cx, cy);
    const round = Math.sin(Math.PI * (fx * 0.92 + 0.04)), strand = 0.82 + 0.18 * Math.sin(Math.PI * fy), s = (0.5 + 0.6 * round) * strand + (hash(x, y, 3) - 0.5) * 0.09, i = (y * w + x) * 3;
    b[i] = c[0] * s + 6 * round; b[i + 1] = c[1] * s + 6 * round; b[i + 2] = c[2] * s + 4 * round;
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
