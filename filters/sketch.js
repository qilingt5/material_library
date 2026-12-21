import { clamp, createImage, toGray, blurPlane, sobel, makeNoise, fbm, parseColor, rng } from './utils.js';

export const name = 'sketch';
export const description = 'Hand-drawn pencil sketch: colour-dodge shading, Sobel pencil outlines, wobbly strokes, optional cross-hatching and paper grain.';
export const defaults = {
  blurRadius: 0,        // 0 = automatic (about 1.2% of the short side)
  detail: 1.0,          // 0.5 soft .. 1.5 crisp shading
  edgeStrength: 0.9,    // darkness of pencil outlines (0 disables)
  wobble: 1.0,          // hand-tremor displacement, 0 = perfectly straight
  hatching: 0.5,        // 0..1 diagonal hatch in dark areas
  grain: 0.25,          // paper tooth 0..1
  paper: '#f6f1e6',
  graphite: '#26262b',
  seed: 7,
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const short = Math.min(w, h);
  const radius = o.blurRadius || Math.max(2, Math.round(short * 0.012));
  const gray = toGray(img);
  const inv = new Float32Array(gray.length);
  for (let i = 0; i < gray.length; i++) inv[i] = 255 - gray[i];
  const blurInv = blurPlane(inv, w, h, radius);
  const edges = sobel(blurPlane(gray, w, h, Math.max(1, radius / 4)), w, h);

  // colour dodge: gray / (1 - blurredInverse)
  const shade = new Float32Array(gray.length);
  for (let i = 0; i < gray.length; i++) {
    const d = Math.min(255, (gray[i] * 255) / Math.max(1, 255 - blurInv[i]));
    shade[i] = Math.pow(d / 255, 1 / o.detail) * 255;
  }

  // pencil outlines + hatching in the dark areas
  const line = new Float32Array(gray.length);
  const hatchStep = Math.max(3, Math.round(short / 150));
  for (let y = 0, i = 0; y < h; y++) {
    for (let x = 0; x < w; x++, i++) {
      let v = shade[i];
      v *= 1 - clamp((edges[i] / 400) * o.edgeStrength * 1.4, 0, 0.85);
      if (o.hatching > 0 && gray[i] < 120) {
        const dark = (120 - gray[i]) / 120;
        const stripe = ((x + y) % hatchStep) / hatchStep;
        if (stripe < 0.28) v *= 1 - o.hatching * 0.55 * dark;
      }
      line[i] = v;
    }
  }

  // wobble: displace sampling by smooth noise to mimic an unsteady hand
  const noise = makeNoise(o.seed, 128);
  const amp = o.wobble * short * 0.0035;
  const freq = 6 / short * 24;
  const grainRand = rng(o.seed + 99);
  const paper = parseColor(o.paper), ink = parseColor(o.graphite);
  const out = createImage(w, h);
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      let sx = x, sy = y;
      if (amp > 0) {
        sx += (fbm(noise, x * freq / 24, y * freq / 24, 2) - 0.5) * 2 * amp;
        sy += (fbm(noise, x * freq / 24 + 31.7, y * freq / 24 + 17.3, 2) - 0.5) * 2 * amp;
      }
      const xi = Math.min(w - 1, Math.max(0, Math.round(sx)));
      const yi = Math.min(h - 1, Math.max(0, Math.round(sy)));
      let v = line[yi * w + xi] / 255;
      v = clamp(v + (grainRand() - 0.5) * 0.35 * o.grain, 0, 1);
      const j = (y * w + x) * 4;
      out.data[j] = ink[0] + (paper[0] - ink[0]) * v;
      out.data[j + 1] = ink[1] + (paper[1] - ink[1]) * v;
      out.data[j + 2] = ink[2] + (paper[2] - ink[2]) * v;
      out.data[j + 3] = 255;
    }
  }
  return out;
}

export default { name, description, defaults, apply };
