// Drawing surface for charts: a list of shapes that can be written as SVG or rasterised to a toolkit image.
// Text is measured and drawn from embedded glyph outlines, so a chart is identical in the browser and in Node.
import { parseColor } from '../utils.js';
import { regular, semibold } from './font.js';

const TAU = Math.PI * 2;
const f1 = (v) => (Math.round(v * 100) / 100).toString();

/** Path builder. Arcs become cubic curves, so every path is made of M, L, C, Q and Z only. */
export class Path {
  constructor() { this.c = []; }
  M(x, y) { this.c.push(['M', x, y]); return this; }
  L(x, y) { this.c.push(['L', x, y]); return this; }
  C(a, b, c, d, x, y) { this.c.push(['C', a, b, c, d, x, y]); return this; }
  Q(a, b, x, y) { this.c.push(['Q', a, b, x, y]); return this; }
  Z() { this.c.push(['Z']); return this; }
  /** Circular arc from angle a0 to a1 (radians, clockwise on screen). Joins to the current point with a line. */
  arc(cx, cy, r, a0, a1, move = !this.c.length) {
    const n = Math.max(1, Math.ceil(Math.abs(a1 - a0) / (Math.PI / 3))), d = (a1 - a0) / n, k = (4 / 3) * Math.tan(d / 4) * r;
    const p = (a) => [cx + r * Math.cos(a), cy + r * Math.sin(a)];
    let [x, y] = p(a0); this[move ? 'M' : 'L'](x, y);
    for (let i = 0; i < n; i++) {
      const a = a0 + d * i, b = a + d, [x2, y2] = p(b);
      this.C(x - k * Math.sin(a), y + k * Math.cos(a), x2 + k * Math.sin(b), y2 - k * Math.cos(b), x2, y2); x = x2; y = y2;
    }
    return this;
  }
  line(points, move = true) { points.forEach(([x, y], i) => (i || !move ? this.L(x, y) : this.M(x, y))); return this; }
  /** Smooth monotone curve through points ordered along x: never overshoots the data. */
  curve(points, move = true) {
    const n = points.length; if (n < 3) return this.line(points, move);
    const s = [], t = [];
    for (let i = 0; i < n - 1; i++) s.push((points[i + 1][1] - points[i][1]) / (points[i + 1][0] - points[i][0] || 1e-9));
    t[0] = s[0]; t[n - 1] = s[n - 2];
    for (let i = 1; i < n - 1; i++) t[i] = s[i - 1] * s[i] <= 0 ? 0 : (2 * s[i - 1] * s[i]) / (s[i - 1] + s[i]);
    this[move ? 'M' : 'L'](...points[0]);
    for (let i = 0; i < n - 1; i++) { const [x0, y0] = points[i], [x1, y1] = points[i + 1], h = (x1 - x0) / 3; this.C(x0 + h, y0 + h * t[i], x1 - h, y1 - h * t[i + 1], x1, y1); }
    return this;
  }
}
/** Ring sector (pie slice when r0 is 0). Angles in radians, 0 = 12 o'clock, clockwise. */
export function sector(cx, cy, r0, r1, a0, a1) {
  const q = Math.PI / 2, p = new Path().arc(cx, cy, r1, a0 - q, a1 - q);
  if (r0 > 0) p.arc(cx, cy, r0, a1 - q, a0 - q, false); else p.L(cx, cy);
  return p.Z();
}

