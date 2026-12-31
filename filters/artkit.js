// Shared building blocks for the art-movement filters in movements/: colour, tone, regions, brushwork, line and surfaces.
// Planes are Float32Array(w*h). Tone planes run 0 (black) .. 1 (white). A "buffer" is interleaved float RGB, 0..255.
// Everything is deterministic for a given seed and sized relative to the picture, so looks hold at any resolution.
import { clamp, createImage, rng, luma, parseColor, makeNoise, fbm, blurPlane } from './utils.js';

export const sstep = (a, b, x) => { const t = clamp((x - a) / ((b - a) || 1e-6), 0, 1); return t * t * (3 - 2 * t); };
export const lerp3 = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const fract = (v) => v - Math.floor(v);

/** Cheap repeatable hash of up to three integers -> 0..1. */
export function hash(a, b = 0, c = 0) {
  let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 2147483647 ^ 0x5bd1e995);
  h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

/** Composites transparent sources over a ground colour; opaque images are returned as they are. */
export function flatten(img, ground = '#ffffff') {
  const { width: w, height: h, data: d } = img;
  let opaque = true;
  for (let j = 3; j < d.length; j += 4) if (d[j] !== 255) { opaque = false; break; }
  if (opaque) return img;
  const out = createImage(w, h), g = parseColor(ground);
  for (let j = 0; j < d.length; j += 4) {
    const a = d[j + 3] / 255;
    for (let c = 0; c < 3; c++) out.data[j + c] = g[c] + (d[j + c] - g[c]) * a;
    out.data[j + 3] = 255;
  }
  return out;
}

// ---- float RGB buffers ----

export function toBuf(img) {
  const n = img.width * img.height, b = new Float32Array(n * 3), d = img.data;
  for (let i = 0; i < n; i++) { b[i * 3] = d[i * 4]; b[i * 3 + 1] = d[i * 4 + 1]; b[i * 3 + 2] = d[i * 4 + 2]; }
  return b;
}
export function newBuf(w, h, color = [255, 255, 255]) {
  const c = parseColor(color), b = new Float32Array(w * h * 3);
  for (let i = 0; i < b.length; i += 3) { b[i] = c[0]; b[i + 1] = c[1]; b[i + 2] = c[2]; }
  return b;
}
export function fromBuf(b, w, h) {
  const out = createImage(w, h), d = out.data;
  for (let i = 0, j = 0; i < b.length; i += 3, j += 4) { d[j] = b[i]; d[j + 1] = b[i + 1]; d[j + 2] = b[i + 2]; d[j + 3] = 255; }
  return out;
}
export function blurBuf(b, w, h, radius) {
  if (radius < 0.5) return Float32Array.from(b);
  const out = new Float32Array(b.length), p = new Float32Array(w * h);
  for (let c = 0; c < 3; c++) {
    for (let i = 0; i < p.length; i++) p[i] = b[i * 3 + c];
    const q = gauss(p, w, h, radius);
    for (let i = 0; i < p.length; i++) out[i * 3 + c] = q[i];
  }
  return out;
}
/** Blends colour c over pixel i with opacity a. */
export function over(b, i, c, a) {
  const k = i * 3;
  b[k] += (c[0] - b[k]) * a; b[k + 1] += (c[1] - b[k + 1]) * a; b[k + 2] += (c[2] - b[k + 2]) * a;
}
/** Multiplies pixel i by an ink (transparent printing ink, watercolour glaze) at strength a. */
export function stain(b, i, c, a) {
  const k = i * 3;
  b[k] *= 1 - a * (1 - c[0] / 255); b[k + 1] *= 1 - a * (1 - c[1] / 255); b[k + 2] *= 1 - a * (1 - c[2] / 255);
}
export const at3 = (b, i) => [b[i * 3], b[i * 3 + 1], b[i * 3 + 2]];
export const lumaAt = (b, i) => luma(b[i * 3], b[i * 3 + 1], b[i * 3 + 2]);
/** Moves a colour away from (k > 1) or towards (k < 1) its own grey. */
export function saturate(c, k) { const l = luma(c[0], c[1], c[2]); return [l + (c[0] - l) * k, l + (c[1] - l) * k, l + (c[2] - l) * k]; }
/** Rescales a colour to a target luminance (0..255), mixing in white when it would clip. */
export function withLuma(c, target) {
  const l = Math.max(1, luma(c[0], c[1], c[2])), k = target / l, v = [c[0] * k, c[1] * k, c[2] * k], m = Math.max(v[0], v[1], v[2]);
  if (m <= 255) return v;
  const s = [v[0] * 255 / m, v[1] * 255 / m, v[2] * 255 / m], ls = luma(s[0], s[1], s[2]);
  return lerp3(s, [255, 255, 255], clamp((target - ls) / Math.max(1, 255 - ls), 0, 1));
}

export function rgbToHsv(r, g, b) {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0;
  if (d > 0) h = mx === r ? ((g - b) / d + 6) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [h / 6, mx > 0 ? d / mx : 0, mx / 255];
}
export function hsvToRgb(h, s, v) {
  const f = (n) => { const k = (n + h * 6) % 6; return (v - v * s * Math.max(0, Math.min(k, 4 - k, 1))) * 255; };
  return [f(5), f(3), f(1)];
}

