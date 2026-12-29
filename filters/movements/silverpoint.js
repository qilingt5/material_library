import { clamp, parseColor, makeNoise, fbm } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, crispen, gauss, contours, flowField, backdrop, paperGrain, sstep } from '../artkit.js';

export const name = 'silverpoint';
export const description = 'Renaissance silverpoint on prepared paper (Leonardo, Dürer): fine even hatching for the shadows, white heightening for the lights, and the toned ground left to do the middle values. ground: blue, rose, buff, green or a colour.';
export const defaults = { ground: 'blue', hatch: 1, heightening: 1, contour: 1, seed: 7 };

const GROUNDS = { blue: '#93a6b0', rose: '#d3a594', buff: '#d6c19a', green: '#a3ad93' };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), base = parseColor(GROUNDS[o.ground] || o.ground), noise = makeNoise(o.seed, 256), t = crispen(tone(img, { median: 0.5 }), w, h, short / 7, 0.8), soft = gauss(t, w, h, short / 260), flow = flowField(t, w, h, short / 70), bg = backdrop(img), away = gauss(bg.ground, w, h, short / 60), grain = paperGrain(w, h, o.seed, 1.3), wash = gauss(t, w, h, short / 120);
  const ink = contours(t, w, h, { sigma: short / 420, amount: 17, sharp: 3, along: flow.angle, smooth: 6 }), b = newBuf(w, h, base), sp = Math.max(2.6, short / 170), metal = [66, 60, 62];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, g = (grain[i] - 0.5) * 14, bend = (fbm(noise, x / (short * 0.2), y / (short * 0.2), 2) - 0.5) * sp * 9, open = 1 - 0.75 * away[i];
    over(b, i, base.map((v) => v + g + (fbm(noise, x / (short * 0.4), y / (short * 0.4) + 30, 3) - 0.5) * 16), 1);
    // each hatch layer starts at its own depth of shadow; lines fade in along their length like real strokes
    const lines = (ang, from, k, seed) => { const c = Math.cos(ang), s = Math.sin(ang), u = x * c + y * s + bend, v = -x * s + y * c, r = Math.floor(u / sp), f = Math.abs(u / sp - r - 0.5) * 2, len = 0.55 + 0.45 * noise(r * 0.73 + seed, v / (short * 0.06)); return sstep(0.9, 0.35, f) === 0 && f > 0.9 ? 0 : (1 - sstep(0.3, 0.75, f)) * sstep(from, from + 0.3, k) * len; };
    const d = 1 - soft[i]; let a = lines(0.72, 0.38, d, 0) * 0.62 + lines(0.95, 0.62, d, 40) * 0.5 + lines(-0.5, 0.8, d, 80) * 0.4;
    stain(b, i, [120, 112, 116], sstep(0.5, 1, 1 - wash[i]) * 0.42 * open);
    over(b, i, metal, clamp(a * o.hatch * open * (0.7 + 0.5 * grain[i]), 0, 0.82)); over(b, i, metal, clamp(ink[i] * 1.1 * o.contour, 0, 0.85) * (1 - 0.4 * away[i]));
    const l = soft[i]; if (l > 0.6 && o.heightening > 0) over(b, i, [250, 248, 240], clamp((lines(0.72, 0.6, l, 120) * 0.7 + sstep(0.78, 1, l) * 0.5) * o.heightening * (1 - away[i] * 0.9) * (0.6 + 0.7 * grain[i]), 0, 0.9));
  }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