// ---- text: "x_{i}", "10^{-3}" and "*italic*" are understood ----
function runs(str) {
  const out = []; let italic = false, buf = '', shift = 0;
  const flush = () => { if (buf) out.push({ text: buf, italic, shift }); buf = ''; };
  const s = String(str);
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (c === '\\' && i + 1 < s.length) buf += s[++i];
    else if (c === '*' && (italic || s.indexOf('*', i + 1) > 0)) { flush(); italic = !italic; }
    else if ((c === '_' || c === '^') && s[i + 1] === '{') {
      const e = s.indexOf('}', i); if (e < 0) { buf += c; continue; }
      flush(); shift = c === '_' ? -1 : 1; buf = s.slice(i + 2, e).replace(/^-/, '−'); flush(); shift = 0; i = e;
    } else buf += c;
  }
  flush(); return out;
}
const missing = (ch) => ch === '□' || ch === ' ' ? null : ch;
const glyph = (font, ch) => font[ch] || font[' '];
/** Width of a string in the chart font, in drawing units. */
export function textWidth(str, size = 11, weight = 400) {
  const font = weight >= 600 ? semibold : regular; let w = 0;
  for (const r of runs(str)) for (const ch of r.text) w += glyph(font, ch)[0] * size * (r.shift ? 0.7 : 1) / 1000;
  return w;
}
const glyphCache = new Map();
function glyphPath(font, ch) {
  const key = (font === semibold ? 'b' : 'r') + ch; let c = glyphCache.get(key);
  if (!c) {
    c = []; const re = /([MLQCZ])([^MLQCZ]*)/g; let m;
    while ((m = re.exec(glyph(font, ch)[1]))) c.push([m[1], ...(m[2] ? m[2].trim().split(' ').map(Number) : [])]);
    glyphCache.set(key, c);
  }
  return c;
}

/**
 * Collects shapes. Style keys: fill, stroke, width, dash [on, off], opacity, fillOpacity, cap ('round'), tip (hover text in SVG).
 * Coordinates are drawing units; the output scale is chosen when exporting.
 */