const LIN = new Float32Array(256).map((_, i) => { const v = i / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
/** sRGB (0..255) -> CIE Lab. */
export function lab(r, g, b) {
  const R = LIN[clamp(Math.round(r))], G = LIN[clamp(Math.round(g))], B = LIN[clamp(Math.round(b))];
  const f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const x = f((0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047), y = f(0.2126 * R + 0.7152 * G + 0.0722 * B), z = f((0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883);
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
}

/** How colourful a picture is: 0 (black-and-white photograph) .. 1 (fully coloured). */
export function colourfulness(buf) {
  const n = buf.length / 3, step = Math.max(1, Math.floor(n / 6000));
  let s = 0, m = 0;
  for (let i = 0; i < n; i += step) { const [, a, b] = lab(buf[i * 3], buf[i * 3 + 1], buf[i * 3 + 2]); s += Math.hypot(a, b); m++; }
  return clamp((s / m - 4) / 18, 0, 1);
}

/**
 * Nearest-palette lookup in Lab. `hue` weighs colour against lightness; with 'auto' a black-and-white source is matched
 * by lightness alone, so monochrome photographs still pick up the full palette. Returns (r,g,b) -> palette index.
 */
export function paletteMatcher(colours, { hue = 'auto', boost = 1.3, source = null } = {}) {
  const pal = colours.map((c) => lab(...parseColor(c)));
  const wc = hue === 'auto' ? 0.06 + 0.94 * (source ? colourfulness(source) : 1) : hue, cache = new Int16Array(32768).fill(-1);
  return (r, g, b) => {
    const key = (clamp(r | 0) >> 3) * 1024 + (clamp(g | 0) >> 3) * 32 + (clamp(b | 0) >> 3);
    if (cache[key] >= 0) return cache[key];
    const [L, A, B] = lab(r, g, b);
    let best = Infinity, k = 0;
    for (let i = 0; i < pal.length; i++) { const p = pal[i], d = (L - p[0]) ** 2 + wc * ((A * boost - p[1]) ** 2 + (B * boost - p[2]) ** 2); if (d < best) { best = d; k = i; } }
    return (cache[key] = k);
  };
}

// ---- tone ----

/** Value at fraction p of a plane (sampled, so it is cheap on large pictures). */
export function percentile(plane, p) {
  const step = Math.max(1, Math.floor(plane.length / 20000)), s = [];
  for (let i = 0; i < plane.length; i += step) s.push(plane[i]);
  s.sort((a, b) => a - b);
  return s[clamp(Math.floor(p * s.length), 0, s.length - 1)];
}

/**
 * Normalised tone plane. `mix` blends in the brightest channel so saturated colours don't read as black;
 * `median` (0 = off) bends the curve until the middle tone lands there, which rescues dark museum photographs.
 */
export function tone(img, { mix = 0.25, lo = 0.02, hi = 0.98, median = 0, contrast = 1 } = {}) {
  const d = img.data, n = img.width * img.height, t = new Float32Array(n);
  for (let i = 0, j = 0; i < n; i++, j += 4) t[i] = ((1 - mix) * luma(d[j], d[j + 1], d[j + 2]) + mix * Math.max(d[j], d[j + 1], d[j + 2])) / 255;
  let a = percentile(t, lo), b = percentile(t, hi), g = 1;
  if (b - a < 0.08) { a = 0; b = 1; }
  if (median) { const m = clamp((percentile(t, 0.5) - a) / (b - a), 0.04, 0.96); g = clamp(Math.log(median) / Math.log(m), 0.5, 1.8); }
  for (let i = 0; i < n; i++) t[i] = clamp((Math.pow(clamp((t[i] - a) / (b - a), 0, 1), g) - 0.5) * contrast + 0.5, 0, 1);
  return t;
}

/** Local contrast: pushes each spot away from the average around it, so features survive in coarse media. */
export function crispen(t, w, h, radius, amount = 1) {
  const l = gauss(t, w, h, radius), out = new Float32Array(t.length);
  for (let i = 0; i < out.length; i++) out[i] = clamp(t[i] + (t[i] - l[i]) * amount - (l[i] - 0.5) * 0.22 * amount, 0, 1);
  return out;
}

/** Source colours re-lit to follow a tone plane (keeps hue, fixes exposure). */
export function retone(img, t, sat = 1) {
  const b = toBuf(img);
  for (let i = 0; i < t.length; i++) { const c = withLuma(saturate(at3(b, i), sat).map((v) => Math.max(0, v)), t[i] * 255); b[i * 3] = c[0]; b[i * 3 + 1] = c[1]; b[i * 3 + 2] = c[2]; }
  return b;
}

/** Gaussian blur with fractional radius (sigma); large radii switch to the box approximation. */
export function gauss(src, w, h, sigma) {
  if (sigma < 0.3) return Float32Array.from(src);
  if (sigma > 4) return blurPlane(src, w, h, Math.max(1, sigma * 0.98));
  const r = Math.ceil(sigma * 2.6), k = new Float32Array(2 * r + 1);
  let s = 0;
  for (let i = -r; i <= r; i++) s += (k[i + r] = Math.exp(-(i * i) / (2 * sigma * sigma)));
  for (let i = 0; i < k.length; i++) k[i] /= s;
  const a = new Float32Array(w * h), b = new Float32Array(w * h), row = new Float64Array(w), m = 2 * r + 1;
  for (let y = 0; y < h; y++) {
    const o = y * w;
    for (let x = 0; x < w; x++) {
      let v = 0;
      if (x >= r && x + r < w) for (let i = 0, j = o + x - r; i < m; i++, j++) v += src[j] * k[i]; else for (let i = -r; i <= r; i++) v += src[o + clamp(x + i, 0, w - 1)] * k[i + r];
      a[o + x] = v;
    }
  }
  // whole rows at a time: same sums in the same order, far fewer cache misses
  for (let y = 0; y < h; y++) {
    row.fill(0); for (let i = -r; i <= r; i++) { const o = clamp(y + i, 0, h - 1) * w, q = k[i + r]; for (let x = 0; x < w; x++) row[x] += a[o + x] * q; }
    b.set(row, y * w);
  }
  return b;
}

/** Bilinear lookup in a plane. */
export function samplePlane(p, w, h, x, y) {
  const xc = clamp(x, 0, w - 1), yc = clamp(y, 0, h - 1), x0 = xc | 0, y0 = yc | 0, x1 = Math.min(w - 1, x0 + 1), y1 = Math.min(h - 1, y0 + 1), fx = xc - x0, fy = yc - y0;
  return (p[y0 * w + x0] * (1 - fx) + p[y0 * w + x1] * fx) * (1 - fy) + (p[y1 * w + x0] * (1 - fx) + p[y1 * w + x1] * fx) * fy;
}
/** Bilinear lookup in a buffer. */
export function sampleBuf(b, w, h, x, y) {
  const xc = clamp(x, 0, w - 1), yc = clamp(y, 0, h - 1), x0 = xc | 0, y0 = yc | 0, x1 = Math.min(w - 1, x0 + 1), y1 = Math.min(h - 1, y0 + 1), fx = xc - x0, fy = yc - y0;
  const a = (y0 * w + x0) * 3, c = (y0 * w + x1) * 3, d = (y1 * w + x0) * 3, e = (y1 * w + x1) * 3, out = [0, 0, 0];
  for (let k = 0; k < 3; k++) out[k] = (b[a + k] * (1 - fx) + b[c + k] * fx) * (1 - fy) + (b[d + k] * (1 - fx) + b[e + k] * fx) * fy;
  return out;
}

// ---- form: line direction, contours, regions, background ----

/** Direction in which form runs (along edges, not across them), smoothed over `sigma`. Returns { angle, coherence }. */
export function flowField(t, w, h, sigma) {
  const n = w * h, xx = new Float32Array(n), yy = new Float32Array(n), xy = new Float32Array(n), g = gauss(t, w, h, Math.max(0.8, sigma / 5));
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, gx = g[y * w + Math.min(w - 1, x + 1)] - g[y * w + Math.max(0, x - 1)], gy = g[Math.min(h - 1, y + 1) * w + x] - g[Math.max(0, y - 1) * w + x];
    xx[i] = gx * gx; yy[i] = gy * gy; xy[i] = gx * gy;
  }
  const A = gauss(xx, w, h, sigma), B = gauss(yy, w, h, sigma), C = gauss(xy, w, h, sigma), angle = new Float32Array(n), coherence = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const d = A[i] - B[i], q = Math.hypot(d, 2 * C[i]), s = A[i] + B[i];
    angle[i] = 0.5 * Math.atan2(2 * C[i], d) + Math.PI / 2; coherence[i] = s > 1e-7 ? q / s : 0;
  }
  return { angle, coherence };
}

/** Smears a plane along an angle field (line integral convolution): turns noise into strokes that follow form. */
export function lic(src, angle, w, h, len) {
  // long smears take wider steps, so cost does not grow with the length as well as with the picture
  const n = w * h, out = new Float32Array(n), stride = Math.max(1, len / 16), L = Math.max(1, Math.round(len / stride)), cs = new Float32Array(n), sn = new Float32Array(n);
  for (let i = 0; i < n; i++) { cs[i] = Math.cos(angle[i]); sn[i] = Math.sin(angle[i]); }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x;
    let s = src[i], m = 1;
    for (let dir = -1; dir <= 1; dir += 2) {
      let px = x, py = y, vx = cs[i] * dir, vy = sn[i] * dir;
      for (let k = 0; k < L; k++) {
        px += vx * stride; py += vy * stride;
        const xi = Math.round(px), yi = Math.round(py);
        if (xi < 0 || yi < 0 || xi >= w || yi >= h) break;
        const q = yi * w + xi, c = cs[q], z = sn[q], f = c * vx + z * vy < 0 ? -1 : 1;
        s += src[q]; m++; vx = c * f; vy = z * f;
      }
    }
    out[i] = s / m;
  }
  return out;
}

/** Ink contours (extended difference of Gaussians). 0 = bare, 1 = full ink. `fill` lets deep shadows go solid
 *  black; `floor` ignores faint texture (canvas grain, noise) so flat areas stay clean. */
export function contours(t, w, h, { sigma = 1.2, amount = 18, level = 0.5, sharp = 6, fill = 0, along = null, smooth = 3, floor = 0.05 } = {}) {
  const a = gauss(t, w, h, sigma), b = gauss(t, w, h, sigma * 1.6), n = w * h;
  let d = new Float32Array(n);
  for (let i = 0; i < n; i++) d[i] = (b[i] - a[i]) * amount - floor + (level - a[i]) * fill;
  if (along) d = lic(d, along, w, h, smooth);
  for (let i = 0; i < n; i++) d[i] = clamp(Math.tanh(d[i] * sharp), 0, 1);
  return d;
}

/** Smooths a label map: each pixel takes the label that dominates around it, which rounds and simplifies shapes. */
export function smoothLabels(labels, w, h, count, radius) {
  const n = w * h, best = new Float32Array(n).fill(-1), out = new Uint8Array(n), p = new Float32Array(n);
  for (let k = 0; k < count; k++) {
    let any = false;
    for (let i = 0; i < n; i++) { p[i] = labels[i] === k ? 1 : 0; if (p[i]) any = true; }
    if (!any) continue;
    const q = gauss(p, w, h, radius);
    for (let i = 0; i < n; i++) if (q[i] > best[i]) { best[i] = q[i]; out[i] = k; }
  }
  return out;
}

/** Flat shapes: every pixel mapped to the nearest palette colour, then simplified. Returns a label map. */
export function flatShapes(buf, w, h, colours, { radius = 2, pre = 1, ...match } = {}) {
  const b = blurBuf(buf, w, h, pre), f = paletteMatcher(colours, { source: buf, ...match }), lb = new Uint8Array(w * h);
  for (let i = 0; i < lb.length; i++) lb[i] = f(b[i * 3], b[i * 3 + 1], b[i * 3 + 2]);
  return radius > 0 ? smoothLabels(lb, w, h, colours.length, radius) : lb;
}

/** Distance in pixels from every pixel to the nearest border between two labels (chamfer, capped by picture size). */
export function borderDistance(labels, w, h) {
  const n = w * h, d = new Float32Array(n).fill(1e6);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, v = labels[i];
    if ((x + 1 < w && labels[i + 1] !== v) || (y + 1 < h && labels[i + w] !== v) || (x > 0 && labels[i - 1] !== v) || (y > 0 && labels[i - w] !== v)) d[i] = 0.5;
  }
  return chamfer(d, w, h);
}
/** Distance to the nearest pixel whose mask value is >= 0.5. */
export function maskDistance(mask, w, h) {
  const d = new Float32Array(w * h);
  for (let i = 0; i < d.length; i++) d[i] = mask[i] >= 0.5 ? 0 : 1e6;
  return chamfer(d, w, h);
}
function chamfer(d, w, h) {
  const D = 1.4142;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x; let v = d[i];
    if (x > 0) v = Math.min(v, d[i - 1] + 1);
    if (y > 0) { v = Math.min(v, d[i - w] + 1); if (x > 0) v = Math.min(v, d[i - w - 1] + D); if (x + 1 < w) v = Math.min(v, d[i - w + 1] + D); }
    d[i] = v;
  }
  for (let y = h - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) {
    const i = y * w + x; let v = d[i];
    if (x + 1 < w) v = Math.min(v, d[i + 1] + 1);
    if (y + 1 < h) { v = Math.min(v, d[i + w] + 1); if (x + 1 < w) v = Math.min(v, d[i + w + 1] + D); if (x > 0) v = Math.min(v, d[i + w - 1] + D); }
    d[i] = v;
  }
  return d;
}

