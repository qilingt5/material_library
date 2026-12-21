import { clamp, autoTone, createImage, toGray, blurPlane, sobel, splitChannels, rampColor, rng, luma } from './utils.js';

export const name = 'cyberpunk';
export const description = 'Neon cyberpunk look: magenta/cyan split-toning, bloom, chromatic aberration, scanlines, neon edge glow and optional glitch bands.';
export const defaults = {
  autoTone: true,       // normalise dark/flat sources first
  tint: 0.75,           // strength of the neon colour grade (0..1)
  contrast: 1.25,
  saturation: 1.35,
  bloom: 0.55,          // glow from bright areas
  aberration: 0.004,    // chromatic aberration shift as a fraction of width
  scanlines: 0.18,      // 0..1
  edgeGlow: 0.45,       // neon outlines
  glitch: 0.0,          // 0..1 number/intensity of horizontal glitch bands
  seed: 3,
};

const RAMP = [
  [0.0, [8, 4, 34]],
  [0.35, [70, 20, 150]],
  [0.6, [235, 40, 170]],
  [0.82, [90, 160, 255]],
  [1.0, [120, 255, 240]],
];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  if (o.autoTone) img = autoTone(img);
  const { width: w, height: h, data: src } = img;
  const n = w * h;
  const gray = toGray(img);
  const R = new Float32Array(n), G = new Float32Array(n), B = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const j = i * 4;
    let r = src[j], g = src[j + 1], b = src[j + 2];
    // contrast + saturation
    r = (r - 128) * o.contrast + 128; g = (g - 128) * o.contrast + 128; b = (b - 128) * o.contrast + 128;
    const l = luma(r, g, b);
    r = l + (r - l) * o.saturation; g = l + (g - l) * o.saturation; b = l + (b - l) * o.saturation;
    // neon gradient map blended in
    const t = clamp(gray[i] / 255, 0, 1);
    const [tr, tg, tb] = rampColor(RAMP, t);
    R[i] = r * (1 - o.tint) + tr * o.tint;
    G[i] = g * (1 - o.tint) + tg * o.tint;
    B[i] = b * (1 - o.tint) + tb * o.tint;
  }

  // bloom: blur only the bright part and add it back
  if (o.bloom > 0) {
    const radius = Math.max(2, Math.round(Math.min(w, h) * 0.02));
    const bright = (P) => P.map((v) => Math.max(0, v - 150));
    const bR = blurPlane(bright(R), w, h, radius), bG = blurPlane(bright(G), w, h, radius), bB = blurPlane(bright(B), w, h, radius);
    for (let i = 0; i < n; i++) { R[i] += bR[i] * o.bloom * 2.2; G[i] += bG[i] * o.bloom * 2.2; B[i] += bB[i] * o.bloom * 2.2; }
  }

  // neon edge glow (cyan on one side, pink on the other via gradient direction hash)
  if (o.edgeGlow > 0) {
    const e = blurPlane(sobel(blurPlane(gray, w, h, 1), w, h), w, h, 1);
    for (let i = 0; i < n; i++) {
      const k = clamp(e[i] / 260, 0, 1) * o.edgeGlow;
      const x = i % w;
      const mixv = (Math.sin(x / w * Math.PI * 2) + 1) / 2;
      R[i] += k * (255 * mixv + 40 * (1 - mixv)) ; G[i] += k * (60 * mixv + 240 * (1 - mixv)); B[i] += k * (210 * mixv + 255 * (1 - mixv));
    }
  }

  // glitch: shift a few horizontal bands sideways
  const rand = rng(o.seed);
  const bands = [];
  if (o.glitch > 0) {
    const count = Math.round(2 + o.glitch * 10);
    for (let k = 0; k < count; k++) {
      const y0 = Math.floor(rand() * h), bh = Math.max(2, Math.floor(rand() * h * 0.04 * (0.5 + o.glitch)));
      bands.push([y0, y0 + bh, Math.round((rand() - 0.5) * w * 0.12 * o.glitch)]);
    }
  }
  const shift = Math.round(o.aberration * w);
  const out = createImage(w, h);
  for (let y = 0; y < h; y++) {
    let dx = 0;
    for (const [a, b, s] of bands) if (y >= a && y < b) dx += s;
    const scan = o.scanlines > 0 && y % 3 === 2 ? 1 - o.scanlines : 1;
    for (let x = 0; x < w; x++) {
      const xr = Math.min(w - 1, Math.max(0, x - shift + dx)), xg = Math.min(w - 1, Math.max(0, x + dx)), xb = Math.min(w - 1, Math.max(0, x + shift + dx));
      const j = (y * w + x) * 4;
      out.data[j] = clamp(R[y * w + xr] * scan);
      out.data[j + 1] = clamp(G[y * w + xg] * scan);
      out.data[j + 2] = clamp(B[y * w + xb] * scan);
      out.data[j + 3] = 255;
    }
  }
  return out;
}

export default { name, description, defaults, apply };
