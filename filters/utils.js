// Shared helpers for the filter modules. No dependencies; works in browsers and Node.
// An "image" is any object { width, height, data } where data is an RGBA Uint8ClampedArray
// (a browser ImageData satisfies this). Filters never mutate their input.

export const clamp = (v, lo = 0, hi = 255) => (v < lo ? lo : v > hi ? hi : v);

export function createImage(width, height) {
  return { width, height, data: new Uint8ClampedArray(width * height * 4) };
}

export function cloneImage(img) {
  return { width: img.width, height: img.height, data: new Uint8ClampedArray(img.data) };
}

/** Deterministic PRNG (mulberry32) so filters give identical output for the same seed. */
export function rng(seed = 1) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const luma = (r, g, b) => 0.2126 * r + 0.7152 * g + 0.0722 * b;

/** Float32 luminance plane (0..255). */
export function toGray(img) {
  const { width: w, height: h, data: d } = img;
  const out = new Float32Array(w * h);
  for (let i = 0, j = 0; i < out.length; i++, j += 4) out[i] = luma(d[j], d[j + 1], d[j + 2]);
  return out;
}

/** Writes a gray plane (0..255) into an opaque RGBA image. */
export function grayToImage(gray, w, h) {
  const out = createImage(w, h);
  for (let i = 0, j = 0; i < gray.length; i++, j += 4) {
    const v = clamp(gray[i]);
    out.data[j] = out.data[j + 1] = out.data[j + 2] = v;
    out.data[j + 3] = 255;
  }
  return out;
}

/** Separable box blur approximating a Gaussian (3 passes). Works on any single-channel Float32Array. */
export function blurPlane(src, w, h, radius) {
  const r = Math.max(0, Math.round(radius));
  if (r === 0) return Float32Array.from(src);
  let a = Float32Array.from(src);
  let b = new Float32Array(src.length);
  for (let pass = 0; pass < 3; pass++) {
    boxH(a, b, w, h, r);
    boxV(b, a, w, h, r);
  }
  return a;
}

/**
 * Gaussian blur of a single-channel Float32Array; sigma is the standard deviation in pixels (edge pixels are extended outward).
 * Uses the exact kernel up to sigma 12. Beyond that, four box passes sized to the same variance stand in for it:
 * photos differ from the exact result by a few levels at most, and the cost barely grows with sigma.
 */
export function gaussianPlane(src, w, h, sigma) {
  const out = Float32Array.from(src);
  if (!(sigma > 0)) return out;
  let pad, blurLine;                                                  // blurLine(line, tmp, n) -> the buffer with the result, starting at 0
  if (sigma <= 12) {
    pad = Math.ceil(sigma * 3);
    const k = new Float32Array(pad + 1);
    let sum = 0;
    for (let i = 0; i <= pad; i++) { k[i] = Math.exp(-(i * i) / (2 * sigma * sigma)); sum += i ? 2 * k[i] : k[i]; }
    for (let i = 0; i <= pad; i++) k[i] /= sum;
    blurLine = (line, tmp, n) => {
      for (let x = 0; x < n; x++) {
        const c = x + pad; let v = k[0] * line[c];
        for (let i = 1; i <= pad; i++) v += k[i] * (line[c - i] + line[c + i]);
        tmp[x] = v;
      }
      return tmp;
    };
  } else {
    const P = 4, target = 12 * sigma * sigma;
    let lo = Math.floor(Math.sqrt(target / P + 1)); if (lo % 2 === 0) lo--;       // odd box widths: lo, then lo + 2
    const nLo = Math.round((P * (lo + 2) ** 2 - P - target) / (4 * lo + 4));
    const widths = Array.from({ length: P }, (_, i) => (i < nLo ? lo : lo + 2));
    pad = widths.reduce((a, b) => a + (b - 1) / 2, 0);
    blurLine = (line, tmp, n) => {
      let a = line, b = tmp, len = n + 2 * pad;
      for (const width of widths) {                                   // each pass uses up its share of the padding
        let sum = 0; for (let i = 0; i < width; i++) sum += a[i];
        len -= width - 1;
        for (let x = 0; x < len; x++) { b[x] = sum / width; sum += a[x + width] - a[x]; }
        [a, b] = [b, a];
      }
      return a;
    };
  }
  const size = Math.max(w, h) + 2 * pad + 1, line = new Float64Array(size), tmp = new Float64Array(size);
  const run = (start, step, n) => {
    line.fill(out[start], 0, pad); line.fill(out[start + (n - 1) * step], pad + n, n + 2 * pad + 1);
    for (let x = 0; x < n; x++) line[pad + x] = out[start + x * step];
    const res = blurLine(line, tmp, n);
    for (let x = 0; x < n; x++) out[start + x * step] = res[x];
  };
  for (let y = 0; y < h; y++) run(y * w, 1, w);
  for (let x = 0; x < w; x++) run(x, w, h);
  return out;
}

