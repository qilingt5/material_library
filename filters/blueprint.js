import { clamp, createImage, toGray, blurPlane, sobel, parseColor } from './utils.js';

export const name = 'blueprint';
export const description = 'Technical drawing: edges extracted as fine lines on a drafting grid. Modes: classic white-on-blue "blueprint", or glowing "neon" wireframe on dark. Good for risk, process and technology themes.';
export const defaults = { mode: 'blueprint', edge: 1.0, threshold: 0.18, grid: 0, gridStrength: 0.35, glow: 0.5, paper: '', line: '', fill: 0.12 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const neon = o.mode === 'neon';
  const bg = parseColor(o.paper || (neon ? '#05070f' : '#0b3a6b')), line = parseColor(o.line || (neon ? '#27f5e0' : '#e8f3ff'));
  const g = toGray(img), edge = sobel(blurPlane(g, w, h, Math.max(1, Math.min(w, h) / 500)), w, h);
  let max = 1; for (let i = 0; i < edge.length; i++) if (edge[i] > max) max = edge[i];
  const lo = o.threshold * 0.5;
  const e = new Float32Array(w * h);
  for (let i = 0; i < e.length; i++) { const v = edge[i] / max / Math.max(0.05, 1 - o.threshold); e[i] = clamp((v - lo) * 2.2 * o.edge, 0, 1); }
  const halo = o.glow > 0 ? blurPlane(e, w, h, Math.max(2, Math.min(w, h) / 90)) : null;
  const cell = o.grid || Math.max(12, Math.round(Math.min(w, h) / 24));
  const out = createImage(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 4;
    const gx = x % cell, gy = y % cell;
    const gl = (gx < 1 || gy < 1 ? 1 : 0) * (x % (cell * 5) < 1 || y % (cell * 5) < 1 ? 1 : 0.45) * o.gridStrength;
    const body = (g[i] / 255) * o.fill;                       // faint tonal fill so shapes read as solids
    for (let c = 0; c < 3; c++) {
      let v = bg[c] + (line[c] - bg[c]) * (gl * 0.5 + body);
      v += (line[c] - v) * e[i];
      if (halo) v += line[c] * halo[i] * o.glow * (neon ? 0.9 : 0.25);
      out.data[j + c] = clamp(v);
    }
    out.data[j + 3] = 255;
  }
  return out;
}

export default { name, description, defaults, apply };
