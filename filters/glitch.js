import { clamp, createImage, rng, parseColor } from './utils.js';

export const name = 'glitch';
export const description = 'Digital glitch as used in short-form video: RGB split, horizontal slice tearing, block displacement, VHS wobble, channel swaps, inverted bands, static and scanlines. Frame-driven and seeded, so it can be randomised and animated.';

/**
 * Every effect has its own 0..1 amount so they can be mixed freely; `intensity` scales all of them.
 * Set `frame` (0,1,2,...) per animation frame: the same (seed, frame) always gives the same picture.
 */
export const defaults = {
  seed: 1,
  frame: 0,             // animation frame number
  hold: 2,              // a glitch pattern is held for this many frames before changing (stutter); 1 = new every frame
  intensity: 1,         // master multiplier for every effect below (0 = untouched image)

  // --- timing: short bursts of glitch with calm in between ---
  burstChance: 1,       // probability 0..1 that a burst window is "on" (1 = always glitching)
  burstLength: 6,       // frames per burst window
  idle: 0,              // fraction of intensity kept while a window is "off" (0 = clean frames)

  // --- effects (amount 0..1; 0 disables) ---
  rgbSplit: 0.5,        // red/blue channels pulled apart
  rgbSplitMax: 0.025,   // max shift, as a fraction of image width, at amount 1
  rgbAngle: 0,          // split direction in degrees (0 = horizontal)
  rgbJitter: 0.5,       // random per-frame wobble of the split strength (0..1)
  slices: 0.6,          // horizontal tearing bands that slide sideways
  sliceCount: 10,       // bands at amount 1
  sliceShift: 0.12,     // max band shift as a fraction of width at amount 1
  blocks: 0.4,          // rectangular blocks copied from elsewhere (macro-block corruption)
  blockCount: 12,       // blocks at amount 1
  blockSize: 0.18,      // max block size as a fraction of the short side
  wobble: 0.25,         // VHS-style sinusoidal horizontal wave
  wobbleFreq: 14,       // wave cycles down the image
  channelSwap: 0.3,     // bands where colour channels are rotated (RGB -> GBR / BRG)
  invert: 0.12,         // bands/blocks of inverted colour
  posterBands: 0.0,     // bands crushed to few colour levels (compression look)
  noise: 0.25,          // coloured static
  scanlines: 0.2,       // dark scanline pattern
  scanlineGap: 3,       // pixels between scanlines
  flicker: 0.15,        // random brightness pops per frame
  tint: 0.0,            // colour wash toward `tintColor` during glitch frames
  tintColor: '#00ffd5',
};

const hash = (a, b) => (Math.imul(a | 0, 73856093) ^ Math.imul(b | 0, 19349663)) >>> 0;
const ri = (r, lo, hi) => lo + Math.floor(r() * (hi - lo + 1));