function boxH(src, dst, w, h, r) {
  const div = 2 * r + 1;
  for (let y = 0; y < h; y++) {
    const row = y * w;
    let sum = 0;
    for (let x = -r; x <= r; x++) sum += src[row + Math.min(w - 1, Math.max(0, x))];
    for (let x = 0; x < w; x++) {
      dst[row + x] = sum / div;
      sum += src[row + Math.min(w - 1, x + r + 1)] - src[row + Math.max(0, x - r)];
    }
  }
}

function boxV(src, dst, w, h, r) {
  const div = 2 * r + 1;
  for (let x = 0; x < w; x++) {
    let sum = 0;
    for (let y = -r; y <= r; y++) sum += src[Math.min(h - 1, Math.max(0, y)) * w + x];
    for (let y = 0; y < h; y++) {
      dst[y * w + x] = sum / div;
      sum += src[Math.min(h - 1, y + r + 1) * w + x] - src[Math.max(0, y - r) * w + x];
    }
  }
}

/** Splits RGBA into three Float32 planes. */
export function splitChannels(img) {
  const n = img.width * img.height;
  const R = new Float32Array(n), G = new Float32Array(n), B = new Float32Array(n);
  for (let i = 0, j = 0; i < n; i++, j += 4) { R[i] = img.data[j]; G[i] = img.data[j + 1]; B[i] = img.data[j + 2]; }
  return [R, G, B];
}

/** Sobel gradient magnitude of a gray plane (0..~1443). */
export function sobel(gray, w, h) {
  const out = new Float32Array(w * h);
  const at = (x, y) => gray[Math.min(h - 1, Math.max(0, y)) * w + Math.min(w - 1, Math.max(0, x))];
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const gx = -at(x - 1, y - 1) - 2 * at(x - 1, y) - at(x - 1, y + 1) + at(x + 1, y - 1) + 2 * at(x + 1, y) + at(x + 1, y + 1);
      const gy = -at(x - 1, y - 1) - 2 * at(x, y - 1) - at(x + 1, y - 1) + at(x - 1, y + 1) + 2 * at(x, y + 1) + at(x + 1, y + 1);
      out[y * w + x] = Math.hypot(gx, gy);
    }
  }
  return out;
}

/** Smooth 2D value noise in 0..1 (seeded). Frequency is in cells across the shorter image side. */
export function makeNoise(seed = 1, size = 256) {
  const rand = rng(seed);
  const lattice = new Float32Array(size * size);
  for (let i = 0; i < lattice.length; i++) lattice[i] = rand();
  const fade = (t) => t * t * (3 - 2 * t);
  return function noise(x, y) {
    const xi = Math.floor(x), yi = Math.floor(y);
    const xf = fade(x - xi), yf = fade(y - yi);
    const x0 = ((xi % size) + size) % size, x1 = (x0 + 1) % size;
    const y0 = ((yi % size) + size) % size, y1 = (y0 + 1) % size;
    const a = lattice[y0 * size + x0], b = lattice[y0 * size + x1];
    const c = lattice[y1 * size + x0], d = lattice[y1 * size + x1];
    return (a + (b - a) * xf) + ((c + (d - c) * xf) - (a + (b - a) * xf)) * yf;
  };
}

/** Fractal (multi-octave) noise built on makeNoise, 0..1. */
export function fbm(noise, x, y, octaves = 4) {
  let amp = 0.5, f = 1, sum = 0, norm = 0;
  for (let o = 0; o < octaves; o++) { sum += noise(x * f, y * f) * amp; norm += amp; amp *= 0.5; f *= 2; }
  return sum / norm;
}

