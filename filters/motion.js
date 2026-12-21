// Motion primitives for animation: easing, Ken Burns, parallax, looping effects and transitions.
// Every function is a pure "image in, image out" step driven by a time value t (0..1), so frames can be rendered in
// any order and always match. Loop effects return to their start at t=1 so sequences can repeat seamlessly.
import { clamp, createImage, rng, parseColor, luma, blurPlane } from './utils.js';
import { scale, fitCover } from './layout.js';
import { blend } from './compose.js';
import { apply as cutoutApply } from './cutout.js';
import { apply as glitchApply } from './glitch.js';

const sm = (t) => t * t * (3 - 2 * t);
export const ease = {
  linear: (t) => t,
  in: (t) => t * t,
  out: (t) => 1 - (1 - t) * (1 - t),
  inOut: (t) => t * t * t * (t * (t * 6 - 15) + 10),            // smootherstep: gentle start and stop
  inOutCubic: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  outBack: (t) => 1 + 2.70158 * Math.pow(t - 1, 3) + 1.70158 * Math.pow(t - 1, 2),
};
const E = (e) => (typeof e === 'function' ? e : ease[e] || ease.inOut);
const lerp = (a, b, t) => a + (b - a) * t;
const frac = (v) => v - Math.floor(v);

/** Bilinear crop+resample of an arbitrary window of `img` into width x height. */
function sampleWindow(img, x0, y0, cw, ch, width, height) {
  const out = createImage(width, height), W = img.width, H = img.height, s = img.data;
  for (let y = 0; y < height; y++) {
    const fy = clamp(y0 + ((y + 0.5) / height) * ch - 0.5, 0, H - 1), ya = Math.floor(fy), yb = Math.min(H - 1, ya + 1), ty = fy - ya;
    for (let x = 0; x < width; x++) {
      const fx = clamp(x0 + ((x + 0.5) / width) * cw - 0.5, 0, W - 1), xa = Math.floor(fx), xb = Math.min(W - 1, xa + 1), tx = fx - xa;
      const a = (ya * W + xa) * 4, b = (ya * W + xb) * 4, c = (yb * W + xa) * 4, d = (yb * W + xb) * 4, j = (y * width + x) * 4;
      for (let k = 0; k < 4; k++) out.data[j + k] = (s[a + k] * (1 - tx) + s[b + k] * tx) * (1 - ty) + (s[c + k] * (1 - tx) + s[d + k] * tx) * ty;
    }
  }
  return out;
}

/**
 * Slow pan/zoom across a picture. from/to = { x, y (0..1 window centre), zoom (>=1) }.
 * For smooth, alias-free motion pass a source at least as large as the output (the timeline does this for you).
 */
export function kenBurns(img, { t = 0, width = img.width, height = img.height, from = { x: 0.5, y: 0.5, zoom: 1 }, to = { x: 0.5, y: 0.5, zoom: 1.12 }, ease: e = 'inOut' } = {}) {
  const k = E(e)(clamp(t, 0, 1)), zoom = Math.max(1, lerp(from.zoom ?? 1, to.zoom ?? 1, k));
  let bw = img.width, bh = img.height;
  if (bw / bh > width / height) bw = bh * (width / height); else bh = bw * (height / width);
  const cw = bw / zoom, ch = bh / zoom;
  const cx = lerp(from.x ?? 0.5, to.x ?? 0.5, k) * img.width, cy = lerp(from.y ?? 0.5, to.y ?? 0.5, k) * img.height;
  return sampleWindow(img, clamp(cx - cw / 2, 0, img.width - cw), clamp(cy - ch / 2, 0, img.height - ch), cw, ch, width, height);
}

/**
 * Two-layer parallax from ONE photo: the subject is cut out and moves more than its blurred backdrop.
 * Returns { render(t) } — t in 0..1 loops seamlessly in 'orbit' mode.
 * options: { width, height, shift (fraction of width, 0.03), zoom (1.1), mode: 'orbit'|'sweep', depth: {fg:1, bg:0.25}, backdropDim, cutout: {...cutout options} }
 */