/** Connected areas of a label map: { id, areas: [{ label, size, x, y }] } with x,y the centre of mass. */
export function components(labels, w, h) {
  const id = new Int32Array(w * h).fill(-1), areas = [], stack = [];
  for (let s = 0; s < id.length; s++) {
    if (id[s] >= 0) continue;
    const k = areas.length, v = labels[s]; let size = 0, sx = 0, sy = 0;
    id[s] = k; stack.push(s);
    while (stack.length) {
      const i = stack.pop(), x = i % w, y = (i / w) | 0; size++; sx += x; sy += y;
      if (x > 0 && id[i - 1] < 0 && labels[i - 1] === v) { id[i - 1] = k; stack.push(i - 1); }
      if (x + 1 < w && id[i + 1] < 0 && labels[i + 1] === v) { id[i + 1] = k; stack.push(i + 1); }
      if (y > 0 && id[i - w] < 0 && labels[i - w] === v) { id[i - w] = k; stack.push(i - w); }
      if (y + 1 < h && id[i + w] < 0 && labels[i + w] === v) { id[i + w] = k; stack.push(i + w); }
    }
    areas.push({ label: v, size, x: sx / size, y: sy / size });
  }
  return { id, areas };
}

/** Shrinks a buffer by area averaging so the long side is at most `side`. */
export function shrink(buf, w, h, side) {
  const k = Math.max(1, Math.max(w, h) / side), W = Math.max(1, Math.round(w / k)), H = Math.max(1, Math.round(h / k)), out = new Float32Array(W * H * 3);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const x0 = Math.floor(x * w / W), x1 = Math.max(x0 + 1, Math.floor((x + 1) * w / W)), y0 = Math.floor(y * h / H), y1 = Math.max(y0 + 1, Math.floor((y + 1) * h / H));
    let r = 0, g = 0, b = 0, n = 0;
    for (let yy = y0; yy < y1; yy++) for (let xx = x0; xx < x1; xx++) { const q = (yy * w + xx) * 3; r += buf[q]; g += buf[q + 1]; b += buf[q + 2]; n++; }
    const q = (y * W + x) * 3; out[q] = r / n; out[q + 1] = g / n; out[q + 2] = b / n;
  }
  return { buf: out, w: W, h: H };
}

