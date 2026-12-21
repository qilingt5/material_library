import { clamp, autoTone, createImage, blurPlane, splitChannels, rng, parseColor } from './utils.js';

export const name = 'mosaic';
export const description = 'Tesserae mosaic: the image rebuilt from small stone tiles with grout lines, per-tile colour variation and a soft bevel. Optional limited Roman stone palette.';
export const defaults = { autoTone: true, tile: 0, angle: 8, gap: 0.16, jitter: 0.12, variation: 0.07, bevel: 0.35, grout: '#2b2622', palette: 'none', seed: 12 };

const ROMAN = [[236, 228, 208], [201, 160, 100], [176, 92, 58], [124, 58, 44], [93, 110, 78], [68, 96, 128], [150, 146, 138], [58, 54, 52], [28, 26, 26], [214, 182, 84]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  if (o.autoTone) img = autoTone(img);
  const { width: w, height: h } = img;
  const tile = o.tile || Math.max(5, Math.round(Math.min(w, h) / 70));
  const [R, G, B] = splitChannels(img).map((p) => blurPlane(p, w, h, tile * 0.3));
  const out = createImage(w, h), grout = parseColor(o.grout);
  const a = (o.angle * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  const rand = rng(o.seed), cache = new Map();
  const cellInfo = (cx, cy) => {
    const key = cx * 100003 + cy;
    let v = cache.get(key);
    if (!v) { const r = rng(key ^ (o.seed * 7919)); v = [r() - 0.5, r() - 0.5, r() - 0.5, r() * 0.8 + 0.1]; cache.set(key, v); }
    return v;
  };
  const snap = (c) => {
    if (o.palette !== 'roman') return c;
    let best = 1e9, pick = ROMAN[0];
    for (const p of ROMAN) { const d = (c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2 + (c[2] - p[2]) ** 2; if (d < best) { best = d; pick = p; } }
    return pick;
  };
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const u = (x * ca + y * sa) / tile, v = (-x * sa + y * ca) / tile;
    const cx = Math.floor(u), cy = Math.floor(v), [jx, jy, jv, rot] = cellInfo(cx, cy);
    const lx = u - cx - 0.5 - jx * o.jitter, ly = v - cy - 0.5 - jy * o.jitter;       // local tile coords, -0.5..0.5
    const half = 0.5 - o.gap / 2;
    const d = Math.max(Math.abs(lx), Math.abs(ly)) - half;                           // <0 inside the tile
    const cu = (cx + 0.5) * tile, cv = (cy + 0.5) * tile;
    const sx = clamp(Math.round(cu * ca - cv * sa), 0, w - 1), sy = clamp(Math.round(cu * sa + cv * ca), 0, h - 1);
    const i = sy * w + sx;
    let col = [R[i], G[i], B[i]];
    if (o.palette === 'roman') { const l = 0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]; col = col.map((v) => clamp(l + (v - l) * 1.9)); }
    col = snap(col);
    const k = 1 + jv * o.variation * 2;
    const j = (y * w + x) * 4;
    const edge = clamp(-d * tile / 2.2, 0, 1);                                        // 0 at tile edge .. 1 in the face
    const shade = 1 + o.bevel * (0.18 * (edge < 0.5 ? (0.5 - edge) * 2 : 0) * (lx + ly > 0 ? -1 : 1));
    const cover = clamp(-d * tile + 0.5, 0, 1);                                       // anti-aliased tile mask
    for (let c = 0; c < 3; c++) out.data[j + c] = grout[c] + (clamp(col[c] * k * shade) - grout[c]) * cover;
    out.data[j + 3] = 255;
  }
  void rand;
  return out;
}

export default { name, description, defaults, apply };