export function createParallax(img, { width = img.width, height = img.height, shift = 0.03, zoom = 1.12, mode = 'orbit', depth = { fg: 1, bg: 0.25 }, backdropDim = 0.15, cutout = {} } = {}) {
  const base = fitCover(img, Math.round(width * 1.25), Math.round(height * 1.25));
  const fg = cutoutApply(base, cutout);
  // Backdrop = the photo with the subject "removed": a blur weighted so that subject pixels contribute nothing,
  // which fills the hole from the surrounding backdrop (no ghost of the subject left behind the cutout).
  const sw = Math.max(8, Math.round(width / 8)), sh = Math.max(8, Math.round(height / 8));
  const sImg = scale(base, sw, sh), sFg = scale(fg, sw, sh), cnt = sw * sh;
  const wgt = new Float32Array(cnt), planes = [0, 1, 2].map(() => new Float32Array(cnt));
  for (let i = 0; i < cnt; i++) wgt[i] = 1 - clamp(sFg.data[i * 4 + 3] / 255 * 2.5, 0, 1);
  const dil = blurPlane(wgt, sw, sh, 1);                                                    // grow the hole a little to swallow the soft edge
  for (let i = 0; i < cnt; i++) { wgt[i] = dil[i] > 0.97 ? 1 : 0; for (let c = 0; c < 3; c++) planes[c][i] = sImg.data[i * 4 + c] * wgt[i]; }
  const radius = Math.max(2, Math.round(sw / 5)), bw = blurPlane(wgt, sw, sh, radius), bp = planes.map((p) => blurPlane(p, sw, sh, radius));
  const fill = createImage(sw, sh);
  for (let i = 0; i < cnt; i++) {
    const k = bw[i] > 1e-3 ? 1 / bw[i] : 0;
    for (let c = 0; c < 3; c++) fill.data[i * 4 + c] = k ? bp[c][i] * k : sImg.data[i * 4 + c];
    fill.data[i * 4 + 3] = 255;
  }
  const bgSrc = scale(fill, base.width, base.height);
  for (let i = 0; i < bgSrc.data.length; i += 4) { bgSrc.data[i] *= 1 - backdropDim; bgSrc.data[i + 1] *= 1 - backdropDim; bgSrc.data[i + 2] *= 1 - backdropDim; }
  return {
    render(t = 0) {
      const a = mode === 'orbit' ? Math.PI * 2 * t : (t - 0.5) * 2, ox = mode === 'orbit' ? Math.cos(a) : a, oy = mode === 'orbit' ? Math.sin(a) * 0.5 : 0;
      const pose = (d, z) => ({ x: 0.5 + ox * shift * d, y: 0.5 + oy * shift * d, zoom: z });
      const bg = kenBurns(bgSrc, { t: 0, width, height, from: pose(depth.bg, zoom), to: pose(depth.bg, zoom) });
      const f = kenBurns(fg, { t: 0, width, height, from: pose(depth.fg, zoom * 1.0), to: pose(depth.fg, zoom * 1.0) });
      return blend(bg, f);
    },
  };
}

// ---------- looping effects (t 0..1, seamless) ----------

/** Diagonal highlight that sweeps across once per loop (a "shine" over metal, glass or a logo reveal). */
export function lightSweep(img, { t = 0, angle = 25, width: bandW = 0.22, strength = 0.55, color = '#ffffff', softness = 0.6 } = {}) {
  const { width: w, height: h, data: s } = img, out = createImage(w, h), c = parseColor(color), a = (angle * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  const span = Math.abs(w * ca) + Math.abs(h * sa), centre = lerp(-bandW, 1 + bandW, clamp(t, 0, 1)), half = bandW / 2;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const p = ((x - w / 2) * ca + (y - h / 2) * sa) / span + 0.5, d = Math.abs(p - centre) / half;
    const k = d >= 1 ? 0 : Math.pow(1 - sm(clamp(d, 0, 1)), 1 + (1 - softness) * 2) * strength, j = (y * w + x) * 4;
    for (let q = 0; q < 3; q++) out.data[j + q] = clamp(s[j + q] + (c[q] - s[j + q]) * k * (0.35 + 0.65 * luma(s[j], s[j + 1], s[j + 2]) / 255));
    out.data[j + 3] = s[j + 3];
  }
  return out;
}

