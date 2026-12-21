import { clamp, createImage, makeNoise, fbm, blurPlane, toGray, sobel } from './utils.js';

export const name = 'oilpaint';
export const description = 'Oil painting: Kuwahara smoothing keeps edges crisp while flattening texture into brush-like regions, with optional bristle texture and ink-like edge darkening.';
export const defaults = { radius: 0, passes: 1, saturation: 1.15, texture: 0.25, outline: 0.0, seed: 4 };

/** Kuwahara filter (4 quadrants, lowest-variance mean wins) using integral images. Exported for reuse. */
export function kuwahara(img, radius) {
  const { width: w, height: h, data: s } = img;
  const W = w + 1;
  const I = [0, 1, 2].map(() => new Float64Array(W * (h + 1)));
  const L = new Float64Array(W * (h + 1)), L2 = new Float64Array(W * (h + 1));
  for (let y = 0; y < h; y++) {
    let r0 = 0, r1 = 0, r2 = 0, l = 0, l2 = 0;
    for (let x = 0; x < w; x++) {
      const j = (y * w + x) * 4, a = s[j], b = s[j + 1], c = s[j + 2], lu = 0.2126 * a + 0.7152 * b + 0.0722 * c;
      r0 += a; r1 += b; r2 += c; l += lu; l2 += lu * lu;
      const k = (y + 1) * W + x + 1, up = y * W + x + 1;
      I[0][k] = I[0][up] + r0; I[1][k] = I[1][up] + r1; I[2][k] = I[2][up] + r2; L[k] = L[up] + l; L2[k] = L2[up] + l2;
    }
  }
  const box = (A, x0, y0, x1, y1) => A[(y1 + 1) * W + x1 + 1] - A[y0 * W + x1 + 1] - A[(y1 + 1) * W + x0] + A[y0 * W + x0];
  const out = createImage(w, h);
  const quads = [[-1, -1], [0, -1], [-1, 0], [0, 0]];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let best = Infinity, br = 0, bg = 0, bb = 0;
    for (const [qx, qy] of quads) {
      const x0 = Math.max(0, x + qx * radius), x1 = Math.min(w - 1, x + (qx + 1) * radius);
      const y0 = Math.max(0, y + qy * radius), y1 = Math.min(h - 1, y + (qy + 1) * radius);
      const n = (x1 - x0 + 1) * (y1 - y0 + 1);
      const m = box(L, x0, y0, x1, y1) / n, v = box(L2, x0, y0, x1, y1) / n - m * m;
      if (v < best) { best = v; br = box(I[0], x0, y0, x1, y1) / n; bg = box(I[1], x0, y0, x1, y1) / n; bb = box(I[2], x0, y0, x1, y1) / n; }
    }
    const j = (y * w + x) * 4;
    out.data[j] = br; out.data[j + 1] = bg; out.data[j + 2] = bb; out.data[j + 3] = s[j + 3];
  }
  return out;
}

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const radius = o.radius || Math.max(2, Math.round(Math.min(w, h) / 120));
  let cur = img;
  for (let p = 0; p < Math.max(1, o.passes); p++) cur = kuwahara(cur, radius);
  const out = createImage(w, h);
  const noise = makeNoise(o.seed, 256), edge = o.outline > 0 ? sobel(blurPlane(toGray(cur), w, h, 1), w, h) : null;
  const f = Math.max(2, Math.min(w, h) / 60);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const j = (y * w + x) * 4, i = y * w + x;
    const l = 0.2126 * cur.data[j] + 0.7152 * cur.data[j + 1] + 0.0722 * cur.data[j + 2];
    // bristle texture: noise stretched along a diagonal gives brush-stroke streaks
    const t = (fbm(noise, (x * 0.35 + y * 0.12) / f, (y * 0.9 - x * 0.1) / (f * 4), 3) - 0.5) * 2 * o.texture * 38;
    const e = edge ? clamp(edge[i] / 220, 0, 1) * o.outline * 120 : 0;
    for (let c = 0; c < 3; c++) {
      const v = l + (cur.data[j + c] - l) * o.saturation;
      out.data[j + c] = clamp(v + t - e);
    }
    out.data[j + 3] = img.data[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
