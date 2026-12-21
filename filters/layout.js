// Fitting images to screens: scaling, saliency-aware cropping, text-safe zones and contrast checks.
import { clamp, createImage, toGray, blurPlane, sobel, splitChannels, parseColor, luma } from './utils.js';

/** High-quality resize: repeated 2x box averaging for big reductions, then bilinear. */
export function scale(img, width, height) {
  width = Math.max(1, Math.round(width)); height = Math.max(1, Math.round(height));
  let cur = img;
  while (cur.width >= width * 2 && cur.height >= height * 2) {
    const w2 = cur.width >> 1, h2 = cur.height >> 1, out = createImage(w2, h2);
    for (let y = 0; y < h2; y++) for (let x = 0; x < w2; x++) for (let c = 0; c < 4; c++) {
      const a = ((2 * y) * cur.width + 2 * x) * 4 + c, b = a + 4, d = a + cur.width * 4, e = d + 4;
      out.data[(y * w2 + x) * 4 + c] = (cur.data[a] + cur.data[b] + cur.data[d] + cur.data[e]) / 4;
    }
    cur = out;
  }
  if (cur.width === width && cur.height === height) return cur === img ? { width, height, data: new Uint8ClampedArray(img.data) } : cur;
  const out = createImage(width, height), sx = cur.width / width, sy = cur.height / height, W = cur.width, H = cur.height, s = cur.data;
  for (let y = 0; y < height; y++) {
    const fy = Math.min(H - 1, Math.max(0, (y + 0.5) * sy - 0.5)), y0 = Math.floor(fy), y1 = Math.min(H - 1, y0 + 1), ty = fy - y0;
    for (let x = 0; x < width; x++) {
      const fx = Math.min(W - 1, Math.max(0, (x + 0.5) * sx - 0.5)), x0 = Math.floor(fx), x1 = Math.min(W - 1, x0 + 1), tx = fx - x0;
      const a = (y0 * W + x0) * 4, b = (y0 * W + x1) * 4, c = (y1 * W + x0) * 4, d = (y1 * W + x1) * 4, j = (y * width + x) * 4;
      for (let k = 0; k < 4; k++) out.data[j + k] = (s[a + k] * (1 - tx) + s[b + k] * tx) * (1 - ty) + (s[c + k] * (1 - tx) + s[d + k] * tx) * ty;
    }
  }
  return out;
}

export function crop(img, { x, y, width, height }) {
  x = Math.round(x); y = Math.round(y); width = Math.round(width); height = Math.round(height);
  const out = createImage(width, height);
  for (let r = 0; r < height; r++) {
    const sy = clamp(y + r, 0, img.height - 1);
    for (let c = 0; c < width; c++) { const sx = clamp(x + c, 0, img.width - 1); out.data.set(img.data.subarray((sy * img.width + sx) * 4, (sy * img.width + sx) * 4 + 4), (r * width + c) * 4); }
  }
  return out;
}

/** Limits the long side (keeps aspect). */
export function limitSize(img, maxSide) {
  const k = maxSide / Math.max(img.width, img.height);
  return k >= 1 ? img : scale(img, img.width * k, img.height * k);
}

/**
 * Where the eye goes: returns { x, y } (0..1 centroid of the salient area), a coarse `map`, and its size.
 * Saliency = local detail + colour difference from the frame border (the backdrop) + a gentle centre prior.
 */
export function saliency(img) {
  const small = limitSize(img, 96), w = small.width, h = small.height;
  const gray = toGray(small), edge = sobel(blurPlane(gray, w, h, 1), w, h), ch = splitChannels(small);
  const bm = [0, 0, 0]; let n = 0;
  const add = (x, y) => { const i = y * w + x; bm[0] += ch[0][i]; bm[1] += ch[1][i]; bm[2] += ch[2][i]; n++; };
  for (let x = 0; x < w; x++) { add(x, 0); add(x, h - 1); }
  for (let y = 1; y < h - 1; y++) { add(0, y); add(w - 1, y); }
  const map = new Float32Array(w * h); let sum = 0, mx = 0, my = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, d = Math.hypot(ch[0][i] - bm[0] / n, ch[1][i] - bm[1] / n, ch[2][i] - bm[2] / n);
    const centre = Math.exp(-(((x / w - 0.5) ** 2) + ((y / h - 0.5) ** 2)) / 0.18);
    const v = Math.pow((0.5 * clamp(d / 120, 0, 1) + 0.5 * clamp(edge[i] / 250, 0, 1)) * (0.5 + 0.5 * centre), 2);
    map[i] = v; sum += v; mx += v * x; my += v * y;
  }
  return sum > 0 ? { x: mx / sum / w, y: my / sum / h, map, width: w, height: h } : { x: 0.5, y: 0.5, map, width: w, height: h };
}

