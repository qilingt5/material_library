import { clamp, createImage, toGray, blurPlane, makeNoise, fbm, rampColor, parseColor } from './utils.js';

export const name = 'material';
export const description = 'Re-materials the picture by tone: polished marble, aged bronze, gold leaf, silver, or terracotta. Luminance is mapped through a metal/stone colour ramp with specular glints and surface texture.';
export const defaults = { material: 'gold', shine: 0.6, texture: 0.35, relief: 1.0, seed: 5 };

const RAMPS = {
  gold: [[0, [26, 16, 4]], [0.3, [120, 80, 14]], [0.55, [214, 164, 46]], [0.8, [255, 222, 120]], [1, [255, 250, 215]]],
  bronze: [[0, [14, 10, 8]], [0.3, [70, 44, 24]], [0.6, [150, 100, 52]], [0.85, [205, 160, 100]], [1, [236, 214, 170]]],
  silver: [[0, [10, 11, 14]], [0.35, [88, 92, 100]], [0.7, [186, 190, 198]], [1, [248, 250, 252]]],
  marble: [[0, [34, 34, 38]], [0.4, [150, 148, 144]], [0.75, [226, 223, 214]], [1, [252, 250, 244]]],
  terracotta: [[0, [30, 12, 6]], [0.4, [128, 56, 30]], [0.75, [196, 102, 62]], [1, [236, 170, 120]]],
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const ramp = Array.isArray(o.material) ? o.material.map(([p, c]) => [p, parseColor(c)]) : RAMPS[o.material];
  if (!ramp) throw new Error(`Unknown material "${o.material}". Use ${Object.keys(RAMPS).join(', ')}`);
  const g = toGray(img), soft = blurPlane(g, w, h, Math.max(1, Math.min(w, h) / 200));
  const noise = makeNoise(o.seed, 256), short = Math.min(w, h);
  const out = createImage(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 4;
    let t = g[i] / 255;
    t += (g[i] - soft[i]) / 255 * 1.2 * o.relief;                                   // local contrast = surface relief
    if (o.material === 'marble') {                                                    // veining: thin dark ridges of warped noise
      const v = Math.abs(fbm(noise, x / (short * 0.22) + fbm(noise, x / (short * 0.5), y / (short * 0.5), 3) * 2, y / (short * 0.22), 5) - 0.5);
      t -= clamp(0.04 - v, 0, 0.04) * 6 * o.texture;
    } else {
      t += (fbm(noise, x / (short * 0.012), y / (short * 0.012), 3) - 0.5) * 0.18 * o.texture;      // hammered/grain surface
    }
    t = clamp(t, 0, 1);
    const c = rampColor(ramp, t), spec = Math.pow(clamp((t - 0.78) / 0.22, 0, 1), 2) * o.shine * 120;
    out.data[j] = clamp(c[0] + spec); out.data[j + 1] = clamp(c[1] + spec); out.data[j + 2] = clamp(c[2] + spec * 0.95); out.data[j + 3] = img.data[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply };
