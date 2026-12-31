import { clamp, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, crispen, gauss, backdrop, paperGrain, inkCoverage, contours, maskDistance, samplePlane, sstep } from '../artkit.js';
import { drawShape } from '../shapes.js';

export const name = 'constructivism';
export const description = 'Constructivist poster (Rodchenko, Klutsis, the Stenbergs): a hard black line-screen photograph on raw stock, driven by a red disc, diagonal beams and bars behind and across the subject.';

/** The original layout as data (see shapes.js). ink: red | second | ink | paper; layer: back | front. Drawn in list order. */
export const CLASSIC = [
  { type: 'beam', at: -0.46, width: 0.03, ink: 'second' }, { type: 'beam', at: 0.62, width: 0.03, ink: 'second' },
  { type: 'disc', x: 0.1, y: -0.1, r: 0.4, side: 'open', ink: 'red' },
  { type: 'beam', at: -0.62, width: 0.05, ink: 'red' }, { type: 'beam', at: -0.54, width: 0.022, ink: 'red' }, { type: 'beam', at: 0.52, width: 0.09, ink: 'red' },
  { type: 'stripes', at: 0.3, count: 7, gap: 0.018, width: 0.008, from: 0.26, ink: 'ink', layer: 'front' },
  { type: 'beam', at: 0.43, width: 0.075, to: 0.12, ink: 'red', layer: 'front' },
];

export const defaults = {
  red: '#c9281c', ink: '#17130f', paper: '#ecdfc3', second: '#8f8a7c', angle: -32, geometry: true, screen: 1, seed: 52,
  shapes: CLASSIC,                                        // geometry layer, any list of shapes.js shapes
  backing: '#f6ecd4', line: null,                         // paper under the subject; colour of `ink` shapes (null = ink)
  pitch: 105, dots: false, screenTurn: 0,                 // screen lines per short edge, dot screen, degrees added to the screen direction
  grain: 1, wear: 1, detail: 1, contour: 1,               // paper grain, uneven ink, local contrast, amount of outline drawing
  outline: 0, outlineColor: null, keyline: 0,             // sticker border and the thin ink line around it, as a share of the short edge
  cuts: [],                                               // [{ at, width, shift, gap }]: slices of the subject moved along the beam direction
  clean: false,                                           // flat opaque inks and smooth edges instead of overprinting
  mask: null, tones: null,                                // ready-made subject mask / tone plane (Float32Array, 0..1), see templates/
};