/** Gentle in-out zoom around the centre (a slow "breathing" loop). */
export function breathe(img, { t = 0, amount = 0.03, width = img.width, height = img.height } = {}) {
  const z = 1 + amount * (0.5 - 0.5 * Math.cos(Math.PI * 2 * t));
  return kenBurns(img, { t: 0, width, height, from: { zoom: z }, to: { zoom: z } });
}

/** Twinkling four-point sparkles placed (deterministically) on bright parts of the picture. */
export function sparkle(img, { t = 0, seed = 1, count = 24, size = 0.018, strength = 1, color = '#fff6d8', threshold = 150 } = {}) {
  const { width: w, height: h } = img, r = rng(seed), out = createImage(w, h); out.data.set(img.data);
  const col = parseColor(color), R = Math.max(2, Math.min(w, h) * size);
  const pts = []; let tries = 0;
  while (pts.length < count && tries++ < count * 40) {
    const x = Math.floor(r() * w), y = Math.floor(r() * h), j = (y * w + x) * 4;
    if (img.data[j + 3] > 128 && luma(img.data[j], img.data[j + 1], img.data[j + 2]) >= threshold) pts.push({ x, y, phase: r(), s: 0.5 + r() * 0.8 });
  }
  for (const p of pts) {
    const k = Math.pow(Math.max(0, Math.sin(Math.PI * 2 * (t + p.phase))), 6) * strength; if (k < 0.02) continue;
    const rad = R * p.s * (0.4 + 0.6 * k), reach = Math.ceil(rad * 4);
    for (let dy = -reach; dy <= reach; dy++) for (let dx = -reach; dx <= reach; dx++) {
      const x = p.x + dx, y = p.y + dy; if (x < 0 || y < 0 || x >= w || y >= h) continue;
      const ax = Math.abs(dx), ay = Math.abs(dy);
      const star = Math.exp(-(Math.min(ax, ay) * 1.6) / rad) * Math.exp(-Math.max(ax, ay) / (rad * 2.4)), glow = Math.exp(-(dx * dx + dy * dy) / (rad * rad * 0.8)) * 0.6;
      const v = clamp((star + glow) * k, 0, 1), j = (y * w + x) * 4;
      for (let q = 0; q < 3; q++) out.data[j + q] = clamp(out.data[j + q] + (col[q] - out.data[j + q]) * v + 40 * v);
    }
  }
  return out;
}

/** Floating dust/light particles that drift upward and loop (each particle travels exactly `cycles` screen heights per loop). */
export function dust(img, { t = 0, seed = 1, count = 70, size = 0.006, opacity = 0.55, color = '#ffe9b8', cycles = 1, sway = 0.02 } = {}) {
  const { width: w, height: h } = img, r = rng(seed), out = createImage(w, h); out.data.set(img.data);
  const col = parseColor(color), base = Math.max(1, Math.min(w, h) * size);
  for (let i = 0; i < count; i++) {
    const x0 = r(), y0 = r(), ph = r(), rad = base * (0.4 + r() * 1.4), sp = Math.max(1, Math.round(cycles * (0.5 + r()))), a = opacity * (0.3 + r() * 0.7);
    const px = (x0 + sway * Math.sin(Math.PI * 2 * (t + ph))) * w, py = frac(y0 - sp * t) * h;
    const reach = Math.ceil(rad * 2.5);
    for (let dy = -reach; dy <= reach; dy++) for (let dx = -reach; dx <= reach; dx++) {
      const x = Math.round(px) + dx, y = Math.round(py) + dy; if (x < 0 || y < 0 || x >= w || y >= h) continue;
      const v = Math.exp(-(dx * dx + dy * dy) / (rad * rad)) * a * (0.5 + 0.5 * Math.sin(Math.PI * 2 * (t * 2 + ph)));
      const j = (y * w + x) * 4; for (let q = 0; q < 3; q++) out.data[j + q] = clamp(out.data[j + q] + (col[q] - out.data[j + q]) * v);
    }
  }
  return out;
}

export const loopEffects = { lightSweep, breathe, sparkle, dust };
export function motionEffect(name, img, options = {}) {
  const f = loopEffects[name]; if (!f) throw new Error(`Unknown motion effect "${name}". Use ${Object.keys(loopEffects).join(', ')}`);
  return f(img, options);
}