/**
 * Estimates the backdrop: areas that look like the picture's own border and connect to it (studio backdrop, sky, wall).
 * Returns { ground: plane 0 subject .. 1 backdrop, share, cx, cy } with cx,cy the centre of the subject (0..1).
 */
export function backdrop(img, { spread = 1 } = {}) {
  const { width: w, height: h } = img, full = toBuf(img), s = shrink(full, w, h, 150), W = s.w, H = s.h, n = W * H, soft = blurBuf(s.buf, W, H, 1);
  const L = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) L.set(lab(soft[i * 3], soft[i * 3 + 1], soft[i * 3 + 2]), i * 3);
  // cluster the border strip (top and upper sides; a subject often touches the bottom edge)
  const m = Math.max(1, Math.round(Math.min(W, H) * 0.06)), strip = [];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (y < m || ((x < m || x >= W - m) && y < H * 0.75)) strip.push(y * W + x);
  let cent = [0, 0.33, 0.66, 0.99].map((f) => { const i = strip[Math.floor(f * (strip.length - 1))]; return [L[i * 3], L[i * 3 + 1], L[i * 3 + 2]]; });
  const near = (i) => { let b = Infinity, k = 0; for (let c = 0; c < cent.length; c++) { const q = cent[c], d = (L[i * 3] - q[0]) ** 2 + (L[i * 3 + 1] - q[1]) ** 2 + (L[i * 3 + 2] - q[2]) ** 2; if (d < b) { b = d; k = c; } } return [Math.sqrt(b), k]; };
  for (let it = 0; it < 8; it++) {
    const acc = cent.map(() => [0, 0, 0, 0]);
    for (const i of strip) { const a = acc[near(i)[1]]; a[0] += L[i * 3]; a[1] += L[i * 3 + 1]; a[2] += L[i * 3 + 2]; a[3]++; }
    cent = cent.map((c, k) => (acc[k][3] ? [acc[k][0] / acc[k][3], acc[k][1] / acc[k][3], acc[k][2] / acc[k][3]] : c));
  }
  const dist = new Float32Array(n), step = new Float32Array(n);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = y * W + x, a = y * W + Math.min(W - 1, x + 1), b = Math.min(H - 1, y + 1) * W + x;
    dist[i] = near(i)[0]; step[i] = Math.hypot(L[a * 3] - L[i * 3], L[a * 3 + 1] - L[i * 3 + 1], L[a * 3 + 2] - L[i * 3 + 2]) + Math.hypot(L[b * 3] - L[i * 3], L[b * 3 + 1] - L[i * 3 + 1], L[b * 3 + 2] - L[i * 3 + 2]);
  }
  const T = clamp(otsu(dist, 80) * 0.8, 6, 18) * spread, wall = clamp(percentile(step, 0.75) * 2.2, 5, 14), rough = gauss(step, W, H, 2), calm = clamp(percentile(rough, 0.3) * 3, 2.5, 9);
  // flood in from the border; edges and busy texture (a face, fabric) stop it, and it gets more cautious towards the
  // middle, where the subject usually is
  let seen = new Uint8Array(n); const stack = [];
  const push = (i) => { if (seen[i] || step[i] > wall) return; const mid = Math.exp(-(((i % W) / W - 0.5) ** 2 + ((i / W | 0) / H - 0.55) ** 2) * 9); if (dist[i] / (T * (1.1 - 0.45 * mid)) + 0.55 * rough[i] / calm < 1.15 - 0.15 * mid) { seen[i] = 1; stack.push(i); } };
  for (const i of strip) push(i);
  while (stack.length) { const i = stack.pop(), x = i % W; if (x > 0) push(i - 1); if (x + 1 < W) push(i + 1); if (i >= W) push(i - W); if (i + W < n) push(i + W); }
  // close narrow bays in the subject (gap between arm and head, washed-out cheek)
  const far = maskDistance(seen.map((v) => 1 - v), W, H), wide = far.map((v) => (v > 4.5 ? 1 : 0)), back = maskDistance(wide, W, H);
  seen = seen.map((v, i) => (v && back[i] <= 4.6 ? 1 : 0));
  // drop specks: small islands belong to whatever surrounds them (clouds, blurred lights, cracks)
  const isles = components(seen, W, H), edge = new Set();
  for (const i of strip) edge.add(isles.id[i]);
  seen = seen.map((v, i) => { const k = isles.id[i]; return v ? (edge.has(k) && isles.areas[k].size > n * 0.004 ? 1 : 0) : isles.areas[k].size < n * 0.022 ? 1 : 0; });
  const mask = gauss(Float32Array.from(seen), W, H, 1.1), ground = new Float32Array(w * h);
  let share = 0, cx = 0, cy = 0, cn = 0;
  for (let i = 0; i < n; i++) { share += mask[i]; const k = (1 - mask[i]) * (0.15 + Math.exp(-(((i % W) / W - 0.5) ** 2 + ((i / W | 0) / H - 0.45) ** 2) * 6)); cx += k * (i % W + 0.5); cy += k * ((i / W | 0) + 0.5); cn += k; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) ground[y * w + x] = sstep(0.38, 0.62, samplePlane(mask, W, H, (x + 0.5) * W / w - 0.5, (y + 0.5) * H / h - 0.5));
  return { ground, share: share / n, cx: cn ? cx / cn / W : 0.5, cy: cn ? cy / cn / H : 0.5 };
}
/** Otsu threshold of a plane whose values run 0..max. */
export function otsu(p, max = 1) {
  const hist = new Float64Array(128), n = p.length; let sum = 0;
  for (let i = 0; i < n; i++) hist[clamp(Math.floor(p[i] / max * 127), 0, 127)]++;
  for (let i = 0; i < 128; i++) sum += i * hist[i];
  let wB = 0, sB = 0, best = -1, th = 64;
  for (let t = 0; t < 128; t++) { wB += hist[t]; if (!wB) continue; const wF = n - wB; if (!wF) break; sB += t * hist[t]; const v = wB * wF * (sB / wB - (sum - sB) / wF) ** 2; if (v > best) { best = v; th = t; } }
  return (th + 0.5) / 127 * max;
}

