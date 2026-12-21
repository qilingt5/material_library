import { clamp, createImage, toGray, blurPlane, sobel, makeNoise, fbm, parseColor } from './utils.js';

export const name = 'vasepainting';
export const description = 'Greek vase painting. Red-figure: terracotta figures on a black glaze with fine dark detail lines. Black-figure: black silhouettes with incised clay-coloured lines on terracotta. Optional meander (Greek key) border bands.';
export const defaults = {
  mode: 'red-figure', subject: 'auto',      // subject: 'auto' | 'bright' | 'dark' — which tones are the figure
  detail: 1.0, smooth: 1, threshold: 0,      // threshold 0 = automatic (Otsu)
  clay: '#c9693b', glaze: '#17110e', mottle: 0.3, border: false, borderSize: 0.07, seed: 14,
};

function otsu(gray) {
  const hist = new Float64Array(256); for (const v of gray) hist[clamp(Math.round(v), 0, 255)]++;
  const n = gray.length; let sum = 0; for (let i = 0; i < 256; i++) sum += i * hist[i];
  let wB = 0, sB = 0, best = 0, th = 128;
  for (let t = 0; t < 256; t++) { wB += hist[t]; if (!wB) continue; const wF = n - wB; if (!wF) break; sB += t * hist[t]; const mB = sB / wB, mF = (sum - sB) / wF, v = wB * wF * (mB - mF) ** 2; if (v > best) { best = v; th = t; } }
  return th;
}

/** Distance (px) from point to segment — used to draw the meander. */
const segDist = (px, py, ax, ay, bx, by) => { const dx = bx - ax, dy = by - ay, t = clamp(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy || 1), 0, 1); return Math.hypot(px - (ax + dx * t), py - (ay + dy * t)); };
const HOOK = [[0, 6, 0, 0], [0, 0, 5, 0], [5, 0, 5, 4], [5, 4, 2, 4], [2, 4, 2, 2], [2, 2, 3, 2], [0, 6, 6, 6]];  // one running-key unit in a 6x6 grid

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  const { width: w, height: h } = img;
  const black = o.mode === 'black-figure';
  const clay = parseColor(o.clay), glaze = parseColor(o.glaze), noise = makeNoise(o.seed, 256);
  const gray = blurPlane(toGray(img), w, h, o.smooth);
  const th = o.threshold || otsu(gray);
  // decide which side of the threshold is "figure": the opposite of what the frame border looks like
  let figureBright = o.subject === 'bright' ? true : o.subject === 'dark' ? false : null;
  if (figureBright === null) {
    let s = 0, n = 0;
    for (let x = 0; x < w; x++) { s += gray[x] + gray[(h - 1) * w + x]; n += 2; }
    for (let y = 0; y < h; y++) { s += gray[y * w] + gray[y * w + w - 1]; n += 2; }
    figureBright = s / n < th;
  }
  const edge = sobel(blurPlane(toGray(img), w, h, Math.max(1, Math.min(w, h) / 450)), w, h);
  const out = createImage(w, h), short = Math.min(w, h);
  const band = o.border ? Math.round(short * o.borderSize) : 0, unit = band / 6;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, j = i * 4;
    const t = clamp((gray[i] - th) / 14 + 0.5, 0, 1), fig = figureBright ? t : 1 - t;       // soft figure mask
    const line = clamp((edge[i] * o.detail - 38) / 90, 0, 1) * fig;                       // detail lines only inside the figure
    const mott = 1 + (fbm(noise, x / (short * 0.04), y / (short * 0.04), 4) - 0.5) * o.mottle;
    let col;
    if (!black) { // red-figure: figure = clay, ground = glaze, lines = glaze
      const f = fig * (1 - line);
      col = [0, 1, 2].map((c) => (glaze[c] + (clay[c] * mott - glaze[c]) * f));
    } else {       // black-figure: figure = glaze, ground = clay, incised lines = clay
      const f = fig * (1 - line * 0.9);
      col = [0, 1, 2].map((c) => (clay[c] * mott + (glaze[c] - clay[c] * mott) * f));
    }
    // meander band at top and bottom
    if (band && (y < band || y >= h - band)) {
      const ly = y < band ? y : y - (h - band), u = (x % (unit * 6)) / unit, v = ly / unit;
      let d = 1e9; for (const s of HOOK) d = Math.min(d, segDist(u, v, s[0], s[1], s[2], s[3]));
      const on = clamp((0.55 - d) * unit + 0.5, 0, 1);
      const ground = black ? clay : glaze, ink = black ? glaze : clay;
      col = [0, 1, 2].map((c) => ground[c] * mott + (ink[c] * mott - ground[c] * mott) * on);
      if (ly > unit * 6 - 1) col = [0, 1, 2].map((c) => ink[c]);
    }
    out.data[j] = col[0]; out.data[j + 1] = col[1]; out.data[j + 2] = col[2]; out.data[j + 3] = 255;
  }
  return out;
}

export default { name, description, defaults, apply };
