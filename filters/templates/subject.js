// Gets any picture ready for a poster template: finds the subject, decides what kind of picture it is, and stages it on a canvas.
import { clamp, createImage, luma } from '../utils.js';
import { flatten, gauss, backdrop, percentile, samplePlane, sstep, components } from '../artkit.js';
import { matte } from '../cutout.js';
import { crop, limitSize, saliency } from '../layout.js';
import { drawShape } from '../shapes.js';

/**
 * Settings per kind of picture. The same screen cannot serve a two-colour icon and a street photograph, so each kind
 * sets how tones are prepared and how much is drawn as line.
 *   gamma mid-tone target, spread = how far tones are pulled apart, calm = smoothing before the screen (share of the short edge)
 */
export const subjectTypes = {
  flat: { label: 'Flat art: logos, icons, two-colour drawings', median: 0, spread: 0.45, calm: 0, options: { detail: 0.25, contour: 1, screen: 1, outline: 0.014, keyline: 0.004 } },
  illustration: { label: 'Illustrations and paintings with a clear outline', median: 0.56, spread: 0.3, calm: 0.0015, options: { detail: 0.8, contour: 1, screen: 0.95, outline: 0.014, keyline: 0.004 } },
  photo: { label: 'Photographs of one subject on a plain backdrop', median: 0.55, spread: 0.15, calm: 0.001, options: { detail: 1.1, contour: 0.8, screen: 1, outline: 0.013, keyline: 0.004 } },
  scene: { label: 'Busy photographs and paintings without a separable subject', median: 0.6, spread: 0.3, calm: 0.0025, options: { detail: 0.9, contour: 0.4, pitch: 1.35, screen: 0.95, outline: 0.014, keyline: 0.004 } },
};

const WORK = 720;

/**
 * { type, mask, width, height, box, touches, reasons, features } at working size. type can be forced with `as`.
 * A mask is only trusted when the backdrop covers most of the picture's border and the subject has a sensible size.
 */
export function analyzeSubject(img, { as = null } = {}) {
  if (as && !subjectTypes[as]) throw new Error(`Unknown subject type "${as}". Use ${Object.keys(subjectTypes).join(', ')}`);
  const small = limitSize(img, WORK), { width: w, height: h } = small, n = w * h, d = small.data;
  let clear = 0; for (let i = 0; i < n; i++) if (d[i * 4 + 3] < 128) clear++;
  const alpha = clear / n > 0.02, candidates = []; let f = features(small);
  if (alpha) { const m = new Float32Array(n); for (let i = 0; i < n; i++) m[i] = d[i * 4 + 3] / 255; candidates.push(['transparency', m]); }
  else {
    candidates.push(['plain backdrop', matte(small, { tolerance: f.colours < 0.12 ? 26 : 38, keepLargest: false, shrink: 0, feather: 0.6 }).alpha]);
    const g = backdrop(small).ground; candidates.push(['soft backdrop', g.map((v) => 1 - v)]);
  }
  let best = null;
  for (const [how, raw] of candidates) { const mask = tidy(raw, w, h), q = judge(mask, w, h); if (how === 'transparency' || q.ok) { best = { how, mask, q }; break; } }
  if (best) f = features(small, best.mask);     // judge the subject, not the wall behind it
  const type = as || (!best ? 'scene' : f.still > 0.6 && f.colours < 0.06 ? 'flat' : f.still > 0.2 && f.colours < 0.5 ? 'illustration' : 'photo');
  if (!best || type === 'scene') {
    // scans often show a sliver of frame or mount: leave the outer 3% out
    const m = Math.round(Math.min(w, h) * 0.03), inner = flatten(crop(small, { x: m, y: m, width: w - 2 * m, height: h - 2 * m }));
    return { type, source: inner, mask: null, width: inner.width, height: inner.height, box: null, focus: saliency(inner), how: 'no separable subject: the picture is cut into a shape', features: f };
  }
  return { type, source: small, mask: best.mask, width: w, height: h, box: best.q.box, touches: best.q.touches, how: best.how, features: f };
}