/** Jittered-grid Voronoi cells. Returns { id, d1, d2, edge, sites: [x0,y0,x1,y1,...] }; edge = pixels to the cell border. */
export function voronoi(w, h, size, { jitter = 0.9, seed = 1, warp = null } = {}) {
  const gx = Math.ceil(w / size) + 2, gy = Math.ceil(h / size) + 2, sites = new Float32Array(gx * gy * 2), n = w * h;
  for (let j = 0; j < gy; j++) for (let i = 0; i < gx; i++) { const k = (j * gx + i) * 2; sites[k] = (i - 0.5 + (hash(i, j, seed) - 0.5) * jitter) * size; sites[k + 1] = (j - 0.5 + (hash(i, j, seed + 77) - 0.5) * jitter) * size; }
  const id = new Int32Array(n), d1 = new Float32Array(n), d2 = new Float32Array(n), edge = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let px = x, py = y; if (warp) { const q = warp(x, y); px += q[0]; py += q[1]; }
    const ci = Math.floor(px / size) + 1, cj = Math.floor(py / size) + 1; let a = 1e9, b = 1e9, k = 0, k2 = 0;
    for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
      const i = ci + di, j = cj + dj; if (i < 0 || j < 0 || i >= gx || j >= gy) continue;
      const q = j * gx + i, d = Math.hypot(px - sites[q * 2], py - sites[q * 2 + 1]);
      if (d < a) { b = a; k2 = k; a = d; k = q; } else if (d < b) { b = d; k2 = q; }
    }
    const i = y * w + x; id[i] = k; d1[i] = a; d2[i] = b; edge[i] = (b * b - a * a) / (2 * Math.hypot(sites[k * 2] - sites[k2 * 2], sites[k * 2 + 1] - sites[k2 * 2 + 1]) || 1);
  }
  return { id, d1, d2, edge, sites };
}

// ---- drawing ----

/** Calls cb(i, x, y) for each pixel inside a polygon given as [[x,y],...] (even-odd rule). */
export function fillPoly(w, h, pts, cb) {
  let y0 = Infinity, y1 = -Infinity;
  for (const p of pts) { y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); }
  for (let y = Math.max(0, Math.floor(y0)); y <= Math.min(h - 1, Math.ceil(y1)); y++) {
    const xs = [], c = y + 0.5;
    for (let k = 0; k < pts.length; k++) { const a = pts[k], b = pts[(k + 1) % pts.length]; if ((a[1] <= c) !== (b[1] <= c)) xs.push(a[0] + (c - a[1]) / (b[1] - a[1]) * (b[0] - a[0])); }
    xs.sort((a, b) => a - b);
    for (let k = 0; k + 1 < xs.length; k += 2) for (let x = Math.max(0, Math.ceil(xs[k] - 0.5)); x <= Math.min(w - 1, Math.ceil(xs[k + 1] - 0.5) - 1); x++) cb(y * w + x, x, y);
  }
}

/** Calls cb(i, coverage) along an anti-aliased line of the given width. */
export function line(w, h, x0, y0, x1, y1, width, cb) {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1e-6, ux = dx / L, uy = dy / L, r = width / 2, R = r + 1;
  const steep = Math.abs(dy) > Math.abs(dx), k = R / Math.max(0.5, steep ? Math.abs(uy) : Math.abs(ux));
  const m0 = steep ? Math.min(y0, y1) : Math.min(x0, x1), m1 = steep ? Math.max(y0, y1) : Math.max(x0, x1), lim = steep ? h : w, lim2 = steep ? w : h;
  for (let m = Math.max(0, Math.floor(m0 - R)); m <= Math.min(lim - 1, Math.ceil(m1 + R)); m++) {
    const t = clamp(steep ? (m - y0) / (dy || 1e-6) : (m - x0) / (dx || 1e-6), 0, 1), c = steep ? x0 + dx * t : y0 + dy * t;
    for (let q = Math.max(0, Math.floor(c - k)); q <= Math.min(lim2 - 1, Math.ceil(c + k)); q++) {
      const x = steep ? q : m, y = steep ? m : q, s = clamp((x - x0) * ux + (y - y0) * uy, 0, L), d = Math.hypot(x - x0 - ux * s, y - y0 - uy * s), a = clamp(r - d + 0.5, 0, 1) * Math.min(1, width);
      if (a > 0) cb(y * w + x, a);
    }
  }
}
/** Calls cb(i, coverage) over an anti-aliased ellipse. */
export function ellipse(w, h, cx, cy, rx, ry, angle, cb) {
  const R = Math.max(rx, ry) + 1, c = Math.cos(angle), s = Math.sin(angle), r = Math.min(rx, ry);
  for (let y = Math.max(0, Math.floor(cy - R)); y <= Math.min(h - 1, Math.ceil(cy + R)); y++) for (let x = Math.max(0, Math.floor(cx - R)); x <= Math.min(w - 1, Math.ceil(cx + R)); x++) {
    const u = (x - cx) * c + (y - cy) * s, v = -(x - cx) * s + (y - cy) * c, a = clamp((1 - Math.hypot(u / rx, v / ry)) * r + 0.5, 0, 1);
    if (a > 0) cb(y * w + x, a, u / rx, v / ry);
  }
}

