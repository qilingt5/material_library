import { clamp, autoTone, createImage, toGray, blurPlane, makeNoise, fbm, rampColor, parseColor, mix } from './utils.js';

export const name = 'parchment';
export const description = 'Aged parchment: sepia ink on fibrous paper with stains, foxing spots and burnt, darkened edges.';
export const defaults = {
  autoTone: true,     // normalise dark/flat sources first
  ink: 0.85,          // how strongly the photo shows through as ink (0..1)
  aging: 0.6,         // stains and yellowing (0..1)
  burn: 0.55,         // darkened, burnt edges (0..1)
  fibre: 0.35,        // paper fibre texture (0..1)
  paperLight: '#efdcae',
  paperDark: '#b28a4f',
  inkColor: '#3a2410',
  seed: 11,
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  if (o.autoTone) img = autoTone(img);
  const { width: w, height: h } = img;
  const short = Math.min(w, h);
  const gray = blurPlane(toGray(img), w, h, 1);
  const light = parseColor(o.paperLight), dark = parseColor(o.paperDark), ink = parseColor(o.inkColor);
  const noise = makeNoise(o.seed, 256);
  const fineScale = 140 / short, bigScale = 4 / short, spotScale = 22 / short;
  const ramp = [[0, ink], [0.45, dark], [1, light]];
  const out = createImage(w, h);
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const i = y * w + x, j = i * 4;
      // paper base: blotchy tone + fine fibres
      const big = fbm(noise, x * bigScale, y * bigScale, 4);
      const fibre = noise(x * fineScale * 0.15, y * fineScale * 3) * 0.5 + noise(x * fineScale * 3, y * fineScale * 0.15) * 0.5;
      let t = 0.72 + (big - 0.5) * o.aging * 0.9 + (fibre - 0.5) * o.fibre * 0.5;
      // the photograph acts as the "ink" layer
      const ph = Math.pow(gray[i] / 255, 1.15);
      t = mix(t, t * ph * 1.15, o.ink);
      // foxing spots
      const spot = noise(x * spotScale + 40, y * spotScale + 40);
      if (spot > 0.86) t -= (spot - 0.86) * 2.4 * o.aging;
      // burnt edges
      const ex = Math.min(x, w - 1 - x) / (w * 0.5), ey = Math.min(y, h - 1 - y) / (h * 0.5);
      const edge = Math.min(ex, ey);
      const wobble = fbm(noise, x * 9 / short, y * 9 / short, 3) * 0.22;
      const burnAmt = clamp((0.18 + wobble - edge) / 0.18, 0, 1) * o.burn;
      t *= 1 - burnAmt * 0.85;
      const c = rampColor(ramp, clamp(t, 0, 1));
      out.data[j] = c[0] * (1 - burnAmt * 0.3);
      out.data[j + 1] = c[1] * (1 - burnAmt * 0.45);
      out.data[j + 2] = c[2] * (1 - burnAmt * 0.6);
      out.data[j + 3] = 255;
    }
  }
  return out;
}

export default { name, description, defaults, apply };