/** Bilinear sample of an RGBA image; returns [r,g,b,a]. */
export function sampleBilinear(img, x, y, out = [0, 0, 0, 0]) {
  const { width: w, height: h, data: d } = img;
  const xc = Math.min(w - 1, Math.max(0, x)), yc = Math.min(h - 1, Math.max(0, y));
  const x0 = Math.floor(xc), y0 = Math.floor(yc), x1 = Math.min(w - 1, x0 + 1), y1 = Math.min(h - 1, y0 + 1);
  const fx = xc - x0, fy = yc - y0;
  for (let c = 0; c < 4; c++) {
    const a = d[(y0 * w + x0) * 4 + c], b = d[(y0 * w + x1) * 4 + c];
    const e = d[(y1 * w + x0) * 4 + c], f = d[(y1 * w + x1) * 4 + c];
    out[c] = (a + (b - a) * fx) * (1 - fy) + (e + (f - e) * fx) * fy;
  }
  return out;
}

/** Linear colour ramp lookup. stops = [[pos0..1,[r,g,b]], ...] sorted by pos. */
export function rampColor(stops, t) {
  if (t <= stops[0][0]) return stops[0][1];
  for (let i = 1; i < stops.length; i++) {
    if (t <= stops[i][0]) {
      const [p0, c0] = stops[i - 1], [p1, c1] = stops[i];
      const k = (t - p0) / (p1 - p0 || 1);
      return [c0[0] + (c1[0] - c0[0]) * k, c0[1] + (c1[1] - c0[1]) * k, c0[2] + (c1[2] - c0[2]) * k];
    }
  }
  return stops[stops.length - 1][1];
}

/** "#rrggbb" or [r,g,b] -> [r,g,b]. */
export function parseColor(c) {
  if (Array.isArray(c)) return c;
  const m = /^#?([0-9a-f]{6})$/i.exec(c);
  if (!m) throw new Error(`Bad colour: ${c}`);
  const n = parseInt(m[1], 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

/** RGB (0..255) -> [hue 0..360, saturation 0..1, lightness 0..1]. */
export function rgbToHsl(r, g, b) {
  const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min, l = (max + min) / 510;
  if (d === 0) return [0, 0, l];
  const h = max === r ? (g - b) / d : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [(h * 60 + 360) % 360, d / 255 / (1 - Math.abs(2 * l - 1)), l];
}

/** [hue in degrees (any range), saturation 0..1, lightness 0..1] -> RGB (0..255). */
export function hslToRgb(h, s, l) {
  const a = s * Math.min(l, 1 - l), hh = (((h % 360) + 360) % 360) / 30;
  const f = (n) => { const k = (n + hh) % 12; return 255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1))); };
  return [f(0), f(8), f(4)];
}

export function mix(a, b, t) { return a + (b - a) * t; }

/**
 * Normalises tone so dark or flat sources still give readable results: stretches luminance between the
 * 2nd and 98th percentile, then applies a gamma that lifts the median towards `targetMedian`.
 * Returns a new image (input untouched). strength 0..1 blends between original and normalised.
 */
export function autoTone(img, { targetMedian = 0.4, strength = 1, minGamma = 0.7 } = {}) {
  const { width: w, height: h, data: s } = img;
  const n = w * h, hist = new Uint32Array(256);
  for (let i = 0; i < n; i++) hist[Math.round(luma(s[i * 4], s[i * 4 + 1], s[i * 4 + 2]))]++;
  const find = (frac) => { let acc = 0; for (let v = 0; v < 256; v++) { acc += hist[v]; if (acc >= n * frac) return v / 255; } return 1; };
  let lo = find(0.02), hi = find(0.98);
  if (hi - lo < 0.1) { lo = 0; hi = 1; }
  const med = clamp((find(0.5) - lo) / (hi - lo), 0.02, 0.98);
  const gamma = clamp(Math.log(targetMedian) / Math.log(med), minGamma, 1.6);
  const lut = new Float32Array(256);
  for (let v = 0; v < 256; v++) {
    const t = clamp((v / 255 - lo) / (hi - lo), 0, 1);
    lut[v] = Math.pow(t, gamma) * 255;
  }
  const out = createImage(w, h);
  for (let i = 0; i < n; i++) {
    const j = i * 4, l = luma(s[j], s[j + 1], s[j + 2]);
    const target = lut[Math.round(l)];
    const k = l > 1 ? target / l : 1;                 // scale colour so hue is preserved
    for (let c = 0; c < 3; c++) out.data[j + c] = clamp(s[j + c] + (s[j + c] * k - s[j + c]) * strength);
    out.data[j + 3] = s[j + 3];
  }
  return out;
}