/** still: share of pixels with no visible change around them (drawn art has them, photographs have grain); colours: share outside the eight most used. */
function features(img, mask = null) {
  const { width: w, height: h, data: d } = img, seen = new Map(); let flat = 0, m = 0;
  for (let y = 2; y < h - 2; y += 2) for (let x = 2; x < w - 2; x += 2) {
    const j = (y * w + x) * 4; if (d[j + 3] < 128 || (mask && mask[y * w + x] < 0.9)) continue; m++;
    const key = (d[j] >> 4) << 8 | (d[j + 1] >> 4) << 4 | d[j + 2] >> 4; seen.set(key, (seen.get(key) || 0) + 1);
    let r = 0; for (const o of [8, -8, w * 8, -w * 8]) for (let c = 0; c < 3; c++) r = Math.max(r, Math.abs(d[j + c] - d[j + o + c])); if (r <= 3) flat++;
  }
  let top = 0; for (const v of [...seen.values()].sort((a, b) => b - a).slice(0, 8)) top += v;
  return { still: m ? flat / m : 0, colours: m ? 1 - top / m : 0 };
}

/** Removes specks and fills pinholes; keeps every piece that matters, so a logo made of several parts stays whole. */
function tidy(mask, w, h) {
  const bin = new Uint8Array(w * h); for (let i = 0; i < bin.length; i++) bin[i] = mask[i] >= 0.5 ? 1 : 0;
  const c = components(bin, w, h), out = Float32Array.from(mask), min = w * h * 0.0006;
  // a small separate piece at the picture's edge is a stand, a ruler or a neighbour, not the subject
  let main = 0; for (let i = 0; i < bin.length; i++) if (bin[i]) main = Math.max(main, c.areas[c.id[i]].size);
  const edge = new Set(); for (let x = 0; x < w; x++) { edge.add(c.id[x]); edge.add(c.id[(h - 1) * w + x]); } for (let y = 0; y < h; y++) { edge.add(c.id[y * w]); edge.add(c.id[y * w + w - 1]); }
  for (let i = 0; i < out.length; i++) { const k = c.id[i], size = c.areas[k].size; if (size < min) out[i] = bin[i] ? 0 : 1; else if (bin[i] && size < main * 0.25 && edge.has(k)) out[i] = 0; }
  return out;
}

