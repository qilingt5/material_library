import { clamp, createImage, toGray, blurPlane, makeNoise, fbm, parseColor } from './utils.js';

export const name = 'engraving';
export const description = 'Copperplate engraving: tone drawn as parallel lines of varying thickness, with a cross-hatched second layer in the shadows. Looks like the 18th/19th-century prints in the reception set.';
export const defaults = { spacing: 0, angle: 38, crossAngle: -35, crosshatch: 0.55, thickness: 1.0, curve: 0.5, contrast: 1.2, ink: '#1d1a16', paper: '#f2ead8', seed: 6 };

const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const short = Math.min(w, h), sp = o.spacing || Math.max(3, short / 110);
  const ink = parseColor(o.ink), paper = parseColor(o.paper), noise = makeNoise(o.seed, 256);
  // tone = mix of luminance and brightest channel, so saturated subjects (a red rose) don't read as black
  const lum = toGray(img), tone = new Float32Array(w * h);
  for (let i = 0; i < tone.length; i++) { const j = i * 4; tone[i] = 0.4 * lum[i] + 0.6 * Math.max(img.data[j], img.data[j + 1], img.data[j + 2]); }
  // stretch the tone plane between its 2nd and 98th percentile so any exposure gives a full range of line weights
  const sorted = Float32Array.from(tone).sort(), lo = sorted[Math.floor(sorted.length * 0.02)], hi = sorted[Math.floor(sorted.length * 0.98)];
  for (let i = 0; i < tone.length; i++) tone[i] = clamp((tone[i] - lo) / Math.max(30, hi - lo), 0, 1) * 255;
  const g = blurPlane(tone, w, h, Math.max(1, sp * 0.6));
  const out = createImage(w, h);
  const a1 = (o.angle * Math.PI) / 180, a2 = (o.crossAngle * Math.PI) / 180;
  const c1 = Math.cos(a1), s1 = Math.sin(a1), c2 = Math.cos(a2), s2 = Math.sin(a2);
  const line = (u, dark) => {
    const f = u / sp - Math.floor(u / sp);            // 0..1 across the line pitch
    const d = Math.abs(f - 0.5) * sp;                 // distance from line centre in px
    const half = clamp(dark, 0, 1) * 0.56 * sp * o.thickness;
    return clamp(half - d + 0.5, 0, 1);
  };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dark = clamp((1 - g[y * w + x] / 255 - 0.5) * o.contrast + 0.5, 0, 1);
    // slow noise bends the lines the way an engraver's burin follows form
    const bend = (fbm(noise, x / (short * 0.15), y / (short * 0.15), 3) - 0.5) * o.curve * sp * 5;
    let ink1 = line(x * c1 + y * s1 + bend, dark);
    const hatch = o.crosshatch > 0 ? sstep(0.45, 0.85, dark) * o.crosshatch : 0;
    const ink2 = hatch > 0 ? line(x * c2 + y * s2 + bend, (dark - 0.35) * 1.4) * hatch : 0;
    const a = 1 - (1 - ink1) * (1 - ink2);
    const j = (y * w + x) * 4;
    for (let c = 0; c < 3; c++) out.data[j + c] = paper[c] + (ink[c] - paper[c]) * a;
    out.data[j + 3] = 255;
  }
  return out;
}

export default { name, description, defaults, apply };