/**
 * Crops to an aspect ratio (or exact width/height ratio) keeping the subject in frame.
 * options: { aspect | width+height, focus: {x,y} (0..1, default = saliency), subjectAt: {x,y} (where in the crop the focus should land, default centre) }
 * Returns { image, rect, focus }.
 */
export function smartCrop(img, { aspect, width, height, focus = null, subjectAt = { x: 0.5, y: 0.5 } } = {}) {
  const target = aspect || width / height, f = focus || saliency(img);
  let cw = img.width, ch = img.height;
  if (cw / ch > target) cw = ch * target; else ch = cw / target;
  const x = clamp(f.x * img.width - subjectAt.x * cw, 0, img.width - cw), y = clamp(f.y * img.height - subjectAt.y * ch, 0, img.height - ch);
  const rect = { x, y, width: cw, height: ch };
  return { image: crop(img, rect), rect, focus: { x: f.x, y: f.y } };
}

/** Cover-fit to exact pixels using a smart crop. Returns the image only. */
export function fitCover(img, width, height, options = {}) {
  const { image } = smartCrop(img, { width, height, ...options });
  return scale(image, width, height);
}

/** Contain-fit: whole picture inside width x height, padded with `fill` (a colour). */
export function fitContain(img, width, height, fill = '#000000') {
  const k = Math.min(width / img.width, height / img.height), s = scale(img, img.width * k, img.height * k), c = parseColor(fill), out = createImage(width, height);
  for (let i = 0; i < width * height; i++) { out.data[i * 4] = c[0]; out.data[i * 4 + 1] = c[1]; out.data[i * 4 + 2] = c[2]; out.data[i * 4 + 3] = 255; }
  const ox = Math.round((width - s.width) / 2), oy = Math.round((height - s.height) / 2);
  for (let y = 0; y < s.height; y++) out.data.set(s.data.subarray(y * s.width * 4, (y + 1) * s.width * 4), ((y + oy) * width + ox) * 4);
  return out;
}

// ---- contrast ----
const lin = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
export const relLuminance = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
/** WCAG contrast ratio between two colours (1..21). Body text needs 4.5, large text 3. */
export function contrastRatio(a, b) {
  const la = relLuminance(parseColor(a)), lb = relLuminance(parseColor(b)), hi = Math.max(la, lb), lo = Math.min(la, lb);
  return (hi + 0.05) / (lo + 0.05);
}

/** Worst-case background under text: the colour most similar to the text colour within the box (by luminance percentile). */
export function worstBackground(img, box, textColor, percentile = 0.92) {
  const tl = relLuminance(parseColor(textColor)), light = tl > 0.4, px = [];
  const x0 = Math.max(0, Math.round(box.x)), y0 = Math.max(0, Math.round(box.y)), x1 = Math.min(img.width, Math.round(box.x + box.width)), y1 = Math.min(img.height, Math.round(box.y + box.height));
  const step = Math.max(1, Math.floor(Math.sqrt(((x1 - x0) * (y1 - y0)) / 6000)));
  for (let y = y0; y < y1; y += step) for (let x = x0; x < x1; x += step) { const j = (y * img.width + x) * 4; px.push([img.data[j], img.data[j + 1], img.data[j + 2]]); }
  px.sort((a, b) => relLuminance(a) - relLuminance(b));
  return light ? px[Math.floor(px.length * percentile)] : px[Math.floor(px.length * (1 - percentile))];
}

