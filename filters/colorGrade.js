import { clamp, createImage, luma, parseColor } from './utils.js';

// shadows/highlights are tints pushed into the dark/light tones; gamma > 1 brightens midtones; fade lifts the blacks.
export const styles = {
  tealOrange:   { shadows: '#0b6e7f', highlights: '#ffab5e', toning: 0.5, contrast: 1.12, saturation: 1.1, gamma: 1, fade: 0 },
  goldenHour:   { shadows: '#6b3410', highlights: '#ffbe4d', toning: 0.6, contrast: 1.05, saturation: 1.15, gamma: 1.12, fade: 0.02 },
  moonlight:    { shadows: '#0a2472', highlights: '#8fb8ff', toning: 0.75, contrast: 1.1, saturation: 0.45, gamma: 0.72, fade: 0 },
  vintageFilm:  { shadows: '#1f5a52', highlights: '#ffdd94', toning: 0.45, contrast: 0.92, saturation: 0.75, gamma: 1.05, fade: 0.14 },
  bleachBypass: { shadows: '#808080', highlights: '#808080', toning: 0, contrast: 1.4, saturation: 0.4, gamma: 1, fade: 0 },
  crossProcess: { shadows: '#122b8f', highlights: '#e4f25a', toning: 0.6, contrast: 1.25, saturation: 1.3, gamma: 1.05, fade: 0 },
  pastel:       { shadows: '#8a78b8', highlights: '#ffd9e6', toning: 0.5, contrast: 0.8, saturation: 0.8, gamma: 1.3, fade: 0.2 },
};

export const name = 'colorGrade';
export const description = 'Film-style colour grade with split toning (separate tints for shadows and highlights): teal-orange, golden hour, moonlight, vintage film, bleach bypass, cross-process or pastel.';
export const defaults = {
  style: 'tealOrange',                             // a key of `styles`
  strength: 1,                                     // 0..1 mix with the original
  shadows: null, highlights: null, toning: null,   // null = take the value from the style; set any of them to override it
  contrast: null, saturation: null, gamma: null, fade: null,
};

/** A tint's colour cast on its own: the colour minus its luminance, so toning shifts hue but not brightness. */
const cast = (color) => { const c = parseColor(color), l = luma(...c); return c.map((v) => v - l); };

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  if (!Object.hasOwn(styles, o.style)) throw new Error(`Unknown colorGrade style "${o.style}". Use ${Object.keys(styles).join(', ')}`);
  const g = { ...styles[o.style] };
  for (const k of Object.keys(g)) if (o[k] != null) g[k] = o[k];
  const lo = cast(g.shadows), hi = cast(g.highlights);
  const tone = new Float32Array(256), ig = 1 / Math.max(0.01, g.gamma);
  for (let v = 0; v < 256; v++) tone[v] = (Math.pow(v / 255, ig) * 255 - 128) * g.contrast + 128;
  const { width: w, height: h, data: s } = img, out = createImage(w, h);
  for (let i = 0; i < w * h; i++) {
    const j = i * 4, r = tone[s[j]], gr = tone[s[j + 1]], b = tone[s[j + 2]], l = luma(r, gr, b);
    const t = clamp(l / 255, 0, 1), ws = (1 - t) * g.toning, wh = t * g.toning;
    for (let c = 0; c < 3; c++) {
      const v = c === 0 ? r : c === 1 ? gr : b;
      let x = clamp(l + (v - l) * g.saturation + lo[c] * ws + hi[c] * wh);
      x = x * (1 - g.fade) + 255 * g.fade * 0.6;                                      // blacks rise, whites soften slightly
      out.data[j + c] = s[j + c] + (x - s[j + c]) * o.strength;
    }
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

export default { name, description, defaults, apply, styles };