// ---------- transitions ----------

function sortRows(img, lo, hi) {                                                    // sorts runs of pixels whose brightness is inside [lo,hi]
  const { width: w, height: h } = img, out = createImage(w, h); out.data.set(img.data);
  const L = (j) => luma(img.data[j], img.data[j + 1], img.data[j + 2]);
  for (let y = 0; y < h; y++) {
    let x = 0;
    while (x < w) {
      while (x < w && (L((y * w + x) * 4) < lo || L((y * w + x) * 4) > hi)) x++;
      const s = x; while (x < w && L((y * w + x) * 4) >= lo && L((y * w + x) * 4) <= hi) x++;
      if (x - s > 2) {
        const run = []; for (let i = s; i < x; i++) { const j = (y * w + i) * 4; run.push([L(j), img.data[j], img.data[j + 1], img.data[j + 2], img.data[j + 3]]); }
        run.sort((p, q) => p[0] - q[0]);
        run.forEach((p, i) => { const j = (y * w + s + i) * 4; out.data[j] = p[1]; out.data[j + 1] = p[2]; out.data[j + 2] = p[3]; out.data[j + 3] = p[4]; });
      }
    }
  }
  return out;
}

export const transitions = ['dissolve', 'wipe', 'slide', 'push', 'iris', 'blinds', 'pixelate', 'zoom', 'displace', 'glitch', 'pixelsort'];

/**
 * Blends picture `a` into picture `b` at progress t (0 = a, 1 = b).
 * options: { type, ease, angle (wipe), direction ('left'|'right'|'up'|'down' for slide/push), softness, seed, frame (for glitch), intensity }
 */
