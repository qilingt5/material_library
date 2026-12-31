// Geometric poster shapes described as data: discs, beams, stripes, wedges, rays, chevrons, dot fields.
// A shape is a plain object, so a composition can live in JSON, be compared, and be re-used at any picture size.
//
//   { type: 'disc', x: 0.1, y: -0.1, r: 0.4, ink: 'red', layer: 'back' }
//
// Lengths are shares of the picture's short edge. x, y place the shape's centre relative to the subject's centre, or to the
// canvas centre with canvas: true. x is multiplied by the open side (the side away from the subject) with side: 'open'.
// The shape's own axis u follows the poster angle; `turn` adds degrees to it and `rot` replaces it. `along` moves it along u.
import { clamp } from './utils.js';

const TAU = Math.PI * 2, wrap = (a) => a - TAU * Math.round(a / TAU);
const FAR = 9;     // "to the edge of the picture and beyond"

/** Signed distance (shape units, negative = inside) at the local point (u, v), per type. */
const DIST = {
  beam: (s, u, v) => Math.max(Math.abs(v - (s.at ?? 0)) - s.width / 2, (s.from ?? -FAR) - u, u - (s.to ?? FAR)),
  // `stagger` shortens each following stripe, which makes a stair
  stripes: (s, u, v) => {
    const k = clamp(Math.round((v - (s.at ?? 0)) / s.gap), 0, s.count - 1);
    return Math.max(Math.abs(v - (s.at ?? 0) - k * s.gap) - s.width / 2, (s.from ?? -FAR) + k * (s.lead ?? 0) - u, u - (s.to ?? FAR) + k * (s.stagger ?? 0));
  },
  disc: (s, u, v) => Math.hypot(u, v) - s.r,
  half: (s, u, v) => Math.max(Math.hypot(u, v) - s.r, v),
  // `count` concentric rings, optionally limited to `sweep` degrees around +u
  ring: (s, u, v) => {
    const d = Math.hypot(u, v), k = clamp(Math.round((d - s.r) / (s.gap ?? 1)), 0, (s.count ?? 1) - 1), ring = Math.abs(d - s.r - k * (s.gap ?? 1)) - s.width / 2;
    return s.sweep ? Math.max(ring, (Math.abs(Math.atan2(v, u)) - s.sweep * Math.PI / 360) * d) : ring;
  },
  // triangle with its point at the centre, opening along +u
  wedge: (s, u, v) => { const h = Math.hypot(s.length, s.spread / 2); return Math.max(u - s.length, (Math.abs(v) * s.length - u * s.spread / 2) / h); },
  rays: (s, u, v) => {
    const d = Math.hypot(u, v), a = Math.atan2(v, u), step = (s.sweep ? s.sweep * Math.PI / 180 : TAU) / s.count, open = s.sweep ? s.sweep * Math.PI / 360 : 0;
    const b = s.sweep ? a + open - step / 2 : a, k = s.sweep ? clamp(Math.round(b / step), 0, s.count - 1) : Math.round(b / step);
    return Math.max((Math.abs(wrap(b - k * step)) - step * (s.duty ?? 0.5) / 2) * d, (s.inner ?? 0) - d, d - (s.outer ?? FAR));
  },
  // nested arrowheads pointing along +u
  chevrons: (s, u, v) => {
    const m = s.slope ?? 1, n = Math.hypot(1, m), p = u + Math.abs(v) * m, k = clamp(Math.round(p / s.gap), 0, s.count - 1);
    return Math.max((Math.abs(p - k * s.gap) - s.width / 2) / n, Math.abs(v) - s.reach);
  },
  // halftone dots that shrink along +u, from `size` to nothing
  dots: (s, u, v) => {
    const row = Math.round(v / s.gap), off = row & 1 ? 0.5 : 0, col = Math.round(u / s.gap - off), cu = (col + off) * s.gap, cv = row * s.gap;
    if (cu < 0 || cu > s.length || Math.abs(cv) > s.reach) return s.gap;
    return Math.hypot(u - cu, v - cv) - s.gap * (s.size ?? 0.56) * Math.sqrt(1 - cu / s.length);
  },
};
export const shapeTypes = Object.keys(DIST);

/** Adds a shape to a coverage plane (0..1). frame = { cx, cy, angle (degrees), open (+1 | -1) }. */
export function drawShape(plane, w, h, s, frame, { smooth = true } = {}) {
  const f = DIST[s.type]; if (!f) throw new Error(`Unknown shape type "${s.type}". Use ${shapeTypes.join(', ')}`);
  const short = Math.min(w, h), A = (s.rot ?? frame.angle + (s.turn ?? 0)) * Math.PI / 180, c = Math.cos(A), n = Math.sin(A);
  const x0 = (s.canvas ? w / 2 : frame.cx) + (s.x ?? 0) * short * (s.side === 'open' ? frame.open : 1), y0 = (s.canvas ? h / 2 : frame.cy) + (s.y ?? 0) * short;
  const along = s.along ?? 0, px = s.type === 'disc' ? 0 : 0.5;     // discs are measured from pixel corners, straight shapes from pixel centres
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dx = x + px - x0, dy = y + px - y0, d = f(s, (dx * c + dy * n) / short - along, (dy * c - dx * n) / short) * short;
    if (d >= 0.5) continue;
    const a = smooth || s.type === 'disc' ? Math.min(1, 0.5 - d) : d < 0 ? 1 : 0, i = y * w + x;
    if (a > plane[i]) plane[i] = a;
  }
  return plane;
}
