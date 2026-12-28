import { autoTone, createImage, luma, parseColor, rampColor } from './utils.js';

export const maps = {
  thermal: [[0, '#05010f'], [0.2, '#3b0a77'], [0.42, '#b5256b'], [0.62, '#f2662b'], [0.82, '#fdc527'], [1, '#fffbe0']],
  nightVision: [[0, '#020a03'], [0.45, '#0f6b24'], [0.8, '#57e05a'], [1, '#e0ffd6']],
  xray: [[0, '#f4fbff'], [0.35, '#9cc7dd'], [0.7, '#2b5570'], [1, '#04101a']],
  spectrum: [[0, '#2b1a7a'], [0.25, '#1f8fe0'], [0.5, '#35c46a'], [0.75, '#f5d935'], [1, '#d7262b']],
};

export const name = 'falseColor';
export const description = 'False colour: brightness becomes a scientific-looking colour scale (thermal camera, night vision, X-ray, or a blue-to-red spectrum). The colours show brightness, not real measurements.';
export const defaults = { map: 'thermal', strength: 1, autoTone: true };   // map: a key of `maps`, or your own [[0..1, '#rrggbb'], ...]

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const stops = Array.isArray(o.map) ? o.map : Object.hasOwn(maps, o.map) ? maps[o.map] : null;
  if (!stops) throw new Error(`Unknown falseColor map "${o.map}". Use ${Object.keys(maps).join(', ')}`);
  const ramp = stops.map(([p, c]) => [p, parseColor(c)]), lut = Array.from({ length: 256 }, (_, v) => rampColor(ramp, v / 255));
  const { width: w, height: h, data: s } = img, t = o.autoTone ? autoTone(img).data : s, out = createImage(w, h);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4, c = lut[Math.round(luma(t[j], t[j + 1], t[j + 2]))];
    for (let k = 0; k < 3; k++) out.data[j + k] = s[j + k] + (c[k] - s[j + k]) * o.strength;
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply, maps };
