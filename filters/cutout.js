// Subject cutout for plain-backdrop photos (museum objects, studio shots): returns an RGBA image with soft alpha.
import { clamp, createImage, blurPlane } from './utils.js';
import { scale } from './layout.js';

export const name = 'cutout';
export const description = 'Removes a plain or gradient backdrop (typical of museum and studio photos) and returns the subject with a soft alpha edge. Flood-fills from the frame border, so backdrops that fade from light to dark still work.';
export const defaults = { tolerance: 38, step: 9, shrink: 1, feather: 1.2, keepLargest: true, key: null, maxSide: 640 };

/** Returns { alpha: Float32Array (0..1, image size), width, height }. */
export function matte(img, options = {}) {
  const o = { ...defaults, ...options };
  const k = Math.min(1, o.maxSide / Math.max(img.width, img.height));
  const sm = k < 1 ? scale(img, img.width * k, img.height * k) : img, w = sm.width, h = sm.height, d = sm.data;
  // 1) backdrop colour model from the border ring
  let mr = 0, mg = 0, mb = 0, n = 0;
  const ring = (x, y) => { const j = (y * w + x) * 4; mr += d[j]; mg += d[j + 1]; mb += d[j + 2]; n++; };
  for (let x = 0; x < w; x++) { ring(x, 0); ring(x, h - 1); }
  for (let y = 1; y < h - 1; y++) { ring(0, y); ring(w - 1, y); }
  const key = o.key ? o.key : [mr / n, mg / n, mb / n];
  const dist = (i, ref) => Math.hypot(d[i * 4] - ref[0], d[i * 4 + 1] - ref[1], d[i * 4 + 2] - ref[2]);
  // 2) flood from every border pixel through pixels that stay close to the backdrop (locally and globally)
  const bg = new Uint8Array(w * h), queue = new Int32Array(w * h); let qh = 0, qt = 0;
  const seed = (x, y) => { const i = y * w + x; if (!bg[i] && dist(i, key) < o.tolerance * 2.2) { bg[i] = 1; queue[qt++] = i; } };
  for (let x = 0; x < w; x++) { seed(x, 0); seed(x, h - 1); }
  for (let y = 0; y < h; y++) { seed(0, y); seed(w - 1, y); }
  while (qh < qt) {
    const i = queue[qh++], x = i % w, y = (i / w) | 0;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue;
      const j = ny * w + nx; if (bg[j]) continue;
      const dj = j * 4, di = i * 4, local = Math.hypot(d[dj] - d[di], d[dj + 1] - d[di + 1], d[dj + 2] - d[di + 2]);
      if ((local < o.step && dist(j, key) < o.tolerance * 2.2) || dist(j, key) < o.tolerance) { bg[j] = 1; queue[qt++] = j; }
    }
  }
  // 3) foreground = not background; optionally keep only the big connected pieces
  let fg = new Uint8Array(w * h); for (let i = 0; i < fg.length; i++) fg[i] = bg[i] ? 0 : 1;
  if (o.keepLargest) {
    const label = new Int32Array(w * h), sizes = [0]; let next = 1;
    for (let s = 0; s < fg.length; s++) {
      if (!fg[s] || label[s]) continue;
      let size = 0; qh = 0; qt = 0; queue[qt++] = s; label[s] = next;
      while (qh < qt) {
        const i = queue[qh++]; size++; const x = i % w, y = (i / w) | 0;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= w || ny >= h) continue; const j = ny * w + nx; if (fg[j] && !label[j]) { label[j] = next; queue[qt++] = j; } }
      }
      sizes.push(size); next++;
    }
    const biggest = Math.max(...sizes.slice(1), 1);
    for (let i = 0; i < fg.length; i++) if (fg[i] && sizes[label[i]] < biggest * 0.12) fg[i] = 0;
  }
  // 4) shrink away the halo, then feather into soft alpha
  let a = Float32Array.from(fg);
  for (let r = 0; r < Math.round(o.shrink * (k < 1 ? k * 2 : 1)); r++) {
    const e = new Float32Array(a);
    for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const i = y * w + x; if (a[i] && (!a[i - 1] || !a[i + 1] || !a[i - w] || !a[i + w])) e[i] = 0; }
    a = e;
  }
  a = blurPlane(a, w, h, Math.max(0, o.feather * (k < 1 ? k * 2 : 1)));
  // 5) back to full size
  let alpha = a;
  if (k < 1) {
    const big = createImage(img.width, img.height), tmp = createImage(w, h);
    for (let i = 0; i < w * h; i++) tmp.data[i * 4 + 3] = a[i] * 255;
    const up = scale(tmp, img.width, img.height); alpha = new Float32Array(img.width * img.height);
    for (let i = 0; i < alpha.length; i++) alpha[i] = up.data[i * 4 + 3] / 255;
    void big;
  }
  return { alpha, width: img.width, height: img.height };
}

export function apply(img, options = {}) {
  const { alpha } = matte(img, options), out = createImage(img.width, img.height);
  for (let i = 0; i < alpha.length; i++) { const j = i * 4; out.data[j] = img.data[j]; out.data[j + 1] = img.data[j + 1]; out.data[j + 2] = img.data[j + 2]; out.data[j + 3] = clamp(img.data[j + 3] * alpha[i]); }
  return out;
}

export default { name, description, defaults, apply, matte };
