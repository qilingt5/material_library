import { clamp, createImage, blurPlane, splitChannels, rng, parseColor } from './utils.js';

export const name = 'stainedglass';
export const description = 'Stained glass: Voronoi panes filled with the local colour, with dark lead lines, luminous saturation and a subtle light gradient per pane.';
export const defaults = { cells: 0, jitter: 0.9, lead: 1.0, leadColor: '#14100d', saturation: 1.3, glow: 0.35, seed: 8 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const size = o.cells ? Math.sqrt((w * h) / o.cells) : Math.max(6, Math.min(w, h) / 44);
  const gx = Math.ceil(w / size) + 1, gy = Math.ceil(h / size) + 1;
  const pts = new Float32Array(gx * gy * 2);
  for (let j = 0; j < gy; j++) for (let i = 0; i < gx; i++) {
    const r = rng((i * 73856093) ^ (j * 19349663) ^ (o.seed * 83492791));
    pts[(j * gx + i) * 2] = (i + 0.5 + (r() - 0.5) * o.jitter) * size;
    pts[(j * gx + i) * 2 + 1] = (j + 0.5 + (r() - 0.5) * o.jitter) * size;
  }
  const [R, G, B] = splitChannels(img).map((p) => blurPlane(p, w, h, size * 0.35));
  const lead = parseColor(o.leadColor), out = createImage(w, h), lw = Math.max(0.8, size * 0.07 * o.lead);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const ci = Math.floor(x / size), cj = Math.floor(y / size);
    let d1 = 1e9, d2 = 1e9, bi = 0;
    for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
      const i = ci + di, j = cj + dj;
      if (i < 0 || j < 0 || i >= gx || j >= gy) continue;
      const px = pts[(j * gx + i) * 2], py = pts[(j * gx + i) * 2 + 1], d = Math.hypot(x - px, y - py);
      if (d < d1) { d2 = d1; d1 = d; bi = (j * gx + i) * 2; } else if (d < d2) d2 = d;
    }
    const sx = clamp(Math.round(pts[bi]), 0, w - 1), sy = clamp(Math.round(pts[bi + 1]), 0, h - 1), si = sy * w + sx;
    const l = 0.2126 * R[si] + 0.7152 * G[si] + 0.0722 * B[si];
    const light = 1 + o.glow * (1 - d1 / (size * 0.75)) * 0.5;                  // brighter at pane centre, as light passes through
    const edge = clamp(((d2 - d1) / 2 - lw * 0.5) / 1.2 + 0.5, 0, 1);          // 0 on the lead line
    const j4 = (y * w + x) * 4, col = [R[si], G[si], B[si]];
    for (let c = 0; c < 3; c++) {
      const v = clamp((l + (col[c] - l) * o.saturation) * light);
      out.data[j4 + c] = lead[c] + (v - lead[c]) * edge;
    }
    out.data[j4 + 3] = 255;
  }
  return out;
}

export default { name, description, defaults, apply };
