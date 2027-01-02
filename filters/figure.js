import { autoTone, blurPlane, createImage, parseColor, toGray } from './utils.js';
import { colorAt, SCALES } from './charts/theme.js';

export const name = 'figure';
export const description = 'Redraws a picture in the style of a journal figure: ridgelines, filled contours, heatmap cells or a dot matrix, coloured with a perceptually even scale.';
export const defaults = {
  mode: 'ridgeline',     // 'ridgeline' | 'contour' | 'heatmap' | 'dots'
  scale: 'viridis',      // any name in SCALES: blues, oranges, purples, greens, greys, viridis, magma, blue-red, blue-orange
  invert: false,         // dark areas become high values
  size: 0,               // row height, cell or dot spacing in px; 0 = automatic
  levels: 9,             // contour: number of filled bands
  overlap: 2.4,          // ridgeline: how many rows the tallest ridge covers
  background: '#ffffff',
  autoLevels: true,
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options }, { width: w, height: h } = img, short = Math.min(w, h), out = createImage(w, h), d = out.data, bg = parseColor(o.background);
  if (!SCALES[o.scale]) throw new Error(`figure: unknown scale "${o.scale}". Available: ${Object.keys(SCALES).join(', ')}`);
  const lut = Array.from({ length: 256 }, (_, i) => parseColor(colorAt(o.scale, i / 255))), g = toGray(o.autoLevels ? autoTone(img) : img), max = g.reduce((a, b) => (b > a ? b : a), 0) > 1.001 ? 255 : 1, V = new Float32Array(w * h);
  for (let i = 0; i < V.length; i++) { const v = Math.max(0, Math.min(1, g[i] / max)); V[i] = o.invert ? 1 - v : v; }
  const put = (i, c, a) => { const j = i * 4; for (let k = 0; k < 3; k++) d[j + k] = d[j + k] * (1 - a) + c[k] * a; }, col = (v) => lut[Math.max(0, Math.min(255, Math.round(v * 255)))];
  for (let i = 0; i < w * h; i++) { const j = i * 4; d[j] = bg[0]; d[j + 1] = bg[1]; d[j + 2] = bg[2]; d[j + 3] = 255; }
  const mean = (B, x0, y0, x1, y1) => { let s = 0, n = 0; for (let y = Math.max(0, y0 | 0); y < Math.min(h, Math.ceil(y1)); y++) for (let x = Math.max(0, x0 | 0); x < Math.min(w, Math.ceil(x1)); x++) { s += B[y * w + x]; n++; } return n ? s / n : 0; };

  if (o.mode === 'contour') {
    const B = blurPlane(V, w, h, Math.max(1, Math.round(o.size || short / 90))), n = Math.max(2, Math.round(o.levels)), line = Math.max(0.8, short / 900);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = y * w + x, v = B[i] * n, k = Math.min(n - 1, Math.floor(v)), gx = B[y * w + Math.min(w - 1, x + 1)] - B[y * w + Math.max(0, x - 1)], gy = B[Math.min(h - 1, y + 1) * w + x] - B[Math.max(0, y - 1) * w + x], gr = (Math.hypot(gx, gy) * n) / 2 + 1e-6, e = Math.round(v), dist = e > 0 && e < n ? Math.abs(v - e) / gr : 1e9;
      put(i, col((k + 0.5) / n), 1); const a = Math.max(0, Math.min(1, line / 2 + 0.5 - dist)); if (a) put(i, [255, 255, 255], a * 0.75);
    }
  } else if (o.mode === 'heatmap' || o.mode === 'dots') {
    const cell = o.size || Math.max(5, Math.round(short / (o.mode === 'dots' ? 56 : 48))), gap = Math.min(1.5, cell * 0.09);
    for (let cy = 0; cy < h; cy += cell) for (let cx = 0; cx < w; cx += cell) {
      const v = mean(V, cx, cy, cx + cell, cy + cell), c = col(v), r = (cell / 2) * 0.96 * Math.sqrt(0.06 + 0.94 * v), mx = cx + cell / 2, my = cy + cell / 2;
      for (let y = cy; y < Math.min(h, cy + cell); y++) for (let x = cx; x < Math.min(w, cx + cell); x++) { const a = o.mode === 'dots' ? r + 0.5 - Math.hypot(x + 0.5 - mx, y + 0.5 - my) : Math.min(cx + cell - gap - x, cy + cell - gap - y); if (a > 0) put(y * w + x, c, Math.min(1, a)); }
    }
  } else if (o.mode === 'ridgeline') {
    const row = o.size || Math.max(5, Math.round(short / 42)), B = blurPlane(V, w, h, Math.max(1, Math.round(row / 3))), lw = Math.max(1, row * 0.09), over = row * o.overlap;
    for (let base = row; base < h + row * 1.5; base += row) {
      const top = new Float32Array(w), src = Math.min(h - 1, Math.round(base - row / 2)); for (let x = 0; x < w; x++) top[x] = base - B[src * w + x] * over;
      for (let x = 0; x < w; x++) {
        const slope = Math.hypot(1, (top[Math.min(w - 1, x + 1)] - top[Math.max(0, x - 1)]) / 2), edge = lw * slope, t = top[x], c = col(B[src * w + x]);
        for (let y = Math.max(0, Math.floor(t - edge)); y < Math.min(h, Math.ceil(base)); y++) { const i = y * w + x; put(i, c, Math.max(0, Math.min(1, y + 1 - t))); const a = Math.min(1, Math.max(0, y + 1 - (t - edge / 2))) * Math.min(1, Math.max(0, t + edge / 2 - y)); if (a > 0) put(i, bg, a); }
      }
    }
  } else throw new Error(`figure: unknown mode "${o.mode}". Use ridgeline, contour, heatmap or dots.`);
  return out;
}

export default { name, description, defaults, apply };
