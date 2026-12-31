// Artistic text styles. Each one paints onto a transparent layer using the letter shapes (`mask`) and, when it
// needs outlines or bevels, the signed distance to their edges (`dist()`, negative inside). Sizes are in em
// (fractions of the type size) so a style looks the same at any resolution. Everything is deterministic per seed.
import { clamp, makeNoise, fbm, rampColor, parseColor, rng } from '../utils.js';
import { gauss, hash, sstep } from '../artkit.js';
import { signedDistance } from './raster.js';
import { fitCover } from '../layout.js';

/** A transparent float canvas (premultiplied) with plane helpers. */
export function makeSurface(w, h, mask) {
  const n = w * h, rgb = new Float32Array(n * 3), alpha = new Float32Array(n);
  let field = null;
  const each = (fn) => { const p = new Float32Array(n); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) p[y * w + x] = fn(x, y, y * w + x); return p; };
  const s = {
    w, h, mask, each,
    dist: () => (field ||= signedDistance(mask, w, h)),
    /** Letters grown (r > 0) or shrunk (r < 0) by r pixels, anti-aliased. */
    grow(r) { const d = s.dist(); return each((x, y, i) => clamp(0.5 - (d[i] - r), 0, 1)); },
    /** The band between two distances from the edge. */
    band(from, to) { const d = s.dist(); return each((x, y, i) => clamp(Math.min(d[i] - from, to - d[i]) + 0.5, 0, 1)); },
    /** A plane moved by (dx, dy), bilinear. */
    move(p, dx, dy) {
      const ix = Math.floor(dx), iy = Math.floor(dy), fx = dx - ix, fy = dy - iy;
      const get = (x, y) => (x < 0 || y < 0 || x >= w || y >= h ? 0 : p[y * w + x]);
      return each((x, y) => { const a = x - ix, b = y - iy; return (get(a, b) * (1 - fx) + get(a - 1, b) * fx) * (1 - fy) + (get(a, b - 1) * (1 - fx) + get(a - 1, b - 1) * fx) * fy; });
    },
    blur: (p, sigma) => gauss(p, w, h, sigma),
    /**
     * Paints where `plane` is set. colour: '#rrggbb' | [r,g,b] | (x, y, i) => [r,g,b].
     * mode 'normal' covers, 'screen' adds light, 'multiply' darkens like a second ink.
     */
    paint(plane, colour, opacity = 1, mode = 'normal') {
      const fixed = typeof colour === 'function' ? null : parseColor(colour);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        const i = y * w + x, a = clamp(plane[i] * opacity, 0, 1);
        if (a <= 0) continue;
        let c = fixed || colour(x, y, i);
        const under = alpha[i], j = i * 3;
        if (mode !== 'normal' && under > 0) c = c.map((v, k) => { const b = rgb[j + k] / under; const m = mode === 'screen' ? 255 - ((255 - b) * (255 - v)) / 255 : (b * v) / 255; return v + (m - v) * under; });
        for (let k = 0; k < 3; k++) rgb[j + k] = c[k] * a + rgb[j + k] * (1 - a);
        alpha[i] = a + under * (1 - a);
      }
    },
    /** Rubs paint off where `plane` is set, leaving the layer see-through there. */
    erase(plane, opacity = 1) {
      for (let i = 0; i < n; i++) { const k = 1 - clamp(plane[i] * opacity, 0, 1); if (k < 1) { alpha[i] *= k; rgb[i * 3] *= k; rgb[i * 3 + 1] *= k; rgb[i * 3 + 2] *= k; } }
    },
    /** Straight-alpha RGBA image. */
    image() {
      const data = new Uint8ClampedArray(n * 4);
      for (let i = 0; i < n; i++) { const a = alpha[i]; if (a > 0) { data[i * 4] = rgb[i * 3] / a; data[i * 4 + 1] = rgb[i * 3 + 1] / a; data[i * 4 + 2] = rgb[i * 3 + 2] / a; data[i * 4 + 3] = a * 255; } }
      return { width: w, height: h, data };
    },
  };
  return s;
}

