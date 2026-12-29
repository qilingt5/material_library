import { clamp, makeNoise, parseColor } from '../utils.js';
import { flatten, fromBuf, newBuf, over, stain, tone, crispen, gauss, text, paperGrain, hash, retone, at3, blurBuf, saturate, lerp3, withLuma, GLYPHS } from '../artkit.js';

export const name = 'asciiArt';
export const description = 'Text-mode art: every cell of the picture is typed as the character whose shape and weight fit it best. mode: terminal (glowing phosphor), ansi (coloured) or typewriter (inked ribbon with overstrikes on paper).';
export const defaults = { mode: 'terminal', columns: 96, tint: '#7dffa0', glow: 1, seed: 76 };

const G = [...new Set([...(typeof GLYPHS === 'string' ? GLYPHS : GLYPHS.join(''))])], ZX = 3, ZY = 4;

export function apply(img, options = {}) {
  const o = { ...defaults, ...options };
  img = flatten(img);
  if (!['terminal', 'ansi', 'typewriter'].includes(o.mode)) throw new Error(`Unknown mode "${o.mode}". Use terminal, ansi or typewriter`);
  const { width: w, height: h } = img, short = Math.min(w, h), typed = o.mode === 'typewriter', noise = makeNoise(o.seed, 256), cw = Math.max(5, w / o.columns), ch = cw * 1.55, nx = Math.ceil(w / cw), ny = Math.ceil(h / ch), t = crispen(tone(img, { median: typed ? 0.55 : 0.46 }), w, h, short / 9, 1), size = cw * 1.02, weight = Math.max(0.8, cw * (typed ? 0.17 : 0.19)), GW = Math.ceil(cw), GH = Math.ceil(ch);
  // render every glyph once, then describe it by its coverage in a 3x4 grid
  const masks = [' ', ...G.filter((c) => c !== ' ')].map((c) => { const m = new Float32Array(GW * GH); if (c !== ' ') text(GW, GH, c, cw * 0.15, ch * 0.16, size, weight, (i, a) => { m[i] = Math.max(m[i], a); }); const z = new Float32Array(ZX * ZY), q = new Float32Array(ZX * ZY); for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { const k = Math.min(ZY - 1, Math.floor(y * ZY / GH)) * ZX + Math.min(ZX - 1, Math.floor(x * ZX / GW)); z[k] += m[y * GW + x]; q[k]++; } for (let k = 0; k < z.length; k++) z[k] /= q[k] || 1; return { m, z }; });
  // a second strike of # over X, M over W gives the darkest cells their weight
  const heavy = masks.map((a) => a.z.reduce((p, c) => p + c, 0) / (ZX * ZY)), top = Math.max(...heavy), dense = heavy.map((v, k) => [v, k]).sort((p, q) => q[0] - p[0]).slice(0, 5).map((v) => v[1]), src = o.mode === 'ansi' ? blurBuf(retone(img, t, 1.6), w, h, cw / 3) : null, grain = typed ? paperGrain(w, h, o.seed, 1.4) : null, b = newBuf(w, h, typed ? [240, 233, 214] : [6, 10, 9]), tint = parseColor(o.tint);
  if (typed) for (let i = 0; i < w * h; i++) { const g = (grain[i] - 0.5) * 16; b[i * 3] += g; b[i * 3 + 1] += g; b[i * 3 + 2] += g; }
  for (let gy = 0; gy < ny; gy++) for (let gx = 0; gx < nx; gx++) {
    const x0 = Math.round(gx * cw), y0 = Math.round(gy * ch), want = new Float32Array(ZX * ZY); let mean = 0; for (let k = 0; k < want.length; k++) { const sx = clamp(Math.floor(x0 + ((k % ZX) + 0.5) * cw / ZX), 0, w - 1), sy = clamp(Math.floor(y0 + (((k / ZX) | 0) + 0.5) * ch / ZY), 0, h - 1), v = t[sy * w + sx]; want[k] = (typed ? 1 - v : v) * top * 1.12; mean += want[k] / want.length; }
    let best = Infinity, g = 0; for (let k = 0; k < masks.length; k++) { let d = (mean - heavy[k]) ** 2 * 14; for (let q = 0; q < want.length; q++) d += (want[q] - masks[k].z[q]) ** 2; d *= 1 + 0.12 * hash(gx + o.seed, gy, k); if (d < best) { best = d; g = k; } }
    const strikes = [g]; if (mean > top * 0.74) strikes.push(dense[Math.floor(hash(gx + o.seed, gy, 3) * dense.length)]); if (typed && mean > top * 0.94) strikes.push(dense[Math.floor(hash(gx, gy, 5) * dense.length)]);
    const l = clamp(mean / top, 0, 1), c = src ? withLuma(saturate(at3(src, clamp(Math.round(y0 + ch / 2), 0, h - 1) * w + clamp(Math.round(x0 + cw / 2), 0, w - 1)), 1.3), 60 + 190 * l) : typed ? [30, 28, 38] : lerp3(tint.map((v) => v * 0.42), tint, 0.25 + 0.75 * l), press = typed ? 0.72 + 0.3 * hash(gx, gy, 9) : 1, jig = typed ? Math.round((hash(gx, gy, 6) - 0.5) * cw * 0.13) : 0;
    strikes.forEach((s, q) => { const m = masks[s].m, ox = x0 + (q && typed ? Math.round(cw * 0.08) : 0), oy = y0 + jig; for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) { const a = m[y * GW + x]; if (a <= 0) continue; const px = ox + x, py = oy + y; if (px < 0 || py < 0 || px >= w || py >= h) continue; const i = py * w + px; if (typed) stain(b, i, c, a * press * (0.75 + 0.4 * noise(px / 1.7, py / 1.7))); else over(b, i, c, a); } });
  }
  if (!typed) { const lines = Math.max(2, Math.round(ch / 6)); for (let z = 0; z < 3; z++) { const p = new Float32Array(w * h); for (let i = 0; i < p.length; i++) p[i] = b[i * 3 + z]; const q = gauss(p, w, h, cw * 0.55), r = gauss(p, w, h, cw * 3); for (let i = 0; i < p.length; i++) b[i * 3 + z] = (p[i] + (q[i] * 0.55 + r[i] * 0.28) * o.glow) * ((((i / w) | 0) % lines) === 0 ? 0.86 : 1); } }
  return fromBuf(b, w, h);
}

export default { name, description, defaults, apply };
