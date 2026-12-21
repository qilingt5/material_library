import { clamp, createImage, rng, luma, parseColor, rampColor } from './utils.js';

export const name = 'recolor';
export const description = 'Recolours the image to a palette (for example brand colours): luminance is mapped through a gradient built from 2+ colours, blended with the original by `blend`. Also see dominantColors() and the colorMatch filter.';
export const defaults = { palette: ['#10002b', '#7b2cbf', '#ff9e00', '#fff3b0'], blend: 1, preserveLuma: 0.0 };

const hex = (c) => '#' + c.map((v) => Math.round(clamp(v)).toString(16).padStart(2, '0')).join('');

/**
 * k-means dominant colours. Returns [{ color:'#rrggbb', rgb:[r,g,b], share:0..1 }] sorted by share.
 * Samples at most ~20k pixels, deterministic for a given seed.
 */
export function dominantColors(img, k = 5, { seed = 1, iterations = 12 } = {}) {
  const { width: w, height: h, data: d } = img, n = w * h, step = Math.max(1, Math.floor(n / 20000)), pts = [];
  for (let i = 0; i < n; i += step) if (d[i * 4 + 3] > 8) pts.push([d[i * 4], d[i * 4 + 1], d[i * 4 + 2]]);
  const r = rng(seed); k = Math.min(k, pts.length);
  let cent = [pts[Math.floor(r() * pts.length)]];                          // k-means++ seeding
  while (cent.length < k) {
    const dist = pts.map((p) => Math.min(...cent.map((c) => (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2)));
    let t = r() * dist.reduce((a, b) => a + b, 0), idx = 0;
    while (idx < dist.length - 1 && (t -= dist[idx]) > 0) idx++;
    cent.push(pts[idx]);
  }
  let count = new Array(k).fill(0);
  for (let it = 0; it < iterations; it++) {
    const sum = cent.map(() => [0, 0, 0]); count = new Array(k).fill(0);
    for (const p of pts) {
      let b = 0, bd = Infinity;
      cent.forEach((c, i) => { const dd = (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2; if (dd < bd) { bd = dd; b = i; } });
      sum[b][0] += p[0]; sum[b][1] += p[1]; sum[b][2] += p[2]; count[b]++;
    }
    cent = cent.map((c, i) => (count[i] ? sum[i].map((v) => v / count[i]) : c));
  }
  return cent.map((c, i) => ({ color: hex(c), rgb: c.map(Math.round), share: count[i] / pts.length })).sort((a, b) => b.share - a.share);
}

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const cols = o.palette.map(parseColor).sort((a, b) => luma(...a) - luma(...b));          // dark -> light
  const ramp = cols.map((c, i) => [cols.length === 1 ? 0 : i / (cols.length - 1), c]);
  const { width: w, height: h, data: s } = img, out = createImage(w, h);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4, l = luma(s[j], s[j + 1], s[j + 2]), c = rampColor(ramp.length > 1 ? ramp : [[0, cols[0]], [1, cols[0]]], l / 255);
    const cl = luma(c[0], c[1], c[2]) || 1, k = 1 + o.preserveLuma * (l / cl - 1);
    for (let q = 0; q < 3; q++) out.data[j + q] = clamp(s[j + q] + (c[q] * k - s[j + q]) * o.blend);
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply, dominantColors };