function boxFor(side, w, h, coverage) {
  return side === 'left' ? { x: 0, y: 0, width: w * coverage, height: h } : side === 'right' ? { x: w * (1 - coverage), y: 0, width: w * coverage, height: h }
    : side === 'top' ? { x: 0, y: 0, width: w, height: h * coverage } : { x: 0, y: h * (1 - coverage), width: w, height: h * coverage };
}

/**
 * Prepares a side of the picture for overlaid text: a soft darkening/lightening gradient (and optional blur) over
 * `coverage` of the image. side 'auto' picks the horizontal side with less salient content.
 * Returns { image, box, side }.
 */
export function textSafe(img, { side = 'auto', coverage = 0.46, strength = 0.7, color = '#000000', blur = 0, feather = 0.6 } = {}) {
  const w = img.width, h = img.height;
  if (side === 'auto') {
    const s = saliency(img); let l = 0, r = 0;
    for (let y = 0; y < s.height; y++) for (let x = 0; x < s.width; x++) { const v = s.map[y * s.width + x]; if (x < s.width / 2) l += v; else r += v; }
    side = l <= r ? 'left' : 'right';
  }
  const col = parseColor(color), box = boxFor(side, w, h, coverage), out = createImage(w, h);
  let src = img;
  if (blur > 0) {
    const bl = splitChannels(img).map((p) => blurPlane(p, w, h, blur));
    src = createImage(w, h);
    for (let i = 0; i < w * h; i++) { src.data[i * 4] = bl[0][i]; src.data[i * 4 + 1] = bl[1][i]; src.data[i * 4 + 2] = bl[2][i]; src.data[i * 4 + 3] = img.data[i * 4 + 3]; }
  }
  const horiz = side === 'left' || side === 'right', len = horiz ? w * coverage : h * coverage;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const d = side === 'left' ? x : side === 'right' ? w - 1 - x : side === 'top' ? y : h - 1 - y;   // distance from the text edge
    const t = clamp(1 - d / (len * (1 + feather)), 0, 1), k = t * t * (3 - 2 * t), j = (y * w + x) * 4;
    const bk = blur > 0 ? clamp(1 - d / (len * 0.9), 0, 1) : 0;
    for (let c = 0; c < 3; c++) {
      const base = img.data[j + c] + (src.data[j + c] - img.data[j + c]) * bk;
      out.data[j + c] = base + (col[c] - base) * k * strength;
    }
    out.data[j + 3] = img.data[j + 3];
  }
  return { image: out, box, side };
}

/**
 * Darkens (for light text) or lightens (for dark text) a box until text of `textColor` reaches the contrast ratio.
 * Returns { image, ratio, passes, applied } — `ratio` is the achieved worst-case contrast.
 */
export function ensureContrast(img, box, textColor, ratio = 4.5) {
  const light = relLuminance(parseColor(textColor)) > 0.4, tint = light ? [0, 0, 0] : [255, 255, 255];
  const soft = Math.max(8, 0.3 * Math.max(box.width, box.height));                        // feather the tint beyond the box so no seam shows
  const wmap = new Float32Array(img.width * img.height);
  for (let y = 0; y < img.height; y++) for (let x = 0; x < img.width; x++) {
    const dx = Math.max(box.x - x, 0, x - (box.x + box.width)), dy = Math.max(box.y - y, 0, y - (box.y + box.height)), d = Math.hypot(dx, dy);
    const t = clamp(1 - d / soft, 0, 1); wmap[y * img.width + x] = t * t * (3 - 2 * t);
  }
  let cur = img, applied = 0, got = contrastRatio(textColor, worstBackground(cur, box, textColor));
  for (let step = 0; step < 12 && got < ratio; step++) {
    applied = Math.min(0.92, applied + 0.08);
    cur = createImage(img.width, img.height);
    for (let i = 0; i < img.width * img.height; i++) { const j = i * 4, k = applied * wmap[i]; for (let c = 0; c < 3; c++) cur.data[j + c] = img.data[j + c] + (tint[c] - img.data[j + c]) * k; cur.data[j + 3] = img.data[j + 3]; }
    got = contrastRatio(textColor, worstBackground(cur, box, textColor));
  }
  return { image: cur, ratio: got, passes: got >= ratio, applied };
}