/** Is the glitch "on" for this frame? Returns the effective intensity multiplier (0..1). */
export function burstLevel(options = {}) {
  const o = { ...defaults, ...options };
  if (o.burstChance >= 1) return 1;
  const window = Math.floor(o.frame / Math.max(1, o.burstLength));
  const on = rng(hash(o.seed + 7919, window))() < o.burstChance;
  return on ? 1 : clamp(o.idle, 0, 1);
}

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h, data: src } = img;
  const level = clamp(o.intensity, 0, 4) * burstLevel(o);
  const out = createImage(w, h);
  out.data.set(src);
  if (level <= 0) return out;

  const r = rng(hash(o.seed, Math.floor(o.frame / Math.max(1, o.hold))));
  const amt = (v) => clamp(v * level, 0, 1);
  let cur = new Uint8ClampedArray(src);              // working buffer
  const px = (buf, x, y) => ((y * w + x) * 4);
  const wrapX = (x) => ((x % w) + w) % w;

  // 1) wobble + 2) slices: displace whole rows
  const rowShift = new Int32Array(h);
  if (o.wobble > 0) {
    const a = amt(o.wobble) * w * 0.02, ph = r() * Math.PI * 2;
    for (let y = 0; y < h; y++) rowShift[y] += Math.round(Math.sin((y / h) * Math.PI * 2 * o.wobbleFreq + ph) * a * (0.4 + 0.6 * Math.sin(y * 0.013 + ph)));
  }
  const bandInfo = [];                                // remember bands for the colour tricks
  const nSlices = Math.round(o.sliceCount * amt(o.slices));
  for (let i = 0; i < nSlices; i++) {
    const y0 = ri(r, 0, h - 1), hh = ri(r, 1, Math.max(2, Math.round(h * 0.06 * (0.3 + amt(o.slices)))));
    const dx = Math.round((r() * 2 - 1) * o.sliceShift * w * (0.4 + 0.6 * amt(o.slices)));
    for (let y = y0; y < Math.min(h, y0 + hh); y++) rowShift[y] += dx;
    bandInfo.push([y0, Math.min(h, y0 + hh)]);
  }
  if (o.wobble > 0 || nSlices) {
    const next = new Uint8ClampedArray(cur.length);
    for (let y = 0; y < h; y++) {
      const s = rowShift[y];
      for (let x = 0; x < w; x++) {
        const a = px(cur, wrapX(x - s), y), b = (y * w + x) * 4;
        next[b] = cur[a]; next[b + 1] = cur[a + 1]; next[b + 2] = cur[a + 2]; next[b + 3] = cur[a + 3];
      }
    }
    cur = next;
  }

  // 3) blocks copied from other places (optionally inverted / posterised)
  const nBlocks = Math.round(o.blockCount * amt(o.blocks));
  const short = Math.min(w, h);
  for (let i = 0; i < nBlocks; i++) {
    const bw = ri(r, 4, Math.max(5, Math.round(short * o.blockSize * (0.4 + 0.6 * amt(o.blocks))) * 2));
    const bh = ri(r, 3, Math.max(4, Math.round(short * o.blockSize * 0.5)));
    const x = ri(r, 0, Math.max(0, w - bw)), y = ri(r, 0, Math.max(0, h - bh));
    const sx = clamp(x + ri(r, -Math.round(w * 0.2), Math.round(w * 0.2)), 0, Math.max(0, w - bw));
    const sy = clamp(y + ri(r, -Math.round(h * 0.1), Math.round(h * 0.1)), 0, Math.max(0, h - bh));
    const inv = r() < o.invert * level * 2;
    for (let yy = 0; yy < bh && y + yy < h; yy++) for (let xx = 0; xx < bw && x + xx < w; xx++) {
      const a = px(cur, sx + xx, sy + yy), b = px(cur, x + xx, y + yy);
      for (let c = 0; c < 3; c++) cur[b + c] = inv ? 255 - cur[a + c] : cur[a + c];
    }
  }

  // 4) colour tricks inside bands: channel swap, inversion, posterise
  const bandOp = (prob, fn) => {
    const n = Math.round(6 * prob * level);
    for (let i = 0; i < n; i++) {
      const y0 = ri(r, 0, h - 1), y1 = Math.min(h, y0 + ri(r, 2, Math.max(3, Math.round(h * 0.08))));
      const x0 = r() < 0.5 ? 0 : ri(r, 0, w >> 1), x1 = r() < 0.5 ? w : ri(r, (w >> 1) + 1, w);
      for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) fn(px(cur, x, y));
    }
  };
  if (o.channelSwap > 0) {
    const mode = r() < 0.5;
    bandOp(o.channelSwap, (i) => { const R = cur[i], G = cur[i + 1], B = cur[i + 2]; if (mode) { cur[i] = G; cur[i + 1] = B; cur[i + 2] = R; } else { cur[i] = B; cur[i + 1] = R; cur[i + 2] = G; } });
  }
  if (o.invert > 0) bandOp(o.invert, (i) => { cur[i] = 255 - cur[i]; cur[i + 1] = 255 - cur[i + 1]; cur[i + 2] = 255 - cur[i + 2]; });
  if (o.posterBands > 0) bandOp(o.posterBands, (i) => { for (let c = 0; c < 3; c++) cur[i + c] = Math.round(cur[i + c] / 85) * 85; });

  // 5) RGB split: red and blue sampled at opposite offsets
  const split = o.rgbSplit > 0 ? amt(o.rgbSplit) * o.rgbSplitMax * w * (1 - o.rgbJitter * 0.7 * r()) : 0;
  const ang = (o.rgbAngle * Math.PI) / 180;
  const dx = Math.round(Math.cos(ang) * split), dy = Math.round(Math.sin(ang) * split);
  for (let y = 0; y < h; y++) {
    const yr = clamp(y - dy, 0, h - 1), yb = clamp(y + dy, 0, h - 1);
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      const ir = (yr * w + clamp(x - dx, 0, w - 1)) * 4, ib = (yb * w + clamp(x + dx, 0, w - 1)) * 4;
      out.data[i] = cur[ir]; out.data[i + 1] = cur[i + 1]; out.data[i + 2] = cur[ib + 2]; out.data[i + 3] = src[i + 3];
    }
  }

  // 6) finishing: tint, static noise, scanlines, flicker
  const tint = parseColor(o.tintColor), tintA = amt(o.tint) * 0.35;
  const flick = 1 + (r() < clamp(o.flicker * level * 3, 0, 1) ? (r() * 2 - 1) * 0.35 * amt(o.flicker * 3) : 0);
  const nz = amt(o.noise) * 90, sl = amt(o.scanlines), gap = Math.max(2, Math.round(o.scanlineGap));
  const nr = rng(hash(o.seed + 31, o.frame));        // noise changes every frame, even while a pattern is held
  for (let y = 0; y < h; y++) {
    const line = sl > 0 && y % gap === 0 ? 1 - sl * 0.6 : 1;
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4;
      for (let c = 0; c < 3; c++) {
        let v = out.data[i + c];
        if (tintA) v = v * (1 - tintA) + tint[c] * tintA;
        if (nz && nr() < 0.25) v += (nr() - 0.5) * nz;
        out.data[i + c] = clamp(v * line * flick);
      }
    }
  }
  return out;
}

