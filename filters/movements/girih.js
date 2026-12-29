import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, at3, tone, crispen, retone, blurBuf, paletteMatcher, lerp3, withLuma, hash, sstep, relief, light, gauss } from '../artkit.js';

export const name = 'girih';
export const description = 'Islamic geometric tilework (zellij and girih, from Isfahan to the Alhambra): eight-pointed stars and crosses in turquoise, cobalt, saffron and white glaze, locked together by pale strapwork. Each star has its own inner rosette.';
export const defaults = { tiles: 19, strap: 1, gloss: 0.6, strapColor: '#f3ead2', seed: 2 };

const GLAZE = ['#101a2e', '#1c3f86', '#2f74b5', '#1f9aa0', '#7cc9c0', '#1f6b4a', '#7d3a22', '#c98a2b', '#edc558', '#f7efdc'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), S = Math.max(8, short / o.tiles), t = crispen(tone(img, { median: 0.5 }), w, h, short / 10, 0.9), src = blurBuf(retone(img, t, 1.6), w, h, S * 0.16), pick = paletteMatcher(GLAZE, { source: src, boost: 1.45 }), pal = GLAZE.map(parseColor), strap = parseColor(o.strapColor), b = newBuf(w, h), hgt = new Float32Array(w * h), cache = new Map();
  const glaze = (cx, cy, part, dark) => {                                              // one glaze colour per tile piece, taken from the picture beneath it
    const key = `${part}|${Math.round(cx * 4)}|${Math.round(cy * 4)}`; let v = cache.get(key); if (v) return v;
    const x = clamp(Math.round(cx * S), 0, w - 1), y = clamp(Math.round(cy * S), 0, h - 1), c = at3(src, y * w + x), p = pal[pick(...c)], l = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    v = withLuma(p, clamp((l * 0.75 + (0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]) * 0.25) * (dark ? 0.62 : 1), 14, 250)).map((q) => q * (0.94 + hash(Math.round(cx * 4), Math.round(cy * 4), o.seed) * 0.12)); cache.set(key, v); return v;
  };
  const sw = 0.034 * o.strap, aa = 0.8 / S;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = x / S, v = y / S, i0 = Math.round(u), j0 = Math.round(v), fx = u - i0, fy = v - j0, ax = Math.abs(fx), ay = Math.abs(fy), i = y * w + x;
    // star = union of a square and the same square turned 45 degrees; its points touch the neighbours at the cell edge
    const r = 0.3536, sq = Math.max(ax, ay) - r, di = (ax + ay) * 0.7071 - r, star = Math.min(sq, di), inner = Math.min(Math.max(ax, ay) - r * 0.56, (ax + ay) * 0.7071 - r * 0.56);
    let c, e;
    if (star < 0) {
      const a = Math.round((Math.atan2(fy, fx) / (Math.PI / 4)) + 8) % 8, rad = a * Math.PI / 4;
      if (inner < 0) { c = Math.hypot(fx, fy) < 0.075 ? strap : glaze(i0, j0, 'c', false); e = Math.min(-inner, Math.abs(Math.hypot(fx, fy) - 0.075)) * 1.6; } else { c = glaze(i0 + Math.cos(rad) * 0.28, j0 + Math.sin(rad) * 0.28, 'p', true); const ang = Math.atan2(fy, fx) - rad; e = Math.min(-star, inner, Math.abs(Math.PI / 8 - Math.abs(Math.atan2(Math.sin(ang), Math.cos(ang)))) * Math.hypot(fx, fy)) ; }
    } else { const ci = Math.floor(u), cj = Math.floor(v), qx = u - ci - 0.5, qy = v - cj - 0.5, arm = Math.abs(qx) > Math.abs(qy) ? [Math.sign(qx), 0] : [0, Math.sign(qy)], core = Math.max(Math.abs(qx), Math.abs(qy)) < 0.13; c = core ? glaze(ci + 0.5, cj + 0.5, 'x', true) : glaze(ci + 0.5 + arm[0] * 0.3, cj + 0.5 + arm[1] * 0.3, 'a', false); e = Math.min(star, Math.abs(Math.max(Math.abs(qx), Math.abs(qy)) - 0.13)); }
    const main = Math.abs(star), band = 1 - sstep(sw - aa, sw + aa, main), thin = 1 - sstep(sw * 0.32, sw * 0.32 + aa, e);
    over(b, i, c, 1); over(b, i, lerp3(c, strap, 0.55), thin * 0.85 * (1 - band)); over(b, i, strap.map((q) => q * (0.93 + 0.1 * t[i])), band); over(b, i, [36, 30, 34], (1 - sstep(aa * 0.4, aa * 1.5, Math.abs(main - sw))) * 0.55);
    hgt[i] = band > 0.5 ? 0.1 : 0.45 + 0.5 * sstep(0, 0.05, e);
  }
  light(b, relief(gauss(hgt, w, h, Math.max(0.6, S / 34)), w, h, { depth: 1.1 }), 60 * o.gloss);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