export function transition(a, b, t, { type = 'dissolve', ease: e = 'inOut', angle = 0, direction = 'left', softness = 0.15, seed = 1, frame = 0, intensity = 1, strips = 8, maxBlock = 0.06 } = {}) {
  const w = a.width, h = a.height, B = b.width === w && b.height === h ? b : scale(b, w, h);
  t = E(e)(clamp(t, 0, 1));
  const out = createImage(w, h), A = a.data, D = B.data;
  const mix = (j, k) => { for (let q = 0; q < 4; q++) out.data[j + q] = A[j + q] + (D[j + q] - A[j + q]) * k; };
  const sampleAt = (img, fx, fy, j) => {                                              // nearest sample (cheap) for warped transitions
    const x = clamp(Math.round(fx), 0, w - 1), y = clamp(Math.round(fy), 0, h - 1), k = (y * w + x) * 4;
    for (let q = 0; q < 4; q++) out.data[j + q] = img.data[k + q];
  };
  if (t <= 0) { out.data.set(A); return out; }
  if (t >= 1) { out.data.set(D); return out; }
  switch (type) {
    case 'dissolve':
      for (let i = 0; i < w * h; i++) mix(i * 4, t);
      break;
    case 'wipe': {
      const ra = (angle * Math.PI) / 180, ca = Math.cos(ra), sa = Math.sin(ra), span = Math.abs(w * ca) + Math.abs(h * sa), s2 = softness * 0.5;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const p = ((x - w / 2) * ca + (y - h / 2) * sa) / span + 0.5, edge = lerp(-s2, 1 + s2, t);
        mix((y * w + x) * 4, sm(clamp((edge - p) / Math.max(0.001, softness) + 0.5, 0, 1)));
      }
      break;
    }
    case 'slide': case 'push': {
      const dx = direction === 'left' ? -1 : direction === 'right' ? 1 : 0, dy = direction === 'up' ? -1 : direction === 'down' ? 1 : 0;
      const ox = -dx * w * (1 - t), oy = -dy * h * (1 - t);                            // where b sits (offscreen at t=0)
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const j = (y * w + x) * 4, bx = x - ox, by = y - oy;
        if (bx >= 0 && bx < w && by >= 0 && by < h) sampleAt(B, bx, by, j);
        else if (type === 'push') sampleAt(a, x + dx * w * t, y + dy * h * t, j);
        else sampleAt(a, x, y, j);
      }
      break;
    }
    case 'iris': {
      const r = lerp(0, Math.hypot(w, h) / 2, t), s2 = Math.max(1, Math.min(w, h) * softness * 0.5);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) mix((y * w + x) * 4, sm(clamp((r - Math.hypot(x - w / 2, y - h / 2)) / s2 + 0.5, 0, 1)));
      break;
    }
    case 'blinds': {                                                                  // strips open one after another across each slat
      const horiz = direction === 'up' || direction === 'down';
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const f2 = frac((horiz ? y / h : x / w) * strips);
        mix((y * w + x) * 4, clamp((t * 1.1 - f2 * 0.85) * 10, 0, 1));
      }
      break;
    }
    case 'pixelate': {
      const size = Math.max(1, Math.round(1 + Math.min(w, h) * maxBlock * Math.sin(Math.PI * t) * 3)), src = t < 0.5 ? a : B;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) sampleAt(src, Math.floor(x / size) * size + size / 2, Math.floor(y / size) * size + size / 2, (y * w + x) * 4);
      break;
    }
    case 'zoom': {
      const za = 1 + t * 0.6, zb = 1.5 - t * 0.5, k = sm(t);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const j = (y * w + x) * 4, cx = x - w / 2, cy = y - h / 2, pa = [(cx / za + w / 2), (cy / za + h / 2)], pb = [(cx / zb + w / 2), (cy / zb + h / 2)];
        const xa = clamp(Math.round(pa[0]), 0, w - 1), ya = clamp(Math.round(pa[1]), 0, h - 1), xb = clamp(Math.round(pb[0]), 0, w - 1), yb = clamp(Math.round(pb[1]), 0, h - 1), ia = (ya * w + xa) * 4, ib = (yb * w + xb) * 4;
        for (let q = 0; q < 4; q++) out.data[j + q] = A[ia + q] + (D[ib + q] - A[ia + q]) * k;
      }
      break;
    }
    case 'displace': {                                                                // each picture's brightness pushes the other's pixels sideways
      const amp = w * 0.12 * Math.sin(Math.PI * t) + 1;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const j = (y * w + x) * 4, la = luma(A[j], A[j + 1], A[j + 2]) / 255 - 0.5, lb = luma(D[j], D[j + 1], D[j + 2]) / 255 - 0.5;
        const xa = clamp(Math.round(x + lb * amp), 0, w - 1), xb = clamp(Math.round(x - la * amp), 0, w - 1), ia = (y * w + xa) * 4, ib = (y * w + xb) * 4;
        for (let q = 0; q < 4; q++) out.data[j + q] = A[ia + q] + (D[ib + q] - A[ia + q]) * sm(t);
      }
      break;
    }
    case 'glitch': {                                                                  // rows switch over at random times while a glitch burst peaks mid-transition
      const rows = Math.max(8, Math.round(h / 12)), rr = rng(seed * 977 + 13), th = Array.from({ length: rows }, () => rr() * 0.6 + 0.2);
      const merged = createImage(w, h);
      for (let y = 0; y < h; y++) { const band = Math.min(rows - 1, Math.floor((y / h) * rows)), src = t > th[band] ? D : A; merged.data.set(src.subarray(y * w * 4, (y + 1) * w * 4), y * w * 4); }
      return glitchApply(merged, { seed, frame, hold: 1, intensity: intensity * 2.2 * Math.sin(Math.PI * t), rgbSplit: 0.7, slices: 0.7, blocks: 0.5, noise: 0.3, scanlines: 0.25, wobble: 0.15, flicker: 0.2 });
    }
    case 'pixelsort': {                                                               // a is pixel-sorted into streaks, then b appears from its own streaks
      const sa = sortRows(a, lerp(255, 40, Math.min(1, t * 2)), 255), sb = sortRows(B, lerp(255, 40, Math.min(1, (1 - t) * 2)), 255), k = sm(clamp((t - 0.35) / 0.3, 0, 1));
      for (let i = 0; i < w * h * 4; i++) out.data[i] = sa.data[i] + (sb.data[i] - sa.data[i]) * k;
      break;
    }
    default: throw new Error(`Unknown transition "${type}". Use ${transitions.join(', ')}`);
  }
  return out;
}