/**
 * Builds a randomised option set from a seed — handy for "give me a different glitch each time".
 * `amount` (0..1) sets the overall wildness; `only` limits which effects may be used, e.g. ['rgbSplit','slices'].
 * Merge the result with your own options: apply(img, { ...randomize(42), frame })
 */
export function randomize(seed = 1, { amount = 0.6, only = null, base = {} } = {}) {
  const r = rng(hash(seed, 12345));
  const effects = ['rgbSplit', 'slices', 'blocks', 'wobble', 'channelSwap', 'invert', 'posterBands', 'noise', 'scanlines', 'flicker', 'tint'];
  const o = { seed, intensity: 0.5 + amount * 0.8 };
  for (const e of effects) {
    const allowed = !only || only.includes(e);
    const on = allowed && r() < 0.35 + amount * 0.5;
    o[e] = on ? clamp((0.15 + r() * 0.85) * (0.4 + amount), 0, 1) : 0;
  }
  o.tint = Math.min(o.tint, 0.5);
  o.rgbAngle = r() < 0.7 ? 0 : Math.round(r() * 360);
  o.sliceShift = 0.04 + r() * 0.2;
  o.wobbleFreq = 4 + Math.round(r() * 24);
  o.hold = ri(r, 1, 4);
  o.burstChance = clamp(0.35 + r() * 0.65, 0, 1);
  o.burstLength = ri(r, 3, 10);
  o.tintColor = ['#00ffd5', '#ff2bd6', '#ffe600', '#3b5bff'][ri(r, 0, 3)];
  return { ...o, ...base };
}

export default { name, description, defaults, apply, randomize, burstLevel };
