import { clamp, createImage, blurPlane, splitChannels, rng } from './utils.js';

export const name = 'lowpoly';
export const description = 'Low-poly: the picture rebuilt from flat-coloured triangles on a jittered grid, with optional faint edges.';
export const defaults = { size: 0, jitter: 0.55, edge: 0.0, seed: 3 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const size = o.size || Math.max(7, Math.min(w, h) / 38);
  const nx = Math.ceil(w / size) + 1, ny = Math.ceil(h / size) + 1;
  const P = [];
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
    const r = rng((i * 2654435761) ^ (j * 40503) ^ (o.seed * 97));
    const border = i === 0 || j === 0 || i === nx || j === ny;
    P.push([i * size + (border ? 0 : (r() - 0.5) * o.jitter * size), j * size + (border ? 0 : (r() - 0.5) * o.jitter * size)]);
  }
  const [R, G, B] = splitChannels(img).map((p) => blurPlane(p, w, h, size * 0.2));
  const out = createImage(w, h);
  const at = (i, j) => P[j * (nx + 1) + i];
  const fill = (a, b, c) => {
    const cx = (a[0] + b[0] + c[0]) / 3, cy = (a[1] + b[1] + c[1]) / 3;
    const si = clamp(Math.round(cy), 0, h - 1) * w + clamp(Math.round(cx), 0, w - 1);
    const minx = Math.max(0, Math.floor(Math.min(a[0], b[0], c[0]))), maxx = Math.min(w - 1, Math.ceil(Math.max(a[0], b[0], c[0])));
    const miny = Math.max(0, Math.floor(Math.min(a[1], b[1], c[1]))), maxy = Math.min(h - 1, Math.ceil(Math.max(a[1], b[1], c[1])));
    const den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]);
    if (!den) return;
    for (let y = miny; y <= maxy; y++) for (let x = minx; x <= maxx; x++) {
      const l1 = ((b[1] - c[1]) * (x + 0.5 - c[0]) + (c[0] - b[0]) * (y + 0.5 - c[1])) / den;
      const l2 = ((c[1] - a[1]) * (x + 0.5 - c[0]) + (a[0] - c[0]) * (y + 0.5 - c[1])) / den;
      const l3 = 1 - l1 - l2;
      if (l1 < 0 || l2 < 0 || l3 < 0) continue;
      const m = Math.min(l1, l2, l3), e = o.edge > 0 ? 1 - o.edge * clamp(1 - m * size / 1.5, 0, 1) * 0.5 : 1;
      const j4 = (y * w + x) * 4;
      out.data[j4] = R[si] * e; out.data[j4 + 1] = G[si] * e; out.data[j4 + 2] = B[si] * e; out.data[j4 + 3] = 255;
    }
  };
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = at(i, j), b = at(i + 1, j), c = at(i, j + 1), d = at(i + 1, j + 1);
    if ((i + j) % 2) { fill(a, b, c); fill(b, d, c); } else { fill(a, b, d); fill(a, d, c); }
  }
  return out;
}

export default { name, description, defaults, apply };