export class Scene {
  constructor(width, height, { background = '#ffffff' } = {}) { Object.assign(this, { width, height, background, items: [], lost: [], warnings: [], clipBox: null }); }
  warn(msg) { if (!this.warnings.includes(msg)) this.warnings.push(msg); }
  path(p, st = {}) { this.items.push({ t: 'p', c: p.c, clip: this.clipBox, ...st }); return this; }
  poly(points, st = {}) { return this.path(new Path().line(points).Z(), st); }
  line(points, st = {}) { return this.path(new Path().line(points), { fill: null, ...st }); }
  seg(x1, y1, x2, y2, st = {}) { return this.line([[x1, y1], [x2, y2]], st); }
  circle(x, y, r, st = {}) { this.items.push({ t: 'c', x, y, r, clip: this.clipBox, ...st }); return this; }
  /** Rectangle. r rounds all corners, or only one end when round = 'top' | 'bottom' | 'left' | 'right'. */
  rect(x, y, w, h, st = {}) {
    if (w < 0) { x += w; w = -w; } if (h < 0) { y += h; h = -h; }
    const r = Math.min(st.r || 0, w / 2, h / 2), p = new Path();
    if (!r) return this.path(p.M(x, y).L(x + w, y).L(x + w, y + h).L(x, y + h).Z(), st);
    const e = st.round, k = r * 0.4477, on = (a, b) => !e || e === a || e === b;
    on('top', 'left') ? p.M(x, y + r).C(x, y + k, x + k, y, x + r, y) : p.M(x, y);
    on('top', 'right') ? p.L(x + w - r, y).C(x + w - k, y, x + w, y + k, x + w, y + r) : p.L(x + w, y);
    on('bottom', 'right') ? p.L(x + w, y + h - r).C(x + w, y + h - k, x + w - k, y + h, x + w - r, y + h) : p.L(x + w, y + h);
    on('bottom', 'left') ? p.L(x + r, y + h).C(x + k, y + h, x, y + h - k, x, y + h - r) : p.L(x, y + h);
    return this.path(p.Z(), st);
  }
  /** Marker shapes: circle, square, diamond, triangle, down, cross, plus, star. r is the radius of a circle of similar area. */
  marker(shape, x, y, r, st = {}) {
    const a = (n, r1, r2 = r1, off = 0) => Array.from({ length: n }, (_, i) => { const t = (i / n) * TAU - Math.PI / 2 + off, q = i % 2 ? r2 : r1; return [x + q * Math.cos(t), y + q * Math.sin(t)]; });
    if (shape === 'square') return this.rect(x - r * 0.89, y - r * 0.89, r * 1.78, r * 1.78, st);
    if (shape === 'diamond') return this.poly(a(4, r * 1.25), st);
    if (shape === 'triangle') return this.poly(a(3, r * 1.4), st);
    if (shape === 'down') return this.poly(a(3, r * 1.4, r * 1.4, Math.PI), st);
    if (shape === 'star') return this.poly(a(10, r * 1.5, r * 0.65), st);
    if (shape === 'cross' || shape === 'plus') {
      const q = r * 0.95, c = { stroke: st.fill, width: Math.max(1.2, r * 0.5), fill: null, opacity: st.opacity, tip: st.tip }, p = new Path();
      return this.path(shape === 'plus' ? p.M(x - q, y).L(x + q, y).M(x, y - q).L(x, y + q) : p.M(x - q, y - q).L(x + q, y + q).M(x - q, y + q).L(x + q, y - q), c);
    }
    return this.circle(x, y, r, st);
  }
  /** Text. anchor start|middle|end, base: alphabetic|middle|top, rotate in degrees, halo = surface colour outline. */
  text(x, y, str, { size = 11, weight = 400, anchor = 'start', base = 'middle', rotate = 0, fill = '#222222', halo = null, opacity, tip } = {}) {
    if (str === undefined || str === null || str === '') return this;
    for (const r of runs(str)) for (const ch of r.text) if (missing(ch) && !regular[ch] && !this.lost.includes(ch)) { const say = () => `The built-in font has no ${this.lost.slice(0, 12).join(' ')}${this.lost.length > 12 ? ' and others' : ''}. Such letters show in SVG if the viewer has a font for them, and are blank in images.`, at = this.warnings.indexOf(say()); this.lost.push(ch); at < 0 ? this.warn(say()) : (this.warnings[at] = say()); }
    this.items.push({ t: 't', x, y, str: String(str), size, weight, anchor, base, rotate, fill, halo, opacity, tip, clip: this.clipBox }); return this;
  }
  /** Runs fn with drawing limited to a rectangle. */
  clip(box, fn) { const old = this.clipBox; this.clipBox = box; fn(); this.clipBox = old; return this; }
  /** Small raster (rows of '#rrggbb' or null) drawn as rectangles merged along each row. */
  grid(x, y, w, h, rows) {
    const ch = h / rows.length;
    rows.forEach((row, j) => {
      const cw = w / row.length;
      for (let i = 0, k; i < row.length; i = k) { for (k = i + 1; k < row.length && row[k] === row[i]; k++); if (row[i]) this.rect(x + i * cw, y + j * ch, (k - i) * cw + (k < row.length && row[k] ? 1 : 0), ch + (j < rows.length - 1 ? 1 : 0), { fill: row[i] }); }
    });
    return this;
  }
  toSVG({ mm = 0, outlines = false, transparent = false } = {}) { return svg(this, { mm, outlines, transparent }); }
  toImage({ scale = 2, transparent = false } = {}) { return raster(this, scale, transparent); }
}

function textLayout(it) {
  const font = it.weight >= 600 ? semibold : regular, w = textWidth(it.str, it.size, it.weight);
  let x = it.anchor === 'middle' ? -w / 2 : it.anchor === 'end' ? -w : 0;
  const y = it.base === 'middle' ? it.size * 0.36 : it.base === 'top' ? it.size * 0.75 : 0, out = [];
  for (const r of runs(it.str)) {
    const s = it.size * (r.shift ? 0.7 : 1), dy = y + (r.shift > 0 ? -it.size * 0.36 : r.shift < 0 ? it.size * 0.16 : 0), x0 = x, chars = [];
    for (const ch of r.text) { chars.push([ch, x]); x += glyph(font, ch)[0] * s / 1000; }
    out.push({ ...r, size: s, x: x0, y: dy, w: x - x0, chars });
  }
  return { font, runs: out };
}
/** Glyph outlines of a text item in page coordinates. */
function textPath(it) {
  const L = textLayout(it), a = (it.rotate * Math.PI) / 180, co = Math.cos(a), si = Math.sin(a), out = [];
  for (const r of L.runs) for (const [ch, x] of r.chars) for (const c of glyphPath(L.font, ch)) {
    const o = [c[0]];
    for (let i = 1; i < c.length; i += 2) { const gy = (c[i + 1] * r.size) / 1000, gx = x + (c[i] * r.size) / 1000 - (r.italic ? gy * 0.2 : 0), yy = r.y + gy; o.push(it.x + gx * co - yy * si, it.y + gx * si + yy * co); }
    out.push(o);
  }
  return out;
}

// ---- SVG ----
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const dOf = (c) => c.map((s) => s[0] + s.slice(1).map(f1).join(' ')).join('');
function svg(S, o) {
  const clips = new Map(), out = [];
  const clipId = (b) => { const k = [b.x, b.y, b.w, b.h].map(f1).join(','); if (!clips.has(k)) clips.set(k, `c${clips.size}`); return clips.get(k); };
  for (const it of S.items) {
    const tip = it.tip ? `<title>${esc(it.tip)}</title>` : '', cl = it.clip ? ` clip-path="url(#${clipId(it.clip)})"` : '', op = it.opacity !== undefined ? ` opacity="${it.opacity}"` : '';
    if (it.t === 't' && (!o.outlines || S.lost.some((ch) => it.str.includes(ch)))) {
      const tr = it.rotate ? ` transform="rotate(${f1(it.rotate)} ${f1(it.x)} ${f1(it.y)})"` : '';
      const halo = it.halo ? ` stroke="${it.halo}" stroke-width="3" stroke-linejoin="round" paint-order="stroke"` : '';
      const L = textLayout(it), sp = L.runs.length === 1 && !L.runs[0].italic && !L.runs[0].shift;
      const anchor = sp && it.anchor !== 'start' ? ` text-anchor="${it.anchor}"` : '';
      const body = sp ? esc(L.runs[0].text) : L.runs.map((r) => `<tspan x="${f1(it.x + r.x)}" y="${f1(it.y + r.y)}"${r.shift ? ` font-size="${f1(r.size)}"` : ''}${r.italic ? ' font-style="italic"' : ''}>${esc(r.text)}</tspan>`).join('');
      out.push(`<text x="${f1(it.x)}" y="${f1(it.y + L.runs[0].y)}" font-size="${f1(it.size)}"${it.weight >= 600 ? ' font-weight="600"' : ''} fill="${it.fill}"${anchor}${halo}${tr}${op}${cl}>${body}${tip}</text>`); continue;
    }
    const c = it.t === 't' ? textPath(it) : it.c, fill = it.fill ? ` fill="${it.fill}"` : ' fill="none"';
    const st = `${fill}${it.fillOpacity !== undefined ? ` fill-opacity="${it.fillOpacity}"` : ''}${it.stroke ? ` stroke="${it.stroke}" stroke-width="${f1(it.width || 1)}" stroke-linejoin="round"${it.cap ? ` stroke-linecap="${it.cap}"` : ''}${it.dash ? ` stroke-dasharray="${it.dash.join(' ')}"` : ''}` : ''}${op}${cl}`;
    out.push(it.t === 'c' ? `<circle cx="${f1(it.x)}" cy="${f1(it.y)}" r="${f1(it.r)}"${st}${tip ? `>${tip}</circle>` : '/>'}` : `<path d="${dOf(c)}"${st}${tip ? `>${tip}</path>` : '/>'}`);
  }
  const size = o.mm ? `width="${o.mm}mm" height="${f1((o.mm * S.height) / S.width)}mm"` : `width="${f1(S.width)}" height="${f1(S.height)}"`;
  const defs = clips.size ? `<defs>${[...clips].map(([k, id]) => { const [x, y, w, h] = k.split(','); return `<clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}"/></clipPath>`; }).join('')}</defs>` : '';
  return `<svg xmlns="http://www.w3.org/2000/svg" ${size} viewBox="0 0 ${f1(S.width)} ${f1(S.height)}" font-family="Inter, Arial, Helvetica, sans-serif" role="img"${S.title ? ` aria-label="${esc(S.title)}"` : ''}>${defs}${o.transparent ? '' : `<rect width="100%" height="100%" fill="${S.background}"/>`}\n${out.join('\n')}\n</svg>\n`;
}

