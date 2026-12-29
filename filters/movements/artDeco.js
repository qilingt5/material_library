import { clamp, parseColor, rampColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, tone, crispen, gauss, backdrop, smoothLabels, contours, borderDistance, sstep, lerp3, relief, light, edgeDistance, hash } from '../artkit.js';

export const name = 'artDeco';
export const description = 'Art Deco poster (Cassandre, Lempicka, Erté): the subject simplified into airbrushed metallic planes, each shaded from dark to light, before a stepped sunburst, inside fine gold double rules with fanned corners.';
export const defaults = { planes: 6, rays: 26, frame: true, scheme: 'midnight', gold: 1, seed: 58 };

const SCHEMES = {
  midnight: { tones: ['#0c1420', '#153246', '#2b6470', '#b98a45', '#e6c886', '#f8edd2'], a: '#0e1826', b: '#1d3d4c' },
  ruby: { tones: ['#170b10', '#4b1220', '#9a2632', '#c98a4a', '#ecc98a', '#fbf0da'], a: '#1b0c12', b: '#4a1624' },
  jade: { tones: ['#0b1512', '#123a30', '#2c7a62', '#b99a4e', '#e4d08e', '#f7f0d6'], a: '#0c1714', b: '#174338' },
};

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  const S = SCHEMES[o.scheme]; if (!S) throw new Error(`Unknown scheme "${o.scheme}". Use ${Object.keys(SCHEMES).join(', ')}`);
  const { width: w, height: h } = img, short = Math.min(w, h), n = w * h, bg = backdrop(img), hasBg = bg.share > 0.1, t = gauss(crispen(tone(img, { median: 0.42 }), w, h, short / 11, 0.75), w, h, short / 260), line = contours(t, w, h, { sigma: short / 200, amount: 16, sharp: 5, floor: 0.12, smooth: short / 50 }), N = Math.max(3, Math.round(o.planes)), raw = new Uint8Array(n); for (let i = 0; i < n; i++) raw[i] = clamp(Math.floor(t[i] * N), 0, N - 1);
  const lb = smoothLabels(raw, w, h, N, short / 190), d = borderDistance(lb, w, h), g = gauss(bg.ground, w, h, short / 240), ramp = S.tones.map((c, k) => [k / (S.tones.length - 1), parseColor(c)]), A = parseColor(S.a), B = parseColor(S.b), GOLD = [214, 170, 92], b = newBuf(w, h), hgt = new Float32Array(n), cx = bg.cx * w, cy = h * Math.min(0.96, bg.cy + 0.3), local = gauss(t, w, h, short / 60);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, v = t[i] * N - lb[i]; let c, m = 0;
    // airbrush: inside each plane tone runs further than the source did, so planes look like bent metal
    const p = (lb[i] + 0.5) / N, grad = clamp(v - 0.5, -0.6, 0.6) * 1.5 / N + (t[i] - local[i]) * 0.5 + 0.07 * (1 - sstep(0, short / 22, d[i])); c = rampColor(ramp, clamp(p + grad, 0, 1)); c = lerp3(c, A, sstep(0.15, 0.6, line[i]) * 0.85);
    if (hasBg && g[i] > 0.01) {
      const dx = x - cx, dy = y - cy, r = Math.hypot(dx, dy) / short, a = Math.atan2(dx, -dy), f = (a / Math.PI + 1) * o.rays / 2, k = Math.floor(f), e = Math.min(f - k, 1 - (f - k)) * Math.PI * 2 / o.rays * r * short, ring = Math.floor(r * 7.5), odd = (k + (ring % 3 === 0 ? 1 : 0)) % 2; let q = lerp3(odd ? A : B, odd ? B : lerp3(B, GOLD, 0.32), clamp(1 - r * 0.8, 0, 1) * 0.75); q = q.map((z) => z * (0.82 + 0.36 * (f - k))); if (e < short / 520 + 0.5) { q = GOLD; m = 0.6; } const fr = r * 7.5 - ring; if (fr * short / 7.5 < short / 420 + 0.4 && ring % 3 === 0 && ring > 0) { q = GOLD; m = 0.6; } c = lerp3(c, q, g[i]); m *= g[i];
    }
    const ed = Math.abs(g[i] - 0.5); if (hasBg && ed < 0.38) { c = lerp3(c, GOLD, (1 - ed / 0.38) * 0.75); m = 0.6; }
    over(b, i, c, 1);
    if (o.frame) {
      const q = edgeDistance(x, y, w, h) / short, X = Math.min(x, w - 1 - x) / short, Y = Math.min(y, h - 1 - y) / short; if (q < 0.034) over(b, i, A, 1); const on = (u) => Math.abs(q - u) < 0.0026; if (on(0.034) || Math.abs(q - 0.046) < 0.0014 || on(0.012)) { over(b, i, GOLD, 0.95); m = 0.8; }
      const R = Math.hypot(X - 0.046, Y - 0.046), aa = Math.atan2(Y - 0.046, X - 0.046); if (X > 0.046 && Y > 0.046 && R < 0.125) { const fan = (aa / (Math.PI / 2)) * 7, ff = Math.abs(fan - Math.round(fan)) * R * (Math.PI / 2) / 7, st = Math.floor(R / 0.0417); over(b, i, st === 1 ? A : lerp3(A, B, 0.8), 0.95); if (ff < 0.0018 || Math.abs(R - 0.0417) < 0.002 || Math.abs(R - 0.0833) < 0.002 || R > 0.1215) { over(b, i, GOLD, 0.96); m = 0.8; } }
    }
    hgt[i] = m; const gr = (hash(x, y, o.seed) - 0.5) * 9; b[i * 3] += gr; b[i * 3 + 1] += gr; b[i * 3 + 2] += gr;                                    // airbrush speckle
  }
  light(b, relief(gauss(hgt, w, h, 0.7), w, h, { depth: 1.4 }), 70 * o.gold);
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