/** Follows an angle field from (x, y); returns a path [x0,y0,x1,y1,...] centred on the start. */
export function trace(angle, w, h, x, y, len, step) {
  const half = [[], []], n = Math.max(1, Math.round(len / step / 2));
  for (let s = 0; s < 2; s++) {
    let px = x, py = y, a = angle[clamp(Math.round(y), 0, h - 1) * w + clamp(Math.round(x), 0, w - 1)], vx = Math.cos(a) * (s ? 1 : -1), vy = Math.sin(a) * (s ? 1 : -1);
    for (let k = 0; k < n; k++) {
      px += vx * step; py += vy * step; if (px < 0 || py < 0 || px >= w || py >= h) break;
      half[s].push([px, py]); a = angle[(py | 0) * w + (px | 0)];
      const c = Math.cos(a), z = Math.sin(a), f = c * vx + z * vy < 0 ? -1 : 1, bx = vx * 0.4 + c * f * 0.6, by = vy * 0.4 + z * f * 0.6, l = Math.hypot(bx, by) || 1; vx = bx / l; vy = by / l;
    }
  }
  const out = [];
  for (let k = half[0].length - 1; k >= 0; k--) out.push(half[0][k][0], half[0][k][1]);
  out.push(x, y);
  for (const p of half[1]) out.push(p[0], p[1]);
  if (out.length < 4) out.push(x + step, y);
  return out;
}

/**
 * Lays one loaded brush stroke along a path: bristle streaks run with the stroke, ends taper, paint piles up at the sides.
 * hgt (optional) records paint thickness for relief().
 */
export function brush(buf, hgt, w, h, path, { width, color, alpha = 0.95, bristle = 0.4, taper = 0.18, dry = 0, ridge = 0.5, rand, shade = 18 }) {
  const nb = Math.max(2, Math.ceil(width / 0.72)), load = new Float32Array(nb), tint = new Float32Array(nb), pts = path.length / 2;
  let prev = 0;
  for (let k = 0; k < nb; k++) { prev = prev * 0.55 + (rand() - 0.5) * 0.9; load[k] = clamp(1 - bristle * (0.5 + prev), 0, 1); tint[k] = prev * shade * bristle * 2; }
  let total = 0; const seg = [];
  for (let p = 0; p + 1 < pts; p++) { const l = Math.hypot(path[p * 2 + 2] - path[p * 2], path[p * 2 + 3] - path[p * 2 + 1]); seg.push(l); total += l; }
  let run = 0; const phase = rand() * 100;
  for (let p = 0; p + 1 < pts; p++) {
    const L = seg[p]; if (L < 1e-3) continue;
    const ax = path[p * 2], ay = path[p * 2 + 1], ux = (path[p * 2 + 2] - ax) / L, uy = (path[p * 2 + 3] - ay) / L, steps = Math.max(1, Math.ceil(L / 0.7));
    for (let q = 0; q < steps; q++) {
      const s = (run + L * q / steps) / Math.max(1e-3, total), e = Math.min(s, 1 - s) / Math.max(1e-3, taper), wd = width * (e >= 1 ? 1 : Math.sqrt(Math.max(0.05, e * (2 - e))));
      const cx = ax + ux * L * q / steps, cy = ay + uy * L * q / steps;
      for (let k = 0; k < nb; k++) {
        const v = (k / (nb - 1) - 0.5) * wd, x = Math.round(cx - uy * v), y = Math.round(cy + ux * v);
        if (x < 0 || y < 0 || x >= w || y >= h) continue;
        let a = alpha * load[k];
        if (dry > 0) a *= clamp(1.6 - dry * (0.6 + s * 1.6 + 0.9 * Math.sin(phase + k * 2.4 + (run + q) * 0.21)), 0, 1);
        if (a < 0.02) continue;
        const i = y * w + x, j = i * 3, t = tint[k];
        buf[j] += (color[0] + t - buf[j]) * a; buf[j + 1] += (color[1] + t - buf[j + 1]) * a; buf[j + 2] += (color[2] + t - buf[j + 2]) * a;
        if (hgt) { const edge = Math.abs(k / (nb - 1) - 0.5) * 2; hgt[i] += (0.45 + load[k] * 0.4 + ridge * edge * edge * edge + (1 - s) * 0.1 - hgt[i]) * a; }
      }
    }
    run += L;
  }
}

/** Grid of stroke positions with jitter, in random order: [x0,y0,x1,y1,...]. */
export function scatter(w, h, spacing, rand, jitter = 1) {
  const pts = [];
  for (let y = spacing / 2; y < h + spacing / 2; y += spacing) for (let x = spacing / 2; x < w + spacing / 2; x += spacing) pts.push([clamp(x + (rand() - 0.5) * spacing * jitter, 0, w - 1), clamp(y + (rand() - 0.5) * spacing * jitter, 0, h - 1)]);
  for (let i = pts.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); const t = pts[i]; pts[i] = pts[j]; pts[j] = t; }
  return pts;
}

/**
 * Builds a painting from large to small strokes. Each finer layer only touches places that still differ from the source,
 * so faces and edges get small marks while skies keep broad ones.
 * o: { sizes:[px...], length (x width), angle: field, colour(rgb,rand,x,y)->rgb, spacing, tolerance, + brush options }
 */
export function paintLayers(buf, hgt, src, w, h, o) {
  const rand = o.rand;
  o.sizes.forEach((size, layer) => {
    const ref = blurBuf(src, w, h, Math.max(0.6, size * 0.35)), T = layer ? (o.tolerance ?? 26) : -1;
    for (const [x, y] of scatter(w, h, Math.max(1.5, size * (o.spacing ?? 0.62)), rand)) {
      const i = (y | 0) * w + (x | 0), c = at3(ref, i);
      if (T > 0 && Math.abs(c[0] - buf[i * 3]) + Math.abs(c[1] - buf[i * 3 + 1]) + Math.abs(c[2] - buf[i * 3 + 2]) < T * (0.7 + rand() * 0.6)) continue;
      const len = size * (o.length ?? 4) * (0.7 + rand() * 0.6), a = o.angle, step = Math.max(1.5, size * 0.5);
      const path = typeof a === 'number' ? (() => { const q = a + (rand() - 0.5) * (o.wander ?? 0.4); return [x - Math.cos(q) * len / 2, y - Math.sin(q) * len / 2, x + Math.cos(q) * len / 2, y + Math.sin(q) * len / 2]; })() : trace(a, w, h, x, y, len, step);
      brush(buf, hgt, w, h, path, { ...o, width: size * (0.8 + rand() * 0.4), color: o.colour ? o.colour(c, rand, x, y) : c });
    }
  });
}

