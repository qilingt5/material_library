import { clamp } from '../utils.js';
import { kuwahara } from '../oilpaint.js';
import { flatten, fromBuf, toBuf, over, at3, tone, gauss, backdrop, withLuma, saturate, lerp3, sstep, canvasWeave, relief, light, samplePlane } from '../artkit.js';

export const name = 'tenebrism';
export const description = 'Baroque tenebrism (Caravaggio, Gentileschi, La Tour): one hard shaft of warm light on the subject, everything else swallowed by brown-black shadow.';
export const defaults = { angle: 215, reach: 1, darkness: 1, warmth: 0.7, texture: 0.5 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, bg = backdrop(img), t = tone(img, { median: 0.46 }), src = toBuf(kuwahara(img, Math.max(1, Math.round(short / 240)))), m = gauss(t, w, h, short / 22), g = gauss(bg.ground, w, h, short / 40), A = (o.angle * Math.PI) / 180, lx = Math.cos(A), ly = Math.sin(A), b = new Float32Array(n * 3), R = short * 0.62 * o.reach, d = short / 18;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, dx = x - bg.cx * w, dy = y - (bg.cy - 0.06) * h, along = dx * lx + dy * ly, across = -dx * ly + dy * lx;
    // the shaft enters from the lamp side, widens, and dies quickly past the subject
    const beam = Math.exp(-((across / (R * 0.62)) ** 2)) * (along > 0 ? Math.exp(-((along / (R * 1.5)) ** 2)) : Math.exp(-((along / (R * 0.72)) ** 2)));
    // surfaces turned to the lamp catch it: compare broad tone towards and away from the light
    const turn = samplePlane(m, w, h, x + lx * d, y + ly * d) - samplePlane(m, w, h, x - lx * d, y - ly * d), facing = clamp(0.62 + turn * 1.5, 0.12, 1.25), detail = t[i] - m[i];
    let v = clamp(m[i] * 1.02 + detail * 1.35, 0, 1); v = Math.pow(v, 1.25) * beam * facing * (1 - 0.72 * g[i] * o.darkness) * 1.26; v = sstep(0.05 * o.darkness, 1.02, v) * 1.02 + v * 0.1; v = clamp(v, 0, 1);
    let c = withLuma(saturate(at3(src, i), 0.55 + 0.7 * v).map((q) => Math.max(0, q)), v * 250); c = lerp3(c, withLuma([238, 176, 104], v * 250), o.warmth * 0.42 * (1 - v * 0.35)); c = [c[0] + 11, c[1] + 7.5, c[2] + 6];
    b[i * 3] = c[0]; b[i * 3 + 1] = c[1]; b[i * 3 + 2] = c[2]; if (v > 0.9) over(b, i, [255, 246, 222], (v - 0.9) * 3);
  }
  if (o.texture > 0) { const wv = canvasWeave(w, h, Math.max(2, short / 260)), s = relief(gauss(wv, w, h, 0.7), w, h, { depth: 0.9 }); for (let i = 0; i < n; i++) s[i] *= 0.35 + 0.65 * Math.min(1, b[i * 3] / 160); light(b, s, 20 * o.texture); }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