/**
 * Fits the whole picture inside width x height and continues the photo's own edge colours outward (fading darker), so tall photos keep the whole subject visible on a wide screen.
 * options: { align: 'left'|'center'|'right' (where the picture sits), dim (0..1 fade toward dark at the far edge), smooth (px) }
 * Returns { image, rect } (rect = where the sharp picture landed).
 */
export function fitExtend(img, width, height, { align = 'center', dim = 0.4, smooth = 0 } = {}) {
  const k = height / img.height, fw = Math.round(img.width * k), fg = scale(img, fw, height);
  const x0 = align === 'left' ? 0 : align === 'right' ? width - fw : Math.round((width - fw) / 2);
  const n = Math.max(2, Math.round(fw * 0.01)), r = smooth || Math.max(2, height / 40);
  const edgeColumn = (fromLeft) => {                                                   // average colour of the picture's outer columns, smoothed vertically
    const planes = [0, 1, 2].map(() => new Float32Array(height));
    for (let y = 0; y < height; y++) for (let c = 0; c < 3; c++) { let s = 0; for (let i = 0; i < n; i++) s += fg.data[(y * fw + (fromLeft ? i : fw - 1 - i)) * 4 + c]; planes[c][y] = s / n; }
    return planes.map((p) => blurPlane(p, 1, height, r));
  };
  const L = edgeColumn(true), R = edgeColumn(false), out = createImage(width, height);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const j = (y * width + x) * 4, fx = x - x0;
    let rgb;
    if (fx >= 0 && fx < fw) rgb = [fg.data[(y * fw + fx) * 4], fg.data[(y * fw + fx) * 4 + 1], fg.data[(y * fw + fx) * 4 + 2]];
    else {
      const left = fx < 0, dist = left ? -fx / Math.max(1, x0) : (fx - fw + 1) / Math.max(1, width - x0 - fw), e = left ? L : R, f = 1 - dim * Math.min(1, dist);
      rgb = [e[0][y] * f, e[1][y] * f, e[2][y] * f];
    }
    out.data[j] = rgb[0]; out.data[j + 1] = rgb[1]; out.data[j + 2] = rgb[2]; out.data[j + 3] = 255;
  }
  return { image: out, rect: { x: x0, y: 0, width: fw, height } };
}

/**
 * One call for a login/title screen: fit the subject opposite the text, add a text-safe gradient and guarantee
 * text contrast. fit: 'cover' crops (best for wide images), 'extend' keeps the whole picture and blur-extends the
 * sides (best for tall images), 'auto' chooses by aspect ratio.
 * Returns { image, box (where to put text), side, fit, subject: {x,y}, contrast: {ratio, passes} }.
 */
export function loginLayout(img, { width = 1920, height = 1080, side = 'auto', fit = 'auto', textColor = '#ffffff', ratio = 4.5, coverage = 0.46, strength = 0.72, blur = 0, subjectAt = 0.7 } = {}) {
  const sal = saliency(img);
  if (side === 'auto') side = sal.x >= 0.5 ? 'left' : 'right';                              // text goes opposite the subject
  if (fit === 'auto') fit = img.width / img.height < (width / height) * 0.75 ? 'extend' : 'cover';
  let fitted, subject;
  if (fit === 'extend') {
    const e = fitExtend(img, width, height, { align: side === 'left' ? 'right' : side === 'right' ? 'left' : 'center' });
    fitted = e.image; subject = { x: (e.rect.x + sal.x * e.rect.width) / width, y: sal.y };
  } else {
    const at = side === 'left' ? { x: subjectAt, y: 0.5 } : side === 'right' ? { x: 1 - subjectAt, y: 0.5 } : { x: 0.5, y: 0.5 };
    const c = smartCrop(img, { width, height, focus: sal, subjectAt: at });
    fitted = scale(c.image, width, height); subject = c.focus;
  }
  const light = relLuminance(parseColor(textColor)) > 0.4;
  const ts = textSafe(fitted, { side, coverage, strength, blur, color: light ? '#000000' : '#ffffff' });
  const ec = ensureContrast(ts.image, ts.box, textColor, ratio);
  return { image: ec.image, box: ts.box, side, fit, subject, contrast: { ratio: Math.round(ec.ratio * 100) / 100, passes: ec.passes } };
}

void luma;
