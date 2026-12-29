import { clamp, makeNoise, fbm, rampColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, gauss, contours, backdrop, stoneSurface, relief, light, sstep, hash } from '../artkit.js';

export const name = 'cavePainting';
export const description = 'Palaeolithic cave painting (Lascaux, Altamira): ochre and manganese pigment blown and rubbed onto an uneven limestone wall, with smudged charcoal contours. The wall stays bare around the subject.';
export const defaults = { pigment: 1, contour: 1, relief: 1, spray: 0.6, seed: 3 };

const WALL = [[0, [150, 116, 78]], [0.4, [196, 164, 118]], [0.7, [222, 198, 156]], [1, [238, 224, 194]]];
const PIGMENT = [[0, [38, 26, 22]], [0.35, [92, 38, 24]], [0.65, [158, 74, 36]], [1, [200, 138, 62]]];   // manganese black .. red ochre .. yellow ochre

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), b = newBuf(w, h), noise = makeNoise(o.seed, 256);
  const t = tone(img, { median: 0.5 }), soft = gauss(t, w, h, short / 160), bg = backdrop(img), wall = stoneSurface(w, h, o.seed), figure = gauss(bg.ground, w, h, short / 90);
  const ink = gauss(contours(t, w, h, { sigma: short / 210, amount: 16, sharp: 5 }), w, h, short / 420);
  const useBg = bg.share > 0.12 ? 1 : 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x;
    over(b, i, rampColor(WALL, clamp((wall[i] - 0.5) * 1.7 + 0.55 + (fbm(noise, x / (short * 0.6), y / (short * 0.6), 3) - 0.5) * 0.7, 0, 1)), 1);
    const bare = figure[i] * useBg, d = clamp(1 - soft[i], 0, 1);
    // pigment catches on the raised parts of the rock and thins out in the hollows
    const grab = sstep(0.3, 0.62, wall[i] + (hash(x, y, o.seed) - 0.5) * 0.5 * o.spray + d * 0.35 - 0.12);
    const zone = fbm(noise, x / (short * 0.35) + 20, y / (short * 0.35), 2);
    const a = clamp((sstep(0.12, 0.75, d) * 0.9 + 0.3) * grab * (1 - bare), 0, 0.94) * o.pigment;
    stain(b, i, rampColor(PIGMENT, clamp(1.05 - d * 1.05 + (zone - 0.5) * 0.5, 0, 1)), a);
    // a breath of sprayed ochre hangs around the figure
    const halo = 4 * bare * (1 - bare); if (halo > 0.05) stain(b, i, [176, 92, 48], halo * 0.4 * o.spray * (hash(x, y, 9) > 0.45 ? 1 : 0.3));
    over(b, i, [34, 26, 23], clamp(ink[i] * 1.25 * o.contour, 0, 0.9) * (0.45 + 0.55 * grab) * (1 - bare * 0.6));
  }
  light(b, relief(gauss(wall, w, h, short / 300), w, h, { depth: 11 * o.relief }), 46);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
