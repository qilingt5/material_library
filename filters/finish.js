import { clamp, createImage, parseColor, blurPlane } from './utils.js';

export const name = 'finish';
export const description = 'Presentation finishing: rounded corners, a border, and a soft drop shadow. Output keeps transparency, so it can be laid over any background (the canvas grows to hold the shadow).';
export const defaults = { radius: 0.0, border: 0, borderColor: '#ffffff', shadow: 0, shadowBlur: 0.03, shadowOffsetX: 0, shadowOffsetY: 0.015, shadowColor: '#000000', shadowOpacity: 0.45 };
// sizes < 1 are fractions of the shorter side; >= 1 are pixels

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img, short = Math.min(w, h);
  const px = (v) => (v > 0 && v < 1 ? v * short : v);
  const rad = Math.min(px(o.radius), short / 2), bw = Math.round(px(o.border)), bc = parseColor(o.borderColor);
  // 1) card: image with border and rounded corner mask
  const card = createImage(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const j = (y * w + x) * 4;
    let a = 1;
    if (rad > 0) {
      const dx = Math.max(rad - x - 0.5, x + 0.5 - (w - rad), 0), dy = Math.max(rad - y - 0.5, y + 0.5 - (h - rad), 0);
      a = clamp(rad - Math.hypot(dx, dy) + 0.5, 0, 1);
    }
    const inBorder = bw > 0 && (x < bw || y < bw || x >= w - bw || y >= h - bw);
    for (let c = 0; c < 3; c++) card.data[j + c] = inBorder ? bc[c] : img.data[j + c];
    card.data[j + 3] = img.data[j + 3] * a;
  }
  if (!(o.shadow > 0)) return card;
  // 2) shadow from the card's alpha, on a larger canvas
  const blur = px(o.shadowBlur), ox = px(o.shadowOffsetX), oy = px(o.shadowOffsetY), pad = Math.ceil(blur * 2 + Math.max(Math.abs(ox), Math.abs(oy)));
  const W = w + pad * 2, H = h + pad * 2, sc = parseColor(o.shadowColor);
  const a0 = new Float32Array(W * H);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const X = x + pad + Math.round(ox), Y = y + pad + Math.round(oy);
    if (X >= 0 && Y >= 0 && X < W && Y < H) a0[Y * W + X] = card.data[(y * w + x) * 4 + 3] / 255;
  }
  const sa = blurPlane(a0, W, H, blur / 1.6);
  const out = createImage(W, H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const j = (y * W + x) * 4, sh = clamp(sa[y * W + x] * o.shadowOpacity * o.shadow, 0, 1);
    const cx = x - pad, cy = y - pad;
    let r = sc[0], g = sc[1], b = sc[2], a = sh;
    if (cx >= 0 && cy >= 0 && cx < w && cy < h) {
      const k = (cy * w + cx) * 4, ca = card.data[k + 3] / 255, oa = ca + a * (1 - ca);
      if (oa > 0) { r = (card.data[k] * ca + sc[0] * a * (1 - ca)) / oa; g = (card.data[k + 1] * ca + sc[1] * a * (1 - ca)) / oa; b = (card.data[k + 2] * ca + sc[2] * a * (1 - ca)) / oa; }
      a = oa;
    }
    out.data[j] = r; out.data[j + 1] = g; out.data[j + 2] = b; out.data[j + 3] = a * 255;
  }
  return out;
}

export default { name, description, defaults, apply };
