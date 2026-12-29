import { clamp, rampColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, flowField, stoneSurface, relief, light, hash } from '../artkit.js';

export const name = 'cuneiform';
export const description = 'Mesopotamian clay tablet: the picture written in rows of wedge marks pressed into damp clay. Darker areas get bigger, deeper wedges; wedges turn with the form.';
export const defaults = { rows: 54, depth: 1, rules: true, clay: '#b98d62', seed: 5 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), cell = Math.max(4, short / o.rows), n = w * h;
  const t = gauss(crispen(tone(img, { median: 0.5 }), w, h, short / 14, 1.5), w, h, cell * 0.22), flow = flowField(t, w, h, cell * 1.4), hgt = new Float32Array(n).fill(1), surf = stoneSurface(w, h, o.seed, 0.9);
  const press = (cx, cy, a, len, head) => {           // one stylus impression: a triangular head tapering into a tail
    const c = Math.cos(a), s = Math.sin(a), R = len;
    for (let y = Math.max(0, Math.floor(cy - R)); y <= Math.min(h - 1, cy + R); y++) for (let x = Math.max(0, Math.floor(cx - R)); x <= Math.min(w - 1, cx + R); x++) {
      const u = ((x - cx) * c + (y - cy) * s) / len + 0.42, v = Math.abs(-(x - cx) * s + (y - cy) * c) / head;
      if (u < 0 || u > 1) continue;
      const half = u < 0.34 ? 1 - u * 2.2 : 0.26 * (1 - (u - 0.34) / 0.66) + 0.02, k = 1 - v / half;
      if (k > 0) { const i = y * w + x, d = 1 - Math.min(1, k * 1.5) * (u < 0.34 ? 1 : 0.62) * Math.min(1, u * 9); if (d < hgt[i]) hgt[i] = d; }
    }
  };
  for (let r = 0, y = cell / 2; y < h; r++, y += cell) for (let q = 0, x = (r % 2 ? cell * 0.5 : cell * 0.15); x < w; q++, x += cell * 0.82) {
    const i = Math.min(h - 1, Math.round(y)) * w + Math.min(w - 1, Math.round(x)), d = 1 - t[i];
    if (d < 0.1) continue;
    // scribes used only a few wedge directions; pick the closest to the form
    const a = flow.coherence[i] > 0.35 ? Math.round((((flow.angle[i] % Math.PI) + Math.PI) % Math.PI) / (Math.PI / 4)) * (Math.PI / 4) : [0, Math.PI / 2, Math.PI / 4][Math.floor(hash(q, r, o.seed) * 3)];
    press(x + (hash(q, r, 1) - 0.5) * cell * 0.25, y + (hash(q, r, 2) - 0.5) * cell * 0.2, a, cell * (0.6 + d * 0.85), cell * (0.14 + d * 0.56));
  }
  const clay = o.clay, b = newBuf(w, h, clay), base = [b[0], b[1], b[2]], ramp = [[0, base.map((v) => v * 0.2)], [0.55, base.map((v) => v * 0.7)], [1, base.map((v) => Math.min(255, v * 1.12))]], g = gauss(hgt, w, h, 0.7);
  for (let i = 0; i < n; i++) over(b, i, rampColor(ramp, clamp(g[i] * 0.88 + (surf[i] - 0.5) * 0.45 + 0.06 + (t[i] - 0.5) * 0.42, 0, 1)), 1);
  if (o.rules) for (let r = 0; r * cell * 6 < h; r++) for (let x = 0; x < w; x++) { const y = Math.round(r * cell * 6 + Math.sin(x / (short * 0.13) + r) * 0.9); if (y >= 0 && y < h) { over(b, y * w + x, ramp[0][1], 0.42); if (y + 1 < h) over(b, (y + 1) * w + x, [255, 236, 205], 0.22); } }
  const deep = gauss(surf, w, h, 1.2);
  for (let i = 0; i < n; i++) deep[i] = g[i] * 1.0 + deep[i] * 0.35;
  light(b, relief(deep, w, h, { depth: 1.6 * o.depth }), 78);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