/** Rakes light across a height plane; returns shading around 0 (positive = lit). angle is where the light comes from. */
export function relief(hgt, w, h, { angle = -2.3, depth = 1 } = {}) {
  const out = new Float32Array(w * h), lx = Math.cos(angle), ly = Math.sin(angle);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, gx = hgt[y * w + Math.min(w - 1, x + 1)] - hgt[y * w + Math.max(0, x - 1)], gy = hgt[Math.min(h - 1, y + 1) * w + x] - hgt[Math.max(0, y - 1) * w + x];
    out[i] = clamp(-(gx * lx + gy * ly) * depth, -1, 1);
  }
  return out;
}
/** Applies relief() shading to a buffer. */
export function light(buf, shade, amount = 60) {
  for (let i = 0; i < shade.length; i++) { const v = shade[i] * amount; buf[i * 3] += v; buf[i * 3 + 1] += v; buf[i * 3 + 2] += v * 0.94; }
}

// ---- surfaces (planes around 0.5 unless noted) ----

/** Paper tooth: fine fibrous grain. */
export function paperGrain(w, h, seed = 1, scale = 1) {
  const n = makeNoise(seed, 256), out = new Float32Array(w * h), k = 1 / (1.6 * scale);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) out[y * w + x] = 0.55 * n(x * k, y * k) + 0.3 * n(x * k * 0.45 + 40, y * k * 0.45) + 0.15 * n(x * k * 2.1, y * k * 0.5 + 70);
  return out;
}
/** Woven canvas: threads passing over and under each other. */
export function canvasWeave(w, h, pitch = 3) {
  const out = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = x / pitch, v = y / pitch, o = (Math.floor(u) + Math.floor(v)) & 1, a = Math.sin(fract(u) * Math.PI), b = Math.sin(fract(v) * Math.PI);
    out[y * w + x] = o ? 0.25 + 0.55 * b * (0.6 + 0.4 * a) : 0.25 + 0.55 * a * (0.6 + 0.4 * b);
  }
  return out;
}
/** Stone or plaster surface: broad unevenness plus fine pitting. */
export function stoneSurface(w, h, seed = 1, scale = 1) {
  const n = makeNoise(seed, 256), out = new Float32Array(w * h), s = Math.min(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) out[y * w + x] = 0.6 * fbm(n, x / (s * 0.16 * scale), y / (s * 0.16 * scale), 6) + 0.4 * fbm(n, x / (s * 0.012 * scale) + 90, y / (s * 0.012 * scale), 2);
  return out;
}
/** Network of fine cracks: 0 = none, 1 = crack. `broken` interrupts them so the net doesn't look mechanical. */
export function crackle(w, h, size, { seed = 1, width = 1, broken = 0.45, warp = 0.35 } = {}) {
  const n = makeNoise(seed + 5, 256), v = voronoi(w, h, size, { seed, warp: (x, y) => [(fbm(n, x / size, y / size, 3) - 0.5) * size * warp * 2, (fbm(n, x / size + 33, y / size + 12, 3) - 0.5) * size * warp * 2] }), out = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; out[i] = clamp(width - v.edge[i] * 0.85, 0, 1) * sstep(broken - 0.12, broken + 0.1, fbm(n, x / (size * 2.4) + 9, y / (size * 2.4), 3)); }
  return out;
}
/** Wood grain running along x. */
export function woodGrain(w, h, seed = 1, pitch = 6) {
  const n = makeNoise(seed, 256), out = new Float32Array(w * h), s = Math.min(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const r = y / pitch + fbm(n, x / (s * 0.7), y / (s * 0.16), 3) * 9;
    out[y * w + x] = 0.5 + 0.32 * Math.sin(r * Math.PI * 2) * (0.5 + n(x / (s * 0.2), y / pitch)) + 0.35 * (n(x / (pitch * 5), y * 0.9) - 0.5);
  }
  return out;
}
/** Uneven coverage of a hand-inked or hand-brushed flat colour, around 1. */
export function inkCoverage(w, h, seed = 1, amount = 0.2) {
  const n = makeNoise(seed, 256), out = new Float32Array(w * h), s = Math.min(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) out[y * w + x] = 1 - amount * (0.65 * fbm(n, x / (s * 0.09), y / (s * 0.09), 3) + 0.35 * n(x * 0.8, y * 0.8));
  return out;
}

/** Frame geometry: distance in pixels from the nearest picture edge. */
export const edgeDistance = (x, y, w, h) => Math.min(x, y, w - 1 - x, h - 1 - y) + 0.5;

/**
 * Seamless scrolling-foliage ornament as a label tile: 0 ground, 1 stem, 2 leaf, 3 leaf vein, 4 flower, 5 flower centre.
 * Used by the manuscript, miniature and Arts and Crafts filters. Returns { size, at(x,y) }.
 */
export function foliage(size, seed = 1, { flowers = 3, leaf = 1, stem = 1 } = {}) {
  const S = Math.max(16, Math.round(size)), map = new Uint8Array(S * S), rand = rng(seed), put = (x, y, v) => { map[((Math.round(y) % S) + S) % S * S + ((Math.round(x) % S) + S) % S] = v; };
  const leafAt = (x, y, a, len) => {
    for (let s = 0; s <= len; s += 0.6) {
      const t = s / len, bend = a + t * 0.5, cx = x + Math.cos(bend) * s, cy = y + Math.sin(bend) * s, hw = Math.sin(Math.PI * Math.pow(t, 0.75)) * len * 0.27 * (1 + 0.18 * Math.sin(t * 24));
      for (let v = -hw; v <= hw; v += 0.6) put(cx - Math.sin(bend) * v, cy + Math.cos(bend) * v, Math.abs(v) < S * 0.006 + 0.4 ? 3 : 2);
    }
  };
  const flowerAt = (x, y, r) => {
    const p = 5 + Math.floor(rand() * 2), a0 = rand() * 6.28;
    for (let v = -r; v <= r; v += 0.7) for (let u = -r; u <= r; u += 0.7) { const d = Math.hypot(u, v) / r, a = Math.atan2(v, u) + a0, e = 0.62 + 0.38 * Math.abs(Math.cos(a * p / 2)); if (d < e) put(x + u, y + v, d < 0.26 ? 5 : d > e - 0.12 || (Math.abs(Math.cos(a * p / 2)) < 0.16 && d > 0.3) ? 3 : 4); }
  };
  // two counter-running spiral scrolls per tile
  const heads = [], leaves = [];
  for (let k = 0; k < flowers; k++) {
    const cx = S * ((k * 0.5 + 0.25) % 1), cy = S * (k + 0.5) / flowers, dir = k % 2 ? 1 : -1, turns = 2.3 * Math.PI, R = S * 0.29;
    for (let a = 0; a < turns; a += 0.7 / R) {
      const r = R * (0.24 + 0.76 * a / turns), x = cx + Math.cos(a * dir + k) * r, y = cy + Math.sin(a * dir + k) * r, t = S * 0.0085 * stem + 0.5;
      for (let v = -t; v <= t; v += 0.6) put(x + Math.cos(a * dir + k) * v, y + Math.sin(a * dir + k) * v, 1);
      if (Math.floor(a / 0.62) !== Math.floor((a - 0.7 / R) / 0.62) && a > 0.9) leaves.push([x, y, a * dir + k + dir * 1.1 + (leaves.length % 2 ? 0.7 : -1.5), S * (0.085 + rand() * 0.05) * leaf]);
    }
    heads.push([cx + Math.cos(k) * R * 0.1, cy, S * (0.078 + rand() * 0.02)]);
  }
  for (const l of leaves) leafAt(...l);
  for (const f of heads) flowerAt(...f);
  return { size: S, at: (x, y) => map[((Math.floor(y) % S) + S) % S * S + ((Math.floor(x) % S) + S) % S] };
}