const shade = (c, k) => { const v = parseColor(c); return k < 0 ? v.map((x) => x * (1 + k)) : v.map((x) => x + (255 - x) * k); };
/** Colour ramp running down the lettering. */
const down = (ctx, colours) => { const stops = colours.map((c, i) => [i / Math.max(1, colours.length - 1), parseColor(c)]), { y0, y1 } = ctx.bounds; return (x, y) => rampColor(stops, clamp((y - y0) / Math.max(1, y1 - y0), 0, 1)); };
const union = (a, b) => { const out = new Float32Array(a.length); for (let i = 0; i < a.length; i++) out[i] = a[i] > b[i] ? a[i] : b[i]; return out; };
/** The shape smeared from itself to `length` pixels along (ux, uy). */
function sweep(s, plane, length, ux, uy) {
  let out = plane;
  for (let done = 0, step = 1; done < length; step *= 2) { const d = Math.min(step, length - done); out = union(out, s.move(out, ux * d, uy * d)); done += d; }
  return out;
}
/** Light falling on a rounded edge: -1 (turned away) .. 1 (facing the lamp at the upper left). */
function bevel(s, width) {
  const d = s.dist(), { w, h } = s, height = s.blur(s.each((x, y, i) => Math.sqrt(clamp(-d[i] / width, 0, 1))), Math.max(0.6, width * 0.18));
  return s.each((x, y, i) => {
    const gx = (height[y * w + Math.min(w - 1, x + 1)] - height[y * w + Math.max(0, x - 1)]) * width * 0.5, gy = (height[Math.min(h - 1, y + 1) * w + x] - height[Math.max(0, y - 1) * w + x]) * width * 0.5;
    return clamp((gx * 0.6 + gy * 0.8) / Math.hypot(gx, gy, 1) * 1.6, -1, 1);
  });
}

/**
 * name -> { description, font (bundled font id), alternates, pad (em around the letters), colors, background,
 *           vertical, arrange(text), paint(ctx) }
 * ctx = { s: surface, em, colors, seed, bounds: {x0,y0,x1,y1}, picture }
 */
