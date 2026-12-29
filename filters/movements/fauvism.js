import { clamp, rng, parseColor, makeNoise } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, retone, flowField, paintLayers, relief, light, contours, gauss, lab, sstep, lerp3, rgbToHsv, colourfulness } from '../artkit.js';

export const name = 'fauvism';
export const description = 'Fauvism (Matisse, Derain, Vlaminck): colour cut loose from nature. Greens and blues for shadow, orange, rose and lemon for light, slapped on in broad patches with bare canvas showing and blue or red drawing on top.';
export const defaults = { wildness: 1, stroke: 1, contour: 1, bare: 0.5, seed: 45 };

const TUBE = ['#142a6e', '#1f5fc0', '#1a7f6b', '#2fa866', '#7a3aa0', '#c21f5b', '#e23a22', '#f2701f', '#f79ab0', '#ffb52e', '#ffe04a', '#8fd0e8', '#bfe3a6', '#fdf0d2'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, rand = rng(o.seed), noise = makeNoise(o.seed, 256), t = tone(img, { median: 0.54 }), src = retone(img, t.map((v) => 0.06 + v * 0.9), 1.4), flow = flowField(t, w, h, short / 30), pal = TUBE.map(parseColor), L = pal.map((c) => lab(...c)), col = colourfulness(src), ang = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, k = sstep(0.3, 0.7, flow.coherence[i]), base = 0.9 + (noise(x / (short * 0.2), y / (short * 0.2)) - 0.5) * 2.2, a = flow.angle[i]; ang[i] = 0.5 * Math.atan2(Math.sin(2 * base) * (1 - k) + Math.sin(2 * a) * k, Math.cos(2 * base) * (1 - k) + Math.cos(2 * a) * k); }
  const colour = (c, r, x, y) => {
    // match lightness first, keep only a loose memory of the real hue, and let each region pull towards its own key
    const q = lab(clamp(c[0]), clamp(c[1]), clamp(c[2])), S = rgbToHsv(clamp(c[0]), clamp(c[1]), clamp(c[2]))[1], hue = clamp(0.62 - 0.42 * o.wildness, 0.03, 1) * col * (0.35 + S), z = noise(x / (short * 0.26) + 11, y / (short * 0.26)); let k = 0, best = Infinity;
    for (let p = 0; p < L.length; p++) { const d = (q[0] - L[p][0]) ** 2 * 1.5 + hue * ((q[1] * 1.6 - L[p][1]) ** 2 + (q[2] * 1.6 - L[p][2]) ** 2) + Math.abs(((p * 0.37 + z * 2) % 1) - 0.5) * 520 * o.wildness + r() * 120; if (d < best) { best = d; k = p; } }
    return lerp3(pal[k], c, 0.1).map((v) => v + (r() - 0.5) * 16);
  };
  const b = newBuf(w, h, [240, 228, 200]), hgt = new Float32Array(n);
  paintLayers(b, hgt, src, w, h, { sizes: [short / 21, short / 38, short / 70].map((s) => s * o.stroke), length: 2.9, angle: ang, rand, colour, bristle: 0.42, alpha: 0.97, taper: 0.16, spacing: 0.9 + 0.32 * o.bare, tolerance: 120, dry: 0.45 * o.bare, ridge: 0.7 });
  const c = gauss(contours(t, w, h, { sigma: short / 170, amount: 14, sharp: 4, along: flow.angle, smooth: short / 40, floor: 0.12 }), w, h, short / 520); for (let i = 0; i < n; i++) if (c[i] > 0.02) { const warm = noise((i % w) / (short * 0.3), ((i / w) | 0) / (short * 0.3) + 5) > 0.62; over(b, i, warm ? [170, 24, 44] : [18, 32, 96], sstep(0.12, 0.5, c[i]) * 0.9 * o.contour); hgt[i] += c[i] * 0.3; }
  light(b, relief(gauss(hgt, w, h, 0.7), w, h, { depth: 1.1 }), 36);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