// ---- raster: exact-area anti-aliasing with an accumulation buffer ----
function accLine(A, w, h, x0, y0, x1, y1) {
  if (y0 === y1) return;
  const dir = y0 < y1 ? 1 : -1; if (dir < 0) { [x0, x1] = [x1, x0]; [y0, y1] = [y1, y0]; }
  const dx = (x1 - x0) / (y1 - y0); let x = y0 < 0 ? x0 - y0 * dx : x0;
  for (let y = Math.max(0, Math.floor(y0)), ye = Math.min(h, Math.ceil(y1)); y < ye; y++) {
    const ls = y * w, dy = Math.min(y + 1, y1) - Math.max(y, y0), xn = x + dx * dy, d = dy * dir;
    let a = Math.min(Math.max(Math.min(x, xn), 0), w - 2), b = Math.min(Math.max(Math.max(x, xn), 0), w - 2);
    const af = Math.floor(a), bc = Math.ceil(b);
    if (bc <= af + 1) { const m = 0.5 * (a + b) - af; A[ls + af] += d - d * m; A[ls + af + 1] += d * m; }
    else {
      const s = 1 / (b - a), p = a - af, a0 = 0.5 * s * (1 - p) * (1 - p), q = b - bc + 1, am = 0.5 * s * q * q;
      A[ls + af] += d * a0;
      if (bc === af + 2) A[ls + af + 1] += d * (1 - a0 - am);
      else { const a1 = s * (1.5 - p); A[ls + af + 1] += d * (a1 - a0); for (let i = af + 2; i < bc - 1; i++) A[ls + i] += d * s; A[ls + bc - 1] += d * (1 - (a1 + (bc - af - 3) * s) - am); }
      A[ls + bc] += d * am;
    }
    x = xn;
  }
}
function flatten(c, k) {
  const subs = []; let cur = null, x = 0, y = 0;
  const steps = (...p) => { let L = 0; for (let i = 2; i < p.length; i += 2) L += Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]); return Math.min(48, Math.max(3, Math.ceil(Math.sqrt(L) * 1.3))); };
  for (const s of c) {
    const v = s.slice(1).map((n) => n * k);
    if (s[0] === 'M') { cur = { p: [v], closed: false }; subs.push(cur); [x, y] = v; }
    else if (s[0] === 'L') { cur.p.push(v); [x, y] = v; }
    else if (s[0] === 'Z') { cur.closed = true; [x, y] = cur.p[0]; }
    else if (s[0] === 'Q') { const n = steps(x, y, ...v); for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t; cur.p.push([u * u * x + 2 * u * t * v[0] + t * t * v[2], u * u * y + 2 * u * t * v[1] + t * t * v[3]]); } x = v[2]; y = v[3]; }
    else { const n = steps(x, y, ...v); for (let i = 1; i <= n; i++) { const t = i / n, u = 1 - t, a = u * u * u, b = 3 * u * u * t, e = 3 * u * t * t, f = t * t * t; cur.p.push([a * x + b * v[0] + e * v[2] + f * v[4], a * y + b * v[1] + e * v[3] + f * v[5]]); } x = v[4]; y = v[5]; }
  }
  return subs;
}
function dashed(p, dash) {
  const out = []; let on = true, left = dash[0], k = 0, cur = [p[0]];
  for (let i = 1; i < p.length; i++) {
    let [x, y] = p[i - 1]; const [x1, y1] = p[i]; let L = Math.hypot(x1 - x, y1 - y);
    while (L > left) { const t = left / L; x += (x1 - x) * t; y += (y1 - y) * t; L -= left; if (on) { cur.push([x, y]); out.push(cur); } on = !on; cur = [[x, y]]; k = (k + 1) % dash.length; left = dash[k]; }
    left -= L; if (on) cur.push([x1, y1]);
  }
  if (on && cur.length > 1) out.push(cur);
  return out;
}
const ngon = (x, y, r) => { const n = Math.max(8, Math.min(32, Math.ceil(r * 3))); return Array.from({ length: n }, (_, i) => [x + r * Math.cos((i / n) * TAU), y + r * Math.sin((i / n) * TAU)]); };
function strokePolys(subs, w, dash, cap) {
  const out = [], r = w / 2;
  for (const s of subs) for (const p of dash ? dashed(s.closed ? [...s.p, s.p[0]] : s.p, dash) : [s.closed ? [...s.p, s.p[0]] : s.p]) {
    for (let i = 1; i < p.length; i++) {
      const [x0, y0] = p[i - 1], [x1, y1] = p[i], L = Math.hypot(x1 - x0, y1 - y0); if (L < 1e-6) continue;
      const nx = ((y1 - y0) / L) * r, ny = (-(x1 - x0) / L) * r; out.push([[x0 + nx, y0 + ny], [x1 + nx, y1 + ny], [x1 - nx, y1 - ny], [x0 - nx, y0 - ny]]);
      if (r > 0.6 && (i < p.length - 1 || s.closed)) out.push(ngon(x1, y1, r));
    }
    if (cap === 'round' && p.length) out.push(ngon(...p[0], r), ngon(...p[p.length - 1], r));
  }
  return out;
}
function raster(S, k, transparent) {
  const W = Math.round(S.width * k), H = Math.round(S.height * k), D = new Uint8ClampedArray(W * H * 4), bg = parseColor(S.background);
  if (!transparent) for (let i = 0; i < D.length; i += 4) { D[i] = bg[0]; D[i + 1] = bg[1]; D[i + 2] = bg[2]; D[i + 3] = 255; }
  let A = new Float32Array(1 << 16);
  const fill = (polys, color, alpha, clip) => {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const p of polys) for (const [x, y] of p) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    const cx0 = clip ? Math.round(clip.x * k) : 0, cy0 = clip ? Math.round(clip.y * k) : 0, cx1 = clip ? Math.round((clip.x + clip.w) * k) : W, cy1 = clip ? Math.round((clip.y + clip.h) * k) : H;
    x0 = Math.max(cx0, 0, Math.floor(x0)); y0 = Math.max(cy0, 0, Math.floor(y0)); x1 = Math.min(cx1, W, Math.ceil(x1)); y1 = Math.min(cy1, H, Math.ceil(y1));
    if (!(x1 > x0 && y1 > y0)) return;
    const w = x1 - x0 + 2, h = y1 - y0; if (A.length < w * h) A = new Float32Array(w * h * 2); else A.fill(0, 0, w * h);
    for (const p of polys) for (let i = 0, j = p.length - 1; i < p.length; j = i++) accLine(A, w, h, p[j][0] - x0, p[j][1] - y0, p[i][0] - x0, p[i][1] - y0);
    const [r, g, b] = parseColor(color);
    for (let y = 0; y < h; y++) for (let x = 0, acc = 0, i = ((y + y0) * W + x0) * 4; x < w - 2; x++, i += 4) {
      acc += A[y * w + x]; const a = Math.min(1, Math.abs(acc)) * alpha; if (a < 0.003) continue;
      const da = D[i + 3] / 255, oa = a + da * (1 - a), q = a / oa;
      D[i] += (r - D[i]) * q; D[i + 1] += (g - D[i + 1]) * q; D[i + 2] += (b - D[i + 2]) * q; D[i + 3] = oa * 255;
    }
  };
  for (const it of S.items) {
    const op = it.opacity ?? 1;
    if (it.t === 't') {
      const polys = flatten(textPath(it), k).map((s) => s.p);
      if (it.halo) fill(strokePolys(polys.map((p) => ({ p, closed: true })), 3 * k), it.halo, op, it.clip);
      fill(polys, it.fill, op, it.clip); continue;
    }
    const subs = it.t === 'c' ? [{ p: ngon(it.x * k, it.y * k, it.r * k * 1.004), closed: true }] : flatten(it.c, k);
    if (it.fill) fill(subs.map((s) => s.p), it.fill, op * (it.fillOpacity ?? 1), it.clip);
    if (it.stroke) fill(strokePolys(subs, (it.width || 1) * k, it.dash?.map((d) => d * k), it.cap), it.stroke, op, it.clip);
  }
  return { width: W, height: H, data: D };
}
