import { clamp, autoTone, createImage, makeNoise, fbm, blurPlane, toGray, parseColor, sampleBilinear } from './utils.js';
import { kuwahara } from './oilpaint.js';

export const name = 'watercolor';
export const description = 'Watercolour wash: soft flat regions, pigment pooling at edges, colour bleed and cold-press paper grain on white paper.';
export const defaults = { autoTone: true, radius: 0, wash: 0.35, pigment: 0.9, bleed: 0.6, edgeDark: 0.6, grain: 0.35, paper: '#fbf8f0', seed: 9 };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  if (o.autoTone) img = autoTone(img);
  const { width: w, height: h } = img;
  const short = Math.min(w, h), noise = makeNoise(o.seed, 256), paper = parseColor(o.paper);
  // 1) bleed: warp the source slightly with low-frequency noise so colour edges wander
  let src = img;
  if (o.bleed > 0) {
    src = createImage(w, h);
    const amp = o.bleed * short * 0.012, px = [0, 0, 0, 0];
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const dx = (fbm(noise, x / (short * 0.08), y / (short * 0.08), 3) - 0.5) * 2 * amp;
      const dy = (fbm(noise, x / (short * 0.08) + 17, y / (short * 0.08) + 9, 3) - 0.5) * 2 * amp;
      sampleBilinear(img, x + dx, y + dy, px);
      const j = (y * w + x) * 4; src.data[j] = px[0]; src.data[j + 1] = px[1]; src.data[j + 2] = px[2]; src.data[j + 3] = 255;
    }
  }
  const soft = kuwahara(src, o.radius || Math.max(2, Math.round(short / 150)));
  const gl = blurPlane(toGray(soft), w, h, Math.max(1, short / 160)), gs = blurPlane(toGray(soft), w, h, Math.max(2, short / 60));
  const out = createImage(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 4;
    const pool = clamp((gs[i] - gl[i]) / 18, 0, 1) * o.edgeDark;            // pigment gathers where the area is darker than its surroundings
    const dens = 0.78 + 0.44 * fbm(noise, x / (short * 0.05) + 40, y / (short * 0.05) + 3, 4); // uneven pigment
    const g = (fbm(noise, x / 2.2, y / 2.2, 2) - 0.5) * o.grain * 36;
    for (let c = 0; c < 3; c++) {
      const col = soft.data[j + c] / 255;
      const wash = 1 - o.wash * (0.6 + 0.4 * col);                                // lighten like thin transparent paint
      let amt = clamp((1 - col) * o.pigment * wash * 1.2, 0, 0.97);
      amt *= 1 + (dens - 1) * 4 * amt * (1 - amt);                                // uneven pigment shows in mid-tones, not in solid dark/light
      let t = 1 - clamp(amt, 0, 0.97);
      t *= 1 - pool * 0.35;
      out.data[j + c] = clamp(paper[c] * t + g);
    }
    out.data[j + 3] = 255;
  }
  return out;
}

export default { name, description, defaults, apply };
