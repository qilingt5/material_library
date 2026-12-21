// Layer compositing helpers: solid/gradient fills, blend modes, alpha-aware overlays.
import { clamp, createImage, cloneImage, parseColor, rampColor } from './utils.js';

export function solid(width, height, color = '#000000', alpha = 255) {
  const c = parseColor(color), img = createImage(width, height);
  for (let i = 0; i < width * height; i++) { img.data[i * 4] = c[0]; img.data[i * 4 + 1] = c[1]; img.data[i * 4 + 2] = c[2]; img.data[i * 4 + 3] = alpha; }
  return img;
}

/** Linear gradient. stops = [[0,'#000'],[1,'#fff']]; angle in degrees (0 = left->right, 90 = top->bottom). */
export function gradient(width, height, stops, angle = 90) {
  const st = stops.map(([p, c]) => [p, parseColor(c)]), a = (angle * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  const len = Math.abs(width * ca) + Math.abs(height * sa) || 1, img = createImage(width, height);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const t = ((x - width / 2) * ca + (y - height / 2) * sa) / len + 0.5, c = rampColor(st, clamp(t, 0, 1)), j = (y * width + x) * 4;
    img.data[j] = c[0]; img.data[j + 1] = c[1]; img.data[j + 2] = c[2]; img.data[j + 3] = 255;
  }
  return img;
}

const f = (v) => v / 255;
export const BLEND_MODES = {
  normal: (b, s) => s,
  multiply: (b, s) => b * s,
  screen: (b, s) => 1 - (1 - b) * (1 - s),
  overlay: (b, s) => (b < 0.5 ? 2 * b * s : 1 - 2 * (1 - b) * (1 - s)),
  softlight: (b, s) => (s < 0.5 ? b - (1 - 2 * s) * b * (1 - b) : b + (2 * s - 1) * ((b <= 0.25 ? ((16 * b - 12) * b + 4) * b : Math.sqrt(b)) - b)),
  hardlight: (b, s) => (s < 0.5 ? 2 * b * s : 1 - 2 * (1 - b) * (1 - s)),
  add: (b, s) => Math.min(1, b + s),
  darken: (b, s) => Math.min(b, s),
  lighten: (b, s) => Math.max(b, s),
  difference: (b, s) => Math.abs(b - s),
};

/**
 * Draws `src` onto `dst` at (x, y) and returns a new image (inputs untouched).
 * options: { x, y, mode: 'normal'|'multiply'|'screen'|'overlay'|..., opacity: 0..1, mask: Float32Array(src w*h, 0..1) }
 */
export function blend(dst, src, { x = 0, y = 0, mode = 'normal', opacity = 1, mask = null } = {}) {
  const out = cloneImage(dst), fn = BLEND_MODES[mode];
  if (!fn) throw new Error(`Unknown blend mode "${mode}". Use ${Object.keys(BLEND_MODES).join(', ')}`);
  x = Math.round(x); y = Math.round(y);
  for (let sy = 0; sy < src.height; sy++) {
    const dy = sy + y; if (dy < 0 || dy >= dst.height) continue;
    for (let sx = 0; sx < src.width; sx++) {
      const dx = sx + x; if (dx < 0 || dx >= dst.width) continue;
      const si = (sy * src.width + sx) * 4, di = (dy * dst.width + dx) * 4;
      const sa = (src.data[si + 3] / 255) * opacity * (mask ? mask[sy * src.width + sx] : 1);
      if (sa <= 0) continue;
      const da = dst.data[di + 3] / 255, oa = sa + da * (1 - sa);
      for (let c = 0; c < 3; c++) {
        const cb = f(dst.data[di + c]), cs = f(src.data[si + c]);
        const mixed = (1 - da) * cs + da * fn(cb, cs);                    // W3C compositing: blend only where the backdrop exists
        out.data[di + c] = clamp(((sa * mixed + (1 - sa) * da * cb) / (oa || 1)) * 255);
      }
      out.data[di + 3] = oa * 255;
    }
  }
  return out;
}

export const over = (dst, src, x = 0, y = 0, opacity = 1) => blend(dst, src, { x, y, opacity });

/** Flattens an image with transparency onto a colour or another image. */
export function fillBackground(img, bg = '#000000') {
  const base = typeof bg === 'string' || Array.isArray(bg) ? solid(img.width, img.height, bg) : bg;
  return blend(base, img);
}

/** Checkerboard, handy for previewing transparency. */
export function checker(width, height, size = 12, a = '#cfcfcf', b = '#ffffff') {
  const ca = parseColor(a), cb = parseColor(b), img = createImage(width, height);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) { const c = ((x / size) | 0) + ((y / size) | 0) & 1 ? ca : cb, j = (y * width + x) * 4; img.data[j] = c[0]; img.data[j + 1] = c[1]; img.data[j + 2] = c[2]; img.data[j + 3] = 255; }
  return img;
}
