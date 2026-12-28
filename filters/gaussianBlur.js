import { createImage, gaussianPlane } from './utils.js';

export const name = 'gaussianBlur';
export const description = 'Gaussian blur. `radius` is the standard deviation in pixels, the same as CSS blur(); `strength` below 1 mixes the sharp picture back in for a soft-focus glow.';
export const defaults = { radius: 6, strength: 1 };   // radius 0 = unchanged

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: s } = img, n = w * h;
  const out = createImage(w, h);
  if (!(o.radius > 0) || !(o.strength > 0)) { out.data.set(s); return out; }
  // Blur premultiplied colour, so transparent pixels (cutouts, shadows) do not bleed their hidden colour into the edges.
  const alpha = new Float32Array(n);
  for (let i = 0; i < n; i++) alpha[i] = s[i * 4 + 3];
  const blurredAlpha = gaussianPlane(alpha, w, h, o.radius), k = Math.min(1, o.strength);
  const outAlpha = new Float32Array(n);
  for (let i = 0; i < n; i++) { outAlpha[i] = alpha[i] + (blurredAlpha[i] - alpha[i]) * k; out.data[i * 4 + 3] = outAlpha[i]; }
  const plane = new Float32Array(n);
  for (let c = 0; c < 3; c++) {
    for (let i = 0; i < n; i++) plane[i] = s[i * 4 + c] * alpha[i];
    const blurred = gaussianPlane(plane, w, h, o.radius);
    for (let i = 0; i < n; i++) if (outAlpha[i] > 0) out.data[i * 4 + c] = (plane[i] + (blurred[i] - plane[i]) * k) / outAlpha[i];
  }
  return out;
}

export default { name, description, defaults, apply };