export const styles = {
  plain: {
    description: 'Flat single-colour lettering, the clean base for overlays.', font: 'playfair-black', pad: 0.12, colors: ['#17151a'],
    paint({ s, colors }) { s.paint(s.mask, colors[0]); },
  },
  gradient: {
    description: 'A smooth colour gradient running down the letters.', font: 'abril', pad: 0.12, colors: ['#ff9a3c', '#e0245e', '#5b2a86'],
    paint(ctx) { ctx.s.paint(ctx.s.mask, down(ctx, ctx.colors)); },
  },
  outline: {
    description: 'Filled letters ringed by two concentric outlines.', font: 'bebas', pad: 0.2, colors: ['#f6efe2', '#c8362e', '#1d2a44'],
    paint({ s, em, colors: [face, inner, outer] }) { s.paint(s.grow(em * 0.085), outer); s.paint(s.grow(em * 0.048), face); s.paint(s.grow(em * 0.026), inner); s.paint(s.mask, face); },
  },
  shadow: {
    description: 'Flat long shadow cast at 45 degrees, in the manner of modern poster icons.', font: 'bebas', pad: 0.5, colors: ['#fdf6e3', '#b4432f'],
    paint({ s, em, colors: [face, dark] }) { const k = Math.SQRT1_2; s.paint(sweep(s, s.mask, em * 0.45, k, k), dark); s.paint(s.mask, face); },
  },
  extrude: {
    description: 'Solid three-dimensional block letters with shaded sides, from shop signs and circus bills.', font: 'abril', pad: 0.3, colors: ['#ffd23f', '#d1495b', '#1b1b3a'],
    paint({ s, em, colors: [face, side, edge] }) {
      const depth = Math.max(2, Math.round(em * 0.14)), k = Math.SQRT1_2;
      s.paint(sweep(s, s.grow(em * 0.022), depth * 1.41, k, k), edge);
      for (let d = depth; d > 0; d--) s.paint(s.move(s.mask, d, d), shade(side, -0.55 * (d / depth)));
      s.paint(s.grow(em * 0.016), edge); s.paint(s.mask, face); s.paint(s.band(-em * 0.03, -em * 0.018), shade(face, 0.6));
    },
  },
  neon: {
    description: 'Glowing neon tubing around each letter, on a night-time wall.', font: 'pacifico', pad: 0.55, colors: ['#ff2fa8', '#38e8ff'], background: '#110d1f',
    paint({ s, em, colors: [tube, second] }) {
      const w = Math.max(0.8, em * 0.014), line = s.band(-w, w), inner = s.grow(-em * 0.012);
      s.paint(s.blur(line, em * 0.16), tube, 2.6, 'screen'); s.paint(s.blur(line, em * 0.055), tube, 2.2, 'screen');
      s.paint(inner, second, 0.14, 'screen'); s.paint(s.blur(line, w * 1.2), tube, 1.6); s.paint(line, shade(tube, 0.45)); s.paint(s.band(-w * 0.35, w * 0.35), '#ffffff', 0.9);
    },
  },
  gold: {
    description: 'Bevelled gold leaf lettering with glints and a soft cast shadow.', font: 'cinzel-black', pad: 0.25, colors: ['#8a5a14', '#d9a83a', '#fbe7a1', '#b57f22', '#f3d47a'],
    paint(ctx) {
      const { s, em, colors, seed } = ctx, light = bevel(s, em * 0.055), base = down(ctx, colors), noise = makeNoise(seed, 256);
      s.paint(s.blur(s.move(s.grow(em * 0.01), em * 0.03, em * 0.045), em * 0.03), '#140c02', 0.55);
      s.paint(s.grow(em * 0.012), '#5c3a08');
      s.paint(s.mask, (x, y, i) => {
        const c = base(x, y), l = light[i], leaf = (fbm(noise, x / (em * 0.09), y / (em * 0.09), 3) - 0.5) * 46 + (hash(x, y, seed) - 0.5) * 14;
        const spec = sstep(0.55, 0.95, l);
        return [0, 1, 2].map((k) => clamp(c[k] * (1 + 0.5 * Math.min(0, l)) + 80 * Math.max(0, l) + spec * (255 - c[k]) * 0.7 + leaf));
      });
    },
  },
  chrome: {
    description: 'Eighties chrome: a mirrored horizon across the letters, a neon rim and star glints.', font: 'bebas', pad: 0.4, colors: ['#ff3ea5', '#1a0f3c'],
    paint({ s, em, colors: [rim, edge], seed, bounds }) {
      const { y0, y1 } = bounds, light = bevel(s, em * 0.035), stops = [[0, [24, 52, 120]], [0.26, [120, 190, 240]], [0.47, [250, 253, 255]], [0.5, [54, 24, 40]], [0.68, [170, 70, 60]], [0.86, [255, 186, 110]], [1, [255, 244, 220]]];
      s.paint(s.blur(s.grow(em * 0.04), em * 0.08), rim, 0.95);
      s.paint(s.grow(em * 0.034), edge); s.paint(s.grow(em * 0.018), '#e9f6ff');
      s.paint(s.mask, (x, y, i) => { const c = rampColor(stops, clamp((y - y0) / Math.max(1, y1 - y0) + 0.025 * Math.sin(x / (em * 0.22)), 0, 1)); return c.map((v) => clamp(v + light[i] * 70)); });
      // four-point glints on the upper edges
      const d = s.dist(), R = rng(seed), spots = [];
      for (let tries = 0; tries < 4000 && spots.length < 5; tries++) {
        const x = Math.floor(R() * s.w), y = Math.floor(y0 + R() * (y1 - y0) * 0.45), i = y * s.w + x;
        if (d[i] < 0 && d[i] > -2 && !spots.some(([a, b]) => Math.hypot(a - x, b - y) < em * 0.6)) spots.push([x, y, em * (0.07 + 0.07 * R())]);
      }
      s.paint(s.each((x, y) => spots.reduce((v, [a, b, r]) => { const dx = Math.abs(x - a) / r, dy = Math.abs(y - b) / r; return Math.max(v, Math.exp(-dx * 2.2 - dy * 22), Math.exp(-dy * 2.2 - dx * 22), Math.exp(-(dx * dx + dy * dy) * 18)); }, 0)), '#ffffff', 1);
    },
  },
  letterpress: {
    description: 'Ink pressed into thick cotton paper, with uneven coverage and a shallow debossed edge.', font: 'playfair-bold', pad: 0.25, colors: ['#2b3a55'], background: '#efe8da',
    paint({ s, em, colors: [ink], seed }) {
      const noise = makeNoise(seed, 256), r = Math.max(0.8, em * 0.011), m = s.mask, up = s.move(m, 0, r), lower = s.move(m, 0, -r);
      s.paint(s.each((x, y, i) => Math.max(0, up[i] - m[i])), '#ffffff', 0.9);
      s.paint(s.each((x, y, i) => Math.max(0, lower[i] - m[i])), '#6b5f4c', 0.35);
      s.paint(m, ink, 0.96);
      s.erase(s.each((x, y, i) => m[i] * sstep(0.5, 0.82, fbm(noise, x / (em * 0.025), y / (em * 0.025), 3))), 0.34);
      s.paint(s.each((x, y, i) => Math.max(0, m[i] - up[i])), '#05070d', 0.5);
      s.paint(s.each((x, y, i) => Math.max(0, m[i] - lower[i])), '#ffffff', 0.28);
    },
  },
  ink: {
    description: 'Chinese brush and ink: ragged edges, dry-brush streaks, bleed into the paper and a few spatters.', font: 'ma-shan', alternates: ['yuji-boku', 'iansui'], pad: 0.35, colors: ['#17130f'], background: '#f1eadb', vertical: true,
    paint({ s, em, colors: [ink], seed, bounds }) {
      const d = s.dist(), noise = makeNoise(seed, 256), body = s.each((x, y, i) => {
        const wobble = (fbm(noise, x / (em * 0.045), y / (em * 0.045), 4) - 0.5) * em * 0.05 + (noise(x / (em * 0.008), y / (em * 0.008)) - 0.5) * em * 0.012;
        return clamp(0.5 - (d[i] + wobble), 0, 1);
      });
      s.paint(s.blur(body, em * 0.045), ink, 0.2);
      s.paint(body, ink, 0.95);
      // the brush runs dry along its stroke: thin pale streaks, stretched diagonally
      const streak = s.each((x, y, i) => { const a = (x * 0.8 + y * 0.6) / (em * 0.2), b = (y * 0.8 - x * 0.6) / (em * 0.007); return body[i] * sstep(0.68, 0.95, noise(a, b)) * sstep(0.55, 0.8, noise(x / (em * 0.3) + 17, y / (em * 0.3))); });
      s.erase(streak, 0.55);
      const R = rng(seed + 5), dots = [];
      for (let tries = 0; tries < 3000 && dots.length < 40; tries++) {
        const x = bounds.x0 - em * 0.25 + R() * (bounds.x1 - bounds.x0 + em * 0.5), y = bounds.y0 - em * 0.25 + R() * (bounds.y1 - bounds.y0 + em * 0.5), i = Math.round(y) * s.w + Math.round(x);
        if (d[i] > em * 0.03 && d[i] < em * 0.16) dots.push([x, y, em * (0.003 + 0.014 * R() ** 3)]);
      }
      s.paint(s.each((x, y) => dots.reduce((v, [a, b, r]) => Math.max(v, clamp(r - Math.hypot(x - a, y - b) + 0.5, 0, 1)), 0)), ink, 0.85);
    },
  },
  seal: {
    description: 'A carved seal stamp in cinnabar red, the characters cut out of the block and the impression worn.', font: 'noto-tc-black', pad: 0.4, colors: ['#b8321f', '#f4ead9'], vertical: true,
    // a seal is a block: four characters are cut two by two, nine three by three
    arrange(text) {
      const chars = [...text], side = Math.ceil(Math.sqrt(chars.length));
      return chars.length < 4 || chars.length > 16 || !chars.every((c) => /\p{Script=Han}/u.test(c)) ? text : chars.map((c, i) => (i && i % side === 0 ? `\n${c}` : c)).join('');
    },
    paint({ s, em, colors: [red, paper], seed, bounds }) {
      const noise = makeNoise(seed, 256), m = em * 0.2, r = em * 0.14, cx = (bounds.x0 + bounds.x1) / 2, cy = (bounds.y0 + bounds.y1) / 2, hx = (bounds.x1 - bounds.x0) / 2 + m, hy = (bounds.y1 - bounds.y0) / 2 + m;
      const box = (x, y, grow) => { const qx = Math.abs(x - cx) - (hx + grow - r), qy = Math.abs(y - cy) - (hy + grow - r); return Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r; };
      const rough = (x, y) => (fbm(noise, x / (em * 0.07), y / (em * 0.07), 3) - 0.5) * em * 0.07;
      const cut = s.grow(em * 0.006);
      const stamp = s.each((x, y, i) => {
        const block = clamp(0.5 - box(x, y, rough(x, y)), 0, 1), frame = clamp(Math.min(box(x, y, rough(x, y) - em * 0.07), -box(x, y, rough(x, y) - em * 0.11)) + 0.5, 0, 1);
        const wear = 1 - 0.75 * sstep(0.6, 0.74, fbm(noise, x / (em * 0.03) + 9, y / (em * 0.03), 4));
        return block * (1 - cut[i]) * (1 - frame) * wear;
      });
      s.paint(s.grow(em * 0.012), paper);
      s.paint(stamp, (x, y) => shade(red, (fbm(noise, x / (em * 0.3), y / (em * 0.3), 3) - 0.55) * 0.45), 0.95);
    },
  },
  chalk: {
    description: 'Chalk on a blackboard: grainy strokes, a sketched outline and drifting dust.', font: 'ma-shan', alternates: ['iansui'], pad: 0.3, colors: ['#f2f0e6'], background: '#25342f',
    paint({ s, em, colors: [chalk], seed }) {
      const noise = makeNoise(seed, 256), d = s.dist(), m = s.mask, g = Math.max(1, em / 110);
      const grain = (x, y) => hash(Math.floor(x / g), Math.floor(y / g), seed);
      s.paint(s.blur(m, em * 0.08), chalk, 0.12);
      s.paint(s.each((x, y, i) => m[i] * clamp(0.25 + 0.9 * fbm(noise, (x + y * 0.7) / (em * 0.05), (y - x * 0.7) / (em * 0.016), 3) + (grain(x, y) - 0.5) * 1.1, 0, 1)), chalk, 0.95);
      const wobble = (x, y) => (noise(x / (em * 0.08), y / (em * 0.08)) - 0.5) * em * 0.035;
      s.paint(s.each((x, y, i) => clamp(1 - Math.abs(d[i] - em * 0.012 + wobble(x, y)) / Math.max(0.8, em * 0.009), 0, 1) * (grain(x + 5, y) > 0.3 ? 1 : 0.25)), chalk, 0.8);
      s.paint(s.each((x, y, i) => (d[i] > 0 && d[i] < em * 0.22 && grain(x, y + 3) > 0.965 + 0.03 * (d[i] / (em * 0.22)) ? 1 : 0)), chalk, 0.55);
    },
  },
  spray: {
    description: 'Street spray paint through a stencil: soft edges, overspray speckle and running drips.', font: 'abril', pad: 0.5, colors: ['#e8442e', '#141414'],
    paint({ s, em, colors: [paint, edge], seed, bounds }) {
      const d = s.dist(), R = rng(seed), g = Math.max(1, em / 130), m = s.mask;
      s.paint(s.blur(s.move(s.grow(em * 0.02), em * 0.035, em * 0.035), em * 0.012), edge, 0.9);
      s.paint(s.blur(s.grow(em * 0.015), em * 0.03), paint, 0.55);
      s.paint(s.each((x, y, i) => (d[i] > 0 && hash(Math.floor(x / g), Math.floor(y / g), seed) < 0.42 * Math.exp(-d[i] / (em * 0.05)) ? 1 : 0)), paint, 0.85);
      const drips = [];
      for (let tries = 0; tries < 8000 && drips.length < 9; tries++) {
        const x = Math.floor(R() * s.w), y = Math.floor(bounds.y0 + R() * (bounds.y1 - bounds.y0)), i = y * s.w + x, below = (y + 2) * s.w + x;
        if (m[i] > 0.9 && below < m.length && m[below] < 0.2 && !drips.some((q) => Math.abs(q[0] - x) < em * 0.22)) drips.push([x, y - 2, em * (0.012 + 0.016 * R()), em * (0.1 + 0.34 * R())]);
      }
      const run = s.each((x, y) => drips.reduce((v, [a, b, r, len]) => {
        const t = clamp((y - b) / len, 0, 1), dist = Math.hypot(x - a, y - (b + t * len));
        return Math.max(v, clamp(r * (1 - 0.35 * t) + (t > 0.93 ? r * 0.35 : 0) - dist + 0.5, 0, 1));
      }, 0));
      s.paint(union(m, run), paint);
      s.paint(s.each((x, y, i) => m[i] * sstep(0.7, 1, hash(Math.floor(x / g), Math.floor(y / g), seed + 2))), '#ffffff', 0.2);
    },
  },
  riso: {
    description: 'Two-ink risograph print: pink and blue plates out of register, with a speckled soy-ink texture.', font: 'abril', pad: 0.25, colors: ['#ff4f8b', '#1f6fd1'], background: '#f4efe3',
    paint({ s, em, colors: [first, second], seed }) {
      const o = em * 0.028, g = Math.max(1, em / 150), tooth = (p, salt) => s.each((x, y, i) => p[i] * (0.93 - 0.55 * (hash(Math.floor(x / g), Math.floor(y / g), seed + salt) > 0.82)));
      s.paint(tooth(s.move(s.mask, -o, -o * 0.6), 1), first);
      s.paint(tooth(s.move(s.mask, o, o * 0.6), 2), second, 0.92, 'multiply');
    },
  },
  glitch: {
    description: 'Broken video signal: split colour channels, torn horizontal slices and scan lines.', font: 'pixel', pad: 0.4, colors: ['#f4f4ff', '#00f0ff', '#ff2a6d'], background: '#0a0912',
    paint({ s, em, colors: [face, left, right], seed }) {
      const R = rng(seed), shifts = new Float32Array(s.h);
      for (let y = 0; y < s.h;) { const tall = Math.max(1, Math.round(em * (0.03 + 0.16 * R()))), dx = R() < 0.26 ? (R() - 0.5) * em * 0.22 : 0; for (let k = 0; k < tall && y < s.h; k++) shifts[y++] = dx; }
      const torn = s.each((x, y) => { const a = x - Math.round(shifts[y]); return a >= 0 && a < s.w ? s.mask[y * s.w + a] : 0; });
      const o = em * 0.05;
      s.paint(s.move(torn, -o, 0), left, 0.9); s.paint(s.move(torn, o, 0), right, 0.9, 'screen'); s.paint(torn, face);
      const period = Math.max(4, Math.round(em / 20));
      s.erase(s.each((x, y) => (y % period === 0 && torn[y * s.w + x] > 0.3 ? 1 : 0)), 0.28);
      for (let k = 0; k < 7; k++) { const bx = R() * s.w, by = R() * s.h, bw = em * (0.1 + 0.5 * R()), bh = Math.max(1, em * 0.02 * R()), c = R() < 0.5 ? left : right; s.paint(s.each((x, y) => (x >= bx && x < bx + bw && y >= by && y < by + bh ? 1 : 0)), c, 0.8); }
    },
  },
  pop: {
    description: 'Comic-book sound-effect lettering: halftone dots, a heavy black keyline and a solid offset.', font: 'abril', pad: 0.3, colors: ['#ffe23a', '#ff6a2b', '#111114', '#2bb7c9'],
    paint(ctx) {
      const { s, em, colors: [top, low, key, back], bounds } = ctx, pitch = Math.max(3, em / 17), k = Math.SQRT1_2, thick = s.grow(em * 0.05);
      s.paint(s.move(thick, em * 0.07, em * 0.07), back);
      s.paint(sweep(s, thick, em * 0.05, k, k), key);
      s.paint(s.mask, top);
      s.paint(s.each((x, y, i) => {
        const u = ((x + y) * k) / pitch, v = ((y - x) * k) / pitch, r = 0.68 * sstep(0.2, 1, (y - bounds.y0) / Math.max(1, bounds.y1 - bounds.y0));
        return s.mask[i] * clamp((r - Math.hypot(u - Math.round(u), v - Math.round(v))) * pitch + 0.5, 0, 1);
      }), low);
      const high = s.move(s.mask, em * 0.03, em * 0.03);
      s.paint(s.each((x, y, i) => Math.max(0, s.mask[i] - high[i])), '#ffffff', 0.85);
    },
  },
  papercut: {
    description: 'Layered red paper-cut lettering on cream card, each layer casting a small shadow.', font: 'noto-tc-black', pad: 0.3, colors: ['#c22a1f', '#f6e7c8'],
    paint({ s, em, colors: [red, card], seed }) {
      const noise = makeNoise(seed, 256), back = s.grow(em * 0.055), shadow = (p, o, a) => s.paint(s.blur(s.move(p, o, o * 1.3), o * 0.8), '#2a0b05', a);
      const fibre = (c) => (x, y) => shade(c, (fbm(noise, x / (em * 0.012), y / (em * 0.012), 3) - 0.5) * 0.22);
      shadow(back, em * 0.03, 0.4); s.paint(back, fibre(card));
      shadow(s.mask, em * 0.018, 0.45); s.paint(s.mask, fibre(red));
      s.paint(s.band(-em * 0.034, -em * 0.024), card, 0.85);
    },
  },
  window: {
    description: 'Letters as windows onto a picture, with a white keyline and a soft shadow.', font: 'abril', pad: 0.25, colors: ['#ffffff', '#101018'],
    paint({ s, em, colors: [line, dark], picture, bounds }) {
      if (!picture) throw new Error('The "window" style needs a picture to look through: pass { picture } (CLI: --picture photo.jpg)');
      const x0 = Math.floor(bounds.x0), y0 = Math.floor(bounds.y0), bw = Math.max(1, Math.ceil(bounds.x1) - x0), bh = Math.max(1, Math.ceil(bounds.y1) - y0), view = fitCover(picture, bw, bh);
      s.paint(s.blur(s.move(s.grow(em * 0.02), 0, em * 0.035), em * 0.035), dark, 0.5);
      s.paint(s.grow(em * 0.022), line);
      s.paint(s.mask, (x, y) => { const j = (clamp(y - y0, 0, bh - 1) * bw + clamp(x - x0, 0, bw - 1)) * 4; return [view.data[j], view.data[j + 1], view.data[j + 2]]; });
    },
  },
};

export const listStyles = () => Object.entries(styles).map(([name, s]) => ({ name, description: s.description, font: s.font, colors: s.colors, background: s.background || null }));