function judge(mask, w, h) {
  let area = 0, x0 = w, x1 = -1, y0 = h, y1 = -1;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (mask[y * w + x] >= 0.5) { area++; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  const m = 3, side = (f, len) => { let k = 0; for (let i = 0; i < len; i++) if (mask[f(i)] >= 0.5) k++; return k / len; };
  const top = side((i) => m * w + i, w), left = side((i) => i * w + m, h), right = side((i) => i * w + w - 1 - m, h), bottom = side((i) => (h - 1 - m) * w + i, w), share = area / (w * h);
  return { ok: share > 0.03 && share < 0.86 && top < 0.35 && left < 0.45 && right < 0.45 && (left + right) < 0.7, box: { x: x0, y: y0, width: x1 - x0 + 1, height: y1 - y0 + 1 }, touches: { bottom: bottom > 0.05, top: top > 0.05, left: left > 0.05, right: right > 0.05 } };
}

/** Normalised tones of the subject only, so an empty backdrop cannot wash it out. */
function tonesOf(sub, preset) {
  const { source: { data: d }, mask, width: w, height: h } = sub, n = w * h, t = new Float32Array(n), inside = [];
  for (let i = 0, j = 0; i < n; i++, j += 4) { t[i] = (0.8 * luma(d[j], d[j + 1], d[j + 2]) + 0.2 * Math.max(d[j], d[j + 1], d[j + 2])) / 255; if (!mask || mask[i] > 0.5) inside.push(t[i]); }
  if (!inside.length) return t;
  const p = Float32Array.from(inside), lo = percentile(p, 0.015), hi = percentile(p, 0.985); if (hi - lo < 0.06) return t.fill(0.04);     // one flat colour: a silhouette, printed solid
  const range = Math.max(0.12, hi - lo), hist = new Float64Array(257);
  const mid = clamp((percentile(p, 0.5) - lo) / range, 0.05, 0.95), g = preset.median ? clamp(Math.log(preset.median) / Math.log(mid), 0.45, 1.7) : 1, curve = (v) => Math.pow(clamp((v - lo) / range, 0, 1), g);
  for (const v of inside) hist[Math.round(curve(v) * 255) + 1]++;
  for (let i = 1; i < 257; i++) hist[i] += hist[i - 1];
  // spread: part of the way to an equal share of every tone; keeps two close colours of a logo apart
  for (let i = 0; i < n; i++) { const v = curve(t[i]), k = Math.round(v * 255), rank = (hist[k] + hist[k + 1]) / 2 / inside.length; t[i] = v + (rank - v) * preset.spread; }
  // a busy picture has no cut-out subject, so everything far from where the eye goes is printed lighter
  if (!mask) { const f = sub.focus, r = Math.min(w, h); for (let i = 0; i < n; i++) { const d = Math.hypot(i % w - f.x * w, (i / w | 0) - f.y * h) / r; t[i] += (1 - t[i]) * 0.5 * sstep(0.28, 0.7, d); } }
  return t;
}

/** Shapes a busy picture is cut into. Sizes are shares of the short edge, around the canvas centre. */
export const WINDOWS = {
  slab: [{ type: 'beam', width: 0.6, from: -0.5, to: 0.5 }],
  disc: [{ type: 'disc', r: 0.4 }],
  tower: [{ type: 'beam', width: 0.6, from: -0.6, to: 0.6, turn: 90 }],
  block: [{ type: 'beam', width: 0.8, from: -0.4, to: 0.4 }],
};

/**
 * Places the subject on a canvas. place = { scale (share of the canvas the subject may fill), x, y (its centre, 0..1), flip, window }.
 * Returns { image, mask, tones } ready for the constructivism filter's `mask` and `tones` options.
 */
export function stage(sub, { width: W, height: H, place = {}, angle = 0 }) {
  const preset = subjectTypes[sub.type], { width: w, height: h } = sub, short = Math.min(W, H), src = tonesOf(sub, preset), p = { scale: 0.8, x: 0.5, y: 0.5, flip: false, window: 'slab', ...place };
  const mask = new Float32Array(W * H), tones = new Float32Array(W * H).fill(0.6); let k, ox, oy, clip = null;
  if (sub.mask) {
    const b = sub.box; k = Math.min(p.scale * W / b.width, p.scale * H / b.height); const bw = b.width * k, bh = b.height * k;
    // a subject cut off by the bottom of its own picture stands on the bottom of the canvas
    ox = p.x * W - bw / 2; oy = sub.touches.bottom ? H - bh + 2 : p.y * H - bh / 2;
    if (sub.touches.bottom && !sub.touches.top) oy = Math.max(oy, H * 0.02);
    if (bw <= W * 0.96) ox = clamp(ox, W * 0.02, W * 0.98 - bw);
  } else {
    // the window decides what is seen; the picture covers it, centred on where the eye goes
    clip = new Float32Array(W * H); const win = WINDOWS[p.window] || WINDOWS.slab, z = p.scale / 0.8;
    for (const s of win) drawShape(clip, W, H, Object.fromEntries(Object.entries(s).map(([a, v]) => [a, typeof v === 'number' && !['turn', 'rot'].includes(a) ? v * z : v])), { cx: p.x * W, cy: p.y * H, angle, open: 1 });
    let x0 = W, x1 = 0, y0 = H, y1 = 0; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (clip[y * W + x] > 0.01) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    k = Math.max((x1 - x0 + 1) / w, (y1 - y0 + 1) / h); const fx = p.flip ? 1 - sub.focus.x : sub.focus.x;
    ox = clamp((x0 + x1) / 2 - fx * w * k, x1 + 1 - w * k, x0); oy = clamp((y0 + y1) / 2 - sub.focus.y * h * k, y1 + 1 - h * k, y0);
  }
  const b = sub.box || { x: 0, y: 0, width: w, height: h };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let sx = (x + 0.5 - ox) / k; const sy = (y + 0.5 - oy) / k + b.y - 0.5; if (p.flip) sx = b.width - sx; sx += b.x - 0.5;
    if (sx < b.x - 1 || sy < b.y - 1 || sx > b.x + b.width || sy > b.y + b.height) continue;
    const i = y * W + x; tones[i] = samplePlane(src, w, h, sx, sy); mask[i] = clip ? clip[i] : samplePlane(sub.mask, w, h, sx, sy);
  }
  // enlarging a small mask makes its edge soft; pull it back to about one pixel
  const tight = clip ? mask : gauss(mask, W, H, Math.max(0.6, k * 0.7)).map((v) => sstep(0.5 - 0.32 / Math.max(1, k * 0.8), 0.5 + 0.32 / Math.max(1, k * 0.8), v));
  return { image: createImage(W, H), mask: tight, tones: preset.calm * short > 0.3 ? gauss(tones, W, H, preset.calm * short) : tones, short };
}
