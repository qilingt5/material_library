import { clamp, autoTone, createImage, toGray, blurPlane, splitChannels, parseColor, rng } from './utils.js';

export const name = 'halftone';
export const description = 'Halftone newspaper print: rotated dot screens on off-white newsprint, in single-ink black or four-colour CMYK, with ink gain and paper grain.';
export const defaults = {
  mode: 'mono',          // 'mono' (newspaper) | 'cmyk' (colour comic/magazine)
  cellSize: 0,           // dot spacing in px, 0 = automatic (about 1/90 of the short side)
  angle: 45,             // screen angle for mono
  contrast: 1.15,
  dotGain: 0.1,          // ink spread, makes dots bolder
  ink: '#16140f',
  paper: '#ece5d2',
  autoLevels: true,      // normalise tone (percentile stretch + median gamma) before screening
  grain: 0.08,           // newsprint speckle 0..1
  misregistration: 0.0,  // CMYK plate offset in cells (0..0.5)
  seed: 5,
};

const CMYK_ANGLES = [15, 75, 0, 45];
const CMYK_INKS = [[0, 174, 239], [236, 0, 140], [255, 242, 0], [28, 26, 30]];

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const cell = o.cellSize || Math.max(4, Math.round(Math.min(w, h) / 90));
  const paper = parseColor(o.paper), inkRGB = parseColor(o.ink);
  const rand = rng(o.seed);
  const out = createImage(w, h);
  const blurR = Math.max(1, Math.round(cell / 2));
  if (o.autoLevels) img = autoTone(img);
  const lv = (v) => v / 255;
  const contrastOnly = (v) => clamp((v - 0.5) * o.contrast + 0.5, 0, 1);
  const curve = contrastOnly;

  // Planes holding "ink coverage" 0..1 per screen, pre-blurred to average each cell.
  let planes, angles, inks;
  if (o.mode === 'cmyk') {
    const [R, G, B] = splitChannels(img);
    const n = w * h, C = new Float32Array(n), M = new Float32Array(n), Y = new Float32Array(n), K = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const r = lv(R[i]), g = lv(G[i]), b = lv(B[i]);
      const k = 1 - Math.max(r, g, b);
      const d = 1 - k || 1;
      C[i] = (1 - r - k) / d; M[i] = (1 - g - k) / d; Y[i] = (1 - b - k) / d; K[i] = k;
    }
    planes = [C, M, Y, K].map((p) => blurPlane(p.map(contrastOnly), w, h, blurR));
    angles = CMYK_ANGLES; inks = CMYK_INKS;
  } else {
    const g = toGray(img);
    const dark = new Float32Array(g.length);
    for (let i = 0; i < g.length; i++) dark[i] = curve(1 - g[i] / 255);
    planes = [blurPlane(dark, w, h, blurR)];
    angles = [o.angle]; inks = [inkRGB];
  }

  const mis = o.misregistration * cell;
  const cover = (plane, ang, x, y, shiftX, shiftY) => {
    const a = (ang * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
    const px = x + shiftX, py = y + shiftY;
    const u = px * ca + py * sa, v = -px * sa + py * ca;
    const cu = (Math.floor(u / cell) + 0.5) * cell, cv = (Math.floor(v / cell) + 0.5) * cell;
    // sample source at the cell centre (rotate back)
    const sx = Math.min(w - 1, Math.max(0, Math.round(cu * ca - cv * sa - shiftX)));
    const sy = Math.min(h - 1, Math.max(0, Math.round(cu * sa + cv * ca - shiftY)));
    const val = Math.min(1, plane[sy * w + sx] + o.dotGain * plane[sy * w + sx]);
    const r = cell * 0.7071 * Math.sqrt(val);
    const dist = Math.hypot(u - cu, v - cv);
    return clamp(r - dist + 0.5, 0, 1); // 1px anti-aliased edge
  };

  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      let r = paper[0], g = paper[1], b = paper[2];
      for (let p = 0; p < planes.length; p++) {
        const sh = planes.length > 1 ? (p - 1.5) * mis : 0;
        const c = cover(planes[p], angles[p], x, y, sh, -sh);
        const ink = inks[p];
        r *= 1 - c * (1 - ink[0] / 255); g *= 1 - c * (1 - ink[1] / 255); b *= 1 - c * (1 - ink[2] / 255);
      }
      if (o.grain > 0) {
        const s = rand();
        if (s < 0.04 * o.grain * 4) { const f = 1 - rand() * 0.25 * o.grain * 4; r *= f; g *= f; b *= f; }
      }
      const j = (y * w + x) * 4;
      out.data[j] = r; out.data[j + 1] = g; out.data[j + 2] = b; out.data[j + 3] = 255;
    }
  }
  return out;
}

export default { name, description, defaults, apply };
