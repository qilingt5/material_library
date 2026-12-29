import { clamp, makeNoise, fbm, parseColor } from '../utils.js';
import { kuwahara } from '../oilpaint.js';
import { flatten, fromBuf, toBuf, over, at3, lab, lumaAt, tone, retone, gauss, crackle, backdrop, stoneSurface, relief, light, sstep, lerp3, withLuma, inkCoverage } from '../artkit.js';

export const name = 'fresco';
export const description = 'Buon fresco on lime plaster, from Minoan and Roman wall painting to Giotto: earth and mineral pigments soaked into the wall, chalky highlights, hairline cracks and patches where the painted layer has fallen away.';
export const defaults = { fade: 0.4, damage: 0.4, cracks: 0.6, relief: 1, plaster: '#e6dac2', seed: 21 };

const MINERALS = ['#2c211d', '#6d2f22', '#a5452c', '#c98a3c', '#e3c37c', '#6f7f5a', '#3f6f78', '#5a7ea6', '#c9b9a2', '#f2ead6'];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, t = tone(img, { median: 0.52 }), lit = fromBuf(retone(img, t, 1.1), w, h), b = toBuf(kuwahara(lit, Math.max(2, Math.round(short / 170))));
  const pal = MINERALS.map((c) => { const p = parseColor(c); return [p, lab(...p)]; }), plaster = parseColor(o.plaster), noise = makeNoise(o.seed, 256), surf = stoneSurface(w, h, o.seed), wash = inkCoverage(w, h, o.seed + 2, 0.5);
  const keep = gauss(backdrop(img).ground, w, h, short / 20);   // spare the subject, lose the edges
  const crack = crackle(w, h, short / 9, { seed: o.seed, width: 1.1, broken: 0.6 - o.cracks * 0.25 }), hgt = new Float32Array(n);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, c = at3(b, i), L = lab(...c);
    // pull each colour towards the nearest mineral pigments, blending by distance so gradations stay soft
    let sum = 0; const m = [0, 0, 0];
    for (const [p, q] of pal) { const k = 1 / (30 + (L[0] - q[0]) ** 2 * 0.35 + (L[1] - q[1]) ** 2 + (L[2] - q[2]) ** 2) ** 1.6; sum += k; m[0] += p[0] * k; m[1] += p[1] * k; m[2] += p[2] * k; }
    let v = lerp3(c, withLuma(m.map((q) => q / sum), lumaAt(b, i)), 0.75);
    v = lerp3(v, plaster, clamp(o.fade * (0.35 + 0.9 * (1 - wash[i]) * 2) * 0.8, 0, 0.75));
    const loss = fbm(noise, x / (short * 0.2) + 3, y / (short * 0.2), 6), gone = sstep(0.69 - o.damage * 0.16, 0.7 - o.damage * 0.16, loss - 0.13 * (1 - keep[i]));
    v = lerp3(v, lerp3([196, 178, 146], [226, 212, 184], surf[i]), gone);
    b[i * 3] = v[0]; b[i * 3 + 1] = v[1]; b[i * 3 + 2] = v[2];
    if (crack[i] > 0) over(b, i, [92, 72, 54], crack[i] * 0.7);
    hgt[i] = surf[i] * 1.1 - gone * 0.9 - crack[i] * 0.5;
  }
  light(b, relief(gauss(hgt, w, h, 0.7), w, h, { depth: 2.2 * o.relief }), 42);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