// ---- lettering: single-stroke capitals on a 4 x 6 grid, drawn at any size and weight ----
const LETTERS = {
  A: '0,6 2,0 4,6|0.8,4 3.2,4', B: '0,6 0,0 2.8,0 3.6,0.8 3.6,2.2 2.8,3 0,3|2.8,3 4,3.8 4,5.2 3,6 0,6', C: '4,1 3,0 1,0 0,1 0,5 1,6 3,6 4,5', D: '0,0 0,6 2.5,6 4,4.5 4,1.5 2.5,0 0,0', E: '4,0 0,0 0,6 4,6|0,3 3,3', F: '4,0 0,0 0,6|0,3 3,3',
  G: '4,1 3,0 1,0 0,1 0,5 1,6 3,6 4,5 4,3.2 2.4,3.2', H: '0,0 0,6|4,0 4,6|0,3 4,3', I: '2,0 2,6', J: '4,0 4,5 3,6 1,6 0,5', K: '0,0 0,6|4,0 0,3.4|1.4,2.4 4,6', L: '0,0 0,6 4,6', M: '0,6 0,0 2,3.4 4,0 4,6', N: '0,6 0,0 4,6 4,0', O: '1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0',
  P: '0,6 0,0 3,0 4,0.9 4,2.4 3,3.3 0,3.3', Q: '1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0|2.6,4.4 4.2,6.4', R: '0,6 0,0 3,0 4,0.9 4,2.3 3,3.2 0,3.2|2,3.2 4,6', S: '4,0.9 3,0 1,0 0,0.9 0,2.2 1,3 3,3 4,3.8 4,5.1 3,6 1,6 0,5.1', T: '0,0 4,0|2,0 2,6', U: '0,0 0,5 1,6 3,6 4,5 4,0', V: '0,0 2,6 4,0', W: '0,0 1,6 2,2.4 3,6 4,0', X: '0,0 4,6|4,0 0,6', Y: '0,0 2,3 4,0|2,3 2,6', Z: '0,0 4,0 0,6 4,6',
  0: '1,0 3,0 4,1 4,5 3,6 1,6 0,5 0,1 1,0|3.4,1 0.6,5', 1: '0.8,1.2 2,0 2,6|0.6,6 3.4,6', 2: '0,1 1,0 3,0 4,1 4,2.2 0,6 4,6', 3: '0,0 4,0 2,2.4 3.2,2.4 4,3.4 4,5 3,6 1,6 0,5', 4: '3,6 3,0 0,4.2 4,4.2', 5: '4,0 0.4,0 0,2.7 3,2.4 4,3.4 4,5 3,6 1,6 0,5.2', 6: '3.6,0 1.4,0 0,2.4 0,5 1,6 3,6 4,5 4,3.8 3,2.8 1,2.8 0,3.8', 7: '0,0 4,0 1.4,6', 8: '1,3 0,2.2 0,0.9 1,0 3,0 4,0.9 4,2.2 3,3 1,3 0,3.9 0,5.1 1,6 3,6 4,5.1 4,3.9 3,3', 9: '4,2.2 3,3.2 1,3.2 0,2.2 0,1 1,0 3,0 4,1 4,3.6 2.6,6 0.4,6',
  '.': '1.8,5.8 2.2,6', ',': '2.2,5.4 1.6,6.8', ':': '2,1.8 2,2.1|2,5.2 2,5.5', '-': '0.8,3 3.2,3', '+': '2,1.2 2,4.8|0.2,3 3.8,3', '=': '0.4,2.1 3.6,2.1|0.4,4 3.6,4', '*': '2,1 2,5|0.3,2 3.7,4|3.7,2 0.3,4', '/': '4,0 0,6', '#': '1.2,0.6 1.2,5.4|2.8,0.6 2.8,5.4|0,2 4,2|0,4 4,4', '!': '2,0 2,4|2,5.6 2,6', '?': '0,1 1,0 3,0 4,1 4,2 2,3.2 2,4|2,5.6 2,6', '%': '4,0 0,6|0.4,0.4 1.4,0.4 1.4,1.6 0.4,1.6 0.4,0.4|2.6,4.4 3.6,4.4 3.6,5.6 2.6,5.6 2.6,4.4', '&': '4,6 0.8,1.6 0.8,0.6 1.8,0 2.8,0.6 2.8,1.6 0,3.8 0,5.2 1.2,6 2.6,6 4,3.6', "'": '2,0 2,1.4', ' ': '',
};
const PARSED = {};
/** Line segments of a character on the 4 x 6 grid: [[x0,y0,x1,y1], ...]. */
export function glyph(ch) {
  const c = LETTERS[ch] !== undefined ? ch : String(ch).toUpperCase();
  if (!PARSED[c]) PARSED[c] = (LETTERS[c] || '').split('|').filter(Boolean).flatMap((s) => { const p = s.split(' ').map((q) => q.split(',').map(Number)); return p.slice(1).map((q, i) => [...p[i], ...q]); });
  return PARSED[c];
}
export const GLYPHS = Object.keys(LETTERS);
/** Draws text (capitals) with its top-left corner at x,y. size = cap height in px, weight = stroke width. cb(i, coverage). */
export function text(w, h, str, x, y, size, weight, cb, { spacing = 5.6, angle = 0 } = {}) {
  const k = size / 6, c = Math.cos(angle), s = Math.sin(angle);
  [...str].forEach((ch, n) => { for (const [a, b, d, e] of glyph(ch)) { const ax = (a + n * spacing) * k, ay = b * k, bx = (d + n * spacing) * k, by = e * k; line(w, h, x + ax * c - ay * s, y + ax * s + ay * c, x + bx * c - by * s, y + bx * s + by * c, weight, cb); } });
}