/** Moves slices of planes along the beam direction (planes[0] is the open ground), leaving a slit at each edge. Returns [planes..., slit]. */
export function slice(planes, w, h, cuts, cx, cy, angle) {
  const short = Math.min(w, h), c = Math.cos(angle * Math.PI / 180), s = Math.sin(angle * Math.PI / 180);
  const out = planes.map((p) => Float32Array.from(p)), slit = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const v = ((y - cy) * c - (x - cx) * s) / short, i = y * w + x;
    for (const k of cuts) {
      const d = Math.abs(v - k.at) - k.width / 2, e = clamp((k.gap ?? 0.006) * short / 2 - Math.abs(d) * short + 0.5, 0, 1);
      if (d < 0) { const px = x - k.shift * short * c, py = y - k.shift * short * s; out.forEach((p, q) => { p[i] = px < 0 || py < 0 || px > w - 1 || py > h - 1 ? (q === 0 ? 1 : 0) : samplePlane(planes[q], w, h, px, py); }); }
      if (e > slit[i]) slit[i] = e;
    }
  }
  return [...out, slit];
}

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, A = (o.angle * Math.PI) / 180, c = Math.cos(A), s = Math.sin(A);
  const red = parseColor(o.red), ink = parseColor(o.ink), second = parseColor(o.second), backing = parseColor(o.backing), line = o.line ? parseColor(o.line) : ink, border = o.outlineColor ? parseColor(o.outlineColor) : backing, ground = parseColor(o.paper), inks = { red, ink: line, second, paper: backing }, b = newBuf(w, h, o.paper);

  // subject: where it is, its tones and its drawn contours
  const bg = o.mask ? maskBackdrop(o.mask, w, h) : backdrop(img), hasBg = !!o.mask || bg.share > 0.1, t = crispen(o.tones || tone(img, { median: 0.52 }), w, h, short / 8, o.detail);
  let g = o.mask ? bg.ground : gauss(bg.ground, w, h, short / 260), soft = gauss(t, w, h, short / 300), key = contours(t, w, h, { sigma: short / 260, amount: 16 * o.contour, sharp: 5, floor: 0.12 });
  const cx = bg.cx * w, cy = bg.cy * h;
  if (!hasBg) { g = new Float64Array(n); for (let i = 0; i < n; i++) g[i] = sstep(0.72, 0.86, soft[i]); }
  if (o.cuts.length) { let slit; [g, soft, key, slit] = slice([g, soft, key], w, h, o.cuts, cx, cy, o.angle); for (let i = 0; i < n; i++) g[i] = Math.max(g[i], slit[i]); }

  // geometry: neighbouring shapes that share ink and layer are printed together
  const layers = [];
  if (o.geometry) for (const shape of o.shapes) {
    const layer = shape.layer || 'back', last = layers.at(-1);
    if (!last || last.ink !== shape.ink || last.layer !== layer) layers.push({ ink: shape.ink, layer, plane: new Float32Array(n) });
    drawShape(layers.at(-1).plane, w, h, shape, { cx, cy, angle: o.angle, open: Math.sign(0.5 - bg.cx || 1) }, { smooth: o.clean });
  }
  const back = layers.filter((l) => l.layer === 'back'), front = layers.filter((l) => l.layer === 'front');

  // sticker border: distance from the subject, measured outwards
  const rim = o.outline * short, hair = o.keyline * short, far = rim + hair > 0 ? gauss(maskDistance(g.map((v) => 1 - v), w, h), w, h, Math.max(0.6, rim * 0.12)) : null;

  const P = Math.max(3, short / o.pitch), T = A + (o.screenTurn * Math.PI) / 180, sc = Math.cos(T), ss = Math.sin(T), cov = inkCoverage(w, h, o.seed, 0.24 * o.wear), cov2 = inkCoverage(w, h, o.seed + 1, 0.2 * o.wear), grain = paperGrain(w, h, o.seed, 1.4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, k = i * 3, gr = (grain[i] - 0.5) * 20 * o.grain, open = g[i]; b[k] += gr; b[k + 1] += gr; b[k + 2] += gr;
    for (const l of back) {
      const p = l.plane[i]; if (!p) continue;
      if (o.clean) { print(b, i, inks[l.ink], p * open, l.ink === 'ink' ? cov[i] : cov2[i], ground); continue; }
      if (l.ink === 'red') over(b, i, red, p * open * cov2[i]); else if (l.ink === 'ink') over(b, i, line, p * open * cov[i]); else if (l.ink === 'paper') over(b, i, backing, p * open); else stain(b, i, second, p * 0.8 * open);
    }
    if (far && open > 0) { const d = far[i]; if (hair) over(b, i, ink, clamp(rim + hair - d + 0.5, 0, 1)); if (rim) { over(b, i, border, clamp(rim - d + 0.5, 0, 1)); } }
    // photograph as a single-direction screen: solid blacks, open lights
    const u = (x * -ss + y * sc) / P, q = (x * sc + y * ss) / P, d = 1 - soft[i];
    const f = o.dots ? dot(u, q) : Math.abs(u - Math.floor(u) - 0.5) * 2;
    const a0 = sstep(-0.12, 0.12, clamp((d - 0.2) * 1.75, 0, 1.2) * o.screen + (o.screen < 0.5 ? 0.4 : 0) - f) * (d > 0.2 ? 1 : 0), a = Math.max(a0, sstep(0.72, 0.8, d), sstep(0.3, 0.6, key[i])) * (1 - open);
    over(b, i, o.clean ? [backing[0] + gr, backing[1] + gr, backing[2] + gr] : backing, o.clean ? 1 - open : (1 - open) * 0.9 * (hasBg ? 1 : 0.4)); over(b, i, ink, a * cov[i]);
    for (const l of front) {
      const p = l.plane[i]; if (!p) continue;
      if (o.clean) { print(b, i, inks[l.ink], p, l.ink === 'ink' ? cov[i] : cov2[i], ground); if (l.ink === 'red') over(b, i, ink, a * 0.3 * p); continue; }     // the subject stays readable under a pink bar
      if (l.ink === 'red') { over(b, i, red, p * cov2[i] * 0.97); stain(b, i, ink, a * 0.28 * p); } else if (l.ink === 'ink') over(b, i, line, p * cov[i] * 0.95); else over(b, i, l.ink === 'paper' ? backing : second, p * cov2[i] * 0.97);
    }
  }
  return fromBuf(b, w, h);
}

/** Opaque printing: worn spots let the bare sheet through, never the shape printed before. Light ink on a darker sheet covers better, so it stays clean. */
function print(b, i, c, p, cov, ground) { const k = i * 3; if (c[1] > ground[1] + 40) cov = 1 - (1 - cov) * 0.35; for (let q = 0; q < 3; q++) b[k + q] += (ground[q] + (c[q] - ground[q]) * cov - b[k + q]) * p; }

/** Threshold of a 45-degree dot screen, 0..1, spread so that tone maps to printed area. */
function dot(u, q) { const a = (u + q) * 0.7071, b = (q - u) * 0.7071, x = a - Math.round(a), y = b - Math.round(b); return Math.min(1, Math.PI * (x * x + y * y)); }

/** The same facts backdrop() reports, read from a finished mask. */
export function maskBackdrop(mask, w, h) {
  const ground = new Float32Array(w * h); let share = 0, sx = 0, sy = 0, m = 0;
  for (let i = 0; i < ground.length; i++) { const v = mask[i]; ground[i] = 1 - v; share += 1 - v; m += v; sx += v * (i % w + 0.5); sy += v * ((i / w | 0) + 0.5); }
  return { ground, share: share / ground.length, cx: m ? sx / m / w : 0.5, cy: m ? sy / m / h : 0.5 };
}

export default { name, description, defaults, apply };
