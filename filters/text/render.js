// The text renderer: renderText makes a transparent (or backed) picture of a string; drawText sets it onto a picture.
// Both return the same { width, height, data: RGBA } images the filters take.
import { parseColor, rng, luma } from '../utils.js';
import { solid, blend } from '../compose.js';
import { fitCover } from '../layout.js';
import { layout, cleanText, isCJK } from './layout.js';
import { rasterizer, flattenPath } from './raster.js';
import { styles, makeSurface } from './styles.js';
import { resolveFonts, loadBundledFont, bundledFonts, fallbackFonts, loadedFont } from './fonts.js';

const MAX_PIXELS = 36e6;
const styleOf = (name) => { const s = styles[name]; if (!s) throw new Error(`Unknown text style "${name}". Available: ${Object.keys(styles).join(', ')}`); return s; };
const defaultWriting = (style, text) => (style.vertical && [...text].filter(isCJK).length * 2 > [...text].length ? 'vertical' : 'horizontal');

/**
 * The faces to set `text` with: the style's own (or the first of its alternates that has every Chinese and
 * Japanese character, so one line is not written with two brushes), then fallbacks for whatever that lacks.
 * `get(id)` returns a font or null.
 */
function chainFrom(text, def, fallback, get) {
  const needed = [...new Set(text)].filter((c) => c.trim() && c !== '\u200b').map((c) => c.codePointAt(0));
  const eastAsian = needed.filter((cp) => isCJK(String.fromCodePoint(cp)));
  const faces = [def.font, ...(def.alternates || [])];
  const pick = faces.map(get).find((f) => f && eastAsian.every((cp) => f.has(cp))) || resolveFonts(def.font)[0];
  const chain = [pick];
  for (const id of fallback) {
    if (needed.every((cp) => chain.some((f) => f.has(cp)))) break;
    const extra = get(id);
    if (extra && needed.some((cp) => extra.has(cp) && !chain.some((f) => f.has(cp)))) chain.push(extra);
  }
  return chain;
}

/**
 * Loads everything renderText(text, options) will need: the chosen font (or the style's own) and, if it lacks
 * some of the characters, fallback fonts. Returns the chain; pass it on as options.font, or leave font out and
 * renderText picks the same faces from what is loaded.
 */
export async function prepareFonts(input, { style = 'plain', font = null, fallback = fallbackFonts } = {}) {
  const def = styleOf(style), text = cleanText(input), chars = [...new Set(text)].filter((c) => c.trim() && c !== '\u200b');
  if (!font) {
    // load only as far as needed: alternates until one covers the Chinese, fallbacks until nothing is missing
    for (const id of [def.font, ...(def.alternates || [])]) { const f = await loadBundledFont(id); if (chars.filter(isCJK).every((c) => f.has(c.codePointAt(0)))) break; }
    for (const id of fallback) {
      const chain = chainFrom(text, def, fallback, loadedFont);
      if (chars.every((c) => chain.some((f) => f.has(c.codePointAt(0))))) break;
      await loadBundledFont(id);
    }
    return chainFrom(text, def, fallback, loadedFont);
  }
  const chain = [];
  for (const f of [font].flat()) chain.push(typeof f === 'string' && bundledFonts[f] ? await loadBundledFont(f) : resolveFonts(f)[0]);
  for (const id of fallback) {
    if (chars.every((c) => chain.some((f) => f.has(c.codePointAt(0))))) break;
    const extra = await loadBundledFont(id);
    if (chars.some((c) => extra.has(c.codePointAt(0)) && !chain.some((f) => f.has(c.codePointAt(0))))) chain.push(extra);
  }
  return chain;
}

/** Curve, wave and jitter move and turn whole glyphs after layout. */
function bend(glyphs, block, size, { curve = 0, wave = 0, jitter = 0, seed = 1, vertical }) {
  if (!curve && !wave && !jitter) return;
  const R = rng(seed + 11), turn = (a, x, y) => [Math.cos(a) * x - Math.sin(a) * y, Math.sin(a) * x + Math.cos(a) * y];
  const radius = curve ? block.width / ((curve * Math.PI) / 180) : 0, mid = block.width / 2;
  for (const g of glyphs) {
    const local = [g.advance / 2, 0];
    let [ox, oy] = turn(g.rotate, ...local), cx = g.x + ox, cy = g.y + oy, angle = g.rotate;
    if (curve && !vertical) { const a = (cx - mid) / radius; cx = mid + radius * Math.sin(a); cy += radius * (1 - Math.cos(a)); angle += a; }
    if (wave && !vertical) { const k = 1 / (size * 0.9); angle += Math.atan(Math.cos(cx * k) * wave * 0.22 * size * k); cy += Math.sin(cx * k) * wave * 0.22 * size; }
    if (jitter) { angle += (R() - 0.5) * 0.45 * jitter; cx += (R() - 0.5) * 0.05 * size * jitter; cy += (R() - 0.5) * 0.18 * size * jitter; }
    [ox, oy] = turn(angle, ...local);
    g.x = cx - ox; g.y = cy - oy; g.rotate = angle;
  }
}

/** One glyph as polygons in block coordinates. Characters no font has become an open box. */
function outline(g) {
  const cos = Math.cos(g.rotate), sin = Math.sin(g.rotate), place = (lx, ly) => [g.x + cos * lx - sin * ly, g.y + sin * lx + cos * ly];
  if (g.missing) {
    const l = g.advance * 0.1, r = g.advance * 0.9, t = -0.72 * g.size, b = 0.02 * g.size, e = Math.max(1, g.size * 0.05);
    return [[[l, t], [r, t], [r, b], [l, b]], [[l + e, t + e], [l + e, b - e], [r - e, b - e], [r - e, t + e]]].map((p) => p.map(([x, y]) => place(x, y)));
  }
  const k = g.size / g.font.unitsPerEm;
  return flattenPath(g.font.path(g.gid), (fx, fy) => place(fx * k, -fy * k));
}

export const textShapes = ['circle', 'diamond', 'triangle'];

/**
 * Line positions for text set inside a shape that fills a w x h box, with lines `step` apart. `shape` is a name,
 * a picture whose opaque part is the shape, or (u0, u1) => [left, right] giving, as shares of the width, what is
 * open between the heights u0 and u1 (shares of the height).
 */
function shapeSpans(shape, w, h, step) {
  const count = Math.floor(h / step), top = (h - count * step) / 2;
  let across;
  if (typeof shape === 'function') across = shape;
  else if (textShapes.includes(shape)) across = (u0, u1) => {
    const m = Math.max(Math.abs(2 * u0 - 1), Math.abs(2 * u1 - 1));
    const half = shape === 'circle' ? Math.sqrt(Math.max(0, 1 - m * m)) / 2 : shape === 'diamond' ? Math.max(0, 1 - m) / 2 : u0 / 2;
    return [0.5 - half, 0.5 + half];
  };
  else if (shape?.data && shape.width) across = (u0, u1) => {
    // the picture keeps its proportions; per line, the widest stretch that is solid from top to bottom of the line
    const k = Math.min(w / shape.width, h / shape.height), ox = (w - shape.width * k) / 2, oy = (h - shape.height * k) / 2;
    const y0 = Math.floor((u0 * h - oy) / k), y1 = Math.ceil((u1 * h - oy) / k);
    if (y0 < 0 || y1 > shape.height) return null;
    let best = 0, from = 0, run = 0;
    for (let x = 0; x < shape.width; x++) {
      let solid = true;
      for (let y = y0; y < y1 && solid; y++) solid = shape.data[(y * shape.width + x) * 4 + 3] > 127;
      run = solid ? run + 1 : 0;
      if (run > best) { best = run; from = x - run + 1; }
    }
    return best ? [(ox + from * k) / w, (ox + (from + best) * k) / w] : null;
  };
  else throw new Error(`Unknown shape. Use ${textShapes.join(', ')}, a picture with transparency, or a function`);
  const spans = (n) => {
    if (n >= count) return null;
    const open = across((top + (n + 0.12) * step) / h, (top + (n + 0.88) * step) / h);
    return open ? { x: open[0] * w, width: Math.max(0, open[1] - open[0]) * w } : { x: 0, width: 0 };
  };
  return { spans, top };
}

/** The largest type size at which the laid-out text fits inside width x height (0 = unlimited) or inside `shape`. */
function fitSize(text, o, width, height, pad, wrap, shape) {
  const fits = (size) => {
    const p = o.padding ?? pad * size, w = width ? width - 2 * p : Infinity, h = height ? height - 2 * p : Infinity, vertical = o.writing === 'vertical', limit = vertical ? h : w;
    if (w <= 0 || h <= 0) return false;
    if (shape) { const b = layout(text, { ...o, size, maxLength: w, spans: shapeSpans(shape, w, h, size * o.lineHeight).spans }); return !b.split && !b.overflow; }
    const block = layout(text, { ...o, size, maxLength: wrap && limit !== Infinity ? limit : 0 });
    return !block.split && !block.overflow && block.width <= w + 0.5 && block.height <= h + 0.5;
  };
  let lo = 4, hi = Math.max(8, Math.min(width || 4096, height || 4096) * 1.4);
  for (let i = 0; i < 14 && hi - lo > 0.5; i++) { const mid = (lo + hi) / 2; if (fits(mid)) lo = mid; else hi = mid; }
  return lo;
}

/**
 * Renders a string (or UTF-8 bytes).
 *   style        one of listStyles(); font: id, parsed font or list (default: the style's own). Load fonts first.
 *   colors       replace the style's colours, in order; color replaces just the first
 *   size         type size in px (default 96, or as large as fits when width/height are given)
 *   width,height canvas size; left out, the canvas hugs the lettering
 *   align        left|center|right; valign top|middle|bottom; wrap; maxWidth (line length, px)
 *   writing      horizontal|vertical (columns right to left)
 *   lineAlign    start|center|end: how lines sit against each other (default: follows align; columns start at the top)
 *   letterSpacing (em), lineHeight (x size), curve (degrees of arc), wave, jitter, seed
 *   balance      even out wrapped lines (default true)
 *   shape        set the text inside 'circle'|'diamond'|'triangle', the opaque part of a picture, or a function
 *                (u0, u1) => [left, right]; the type is sized to fill it (width and height default to 1000)
 *   background   colour or image; 'transparent' or null for none (default: the style's own, if it has one)
 *   picture      image seen through the letters of the "window" style
 *   missing      'box' (default) | 'skip' | 'error' for characters no font has
 * Returns { width, height, data, info: { size, lines, missing, bounds, writing, overflow } }.
 */
export function renderText(input, options = {}) {
  const { style = 'plain', font = null, colors = null, color = null, seed = 1, width = 0, height = 0, size = 0, padding, align = 'center', valign = 'middle', wrap = true, maxWidth = 0, shape = null,
    letterSpacing = 0, lineHeight, curve = 0, wave = 0, jitter = 0, ligatures = true, features = [], balance = true, background, picture = null, missing = 'box' } = options;
  const def = styleOf(style), given = cleanText(input), writing = shape ? 'horizontal' : options.writing || defaultWriting(def, given), vertical = writing === 'vertical';
  const text = def.arrange && vertical ? def.arrange(given) : given;
  const fonts = font ? resolveFonts(font) : chainFrom(text, def, fallbackFonts, loadedFont);
  for (const [name, v] of Object.entries({ curve, wave, jitter })) if (!Number.isFinite(v)) throw new Error(`${name} must be a number`);
  const o = { fonts, writing, letterSpacing, lineHeight: lineHeight || (vertical ? 1.3 : 1.2), ligatures, features, balance, padding, align: options.lineAlign || (vertical ? 'start' : align === 'left' ? 'start' : align === 'right' ? 'end' : 'center') };
  if (shape && options.writing === 'vertical') throw new Error('Shaped text is set horizontally');
  const boxW = shape ? width || 1000 : width, boxH = shape ? height || 1000 : height;
  const px = size || (boxW || boxH ? fitSize(text, o, boxW, boxH, def.pad + (curve || wave || jitter ? 0.15 : 0), wrap && !curve, shape) : 96);
  const pad = padding ?? def.pad * px, room = vertical ? height : width;
  const set = shape ? shapeSpans(shape, boxW - 2 * pad, boxH - 2 * pad, px * o.lineHeight) : null;
  const block = layout(text, { ...o, size: px, spans: set?.spans, maxLength: set ? boxW - 2 * pad : maxWidth || (wrap && size && room ? Math.max(px, room - 2 * pad) : wrap && !size && room ? room - 2 * pad : 0) });
  if (block.missing.length && missing === 'error') throw new Error(`No font has: ${block.missing.join(' ')}`);
  const glyphs = missing === 'skip' ? block.glyphs.filter((g) => !g.missing) : block.glyphs;
  bend(glyphs, block, px, { curve, wave, jitter, seed, vertical });

  const shapes = glyphs.map((g) => {
    const polys = outline(g);
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const p of polys) for (const [x, y] of p) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    return { polys, x0, y0, x1, y1 };
  }).filter((s) => s.x1 > s.x0 && s.y1 > s.y0);
  const ink = shapes.reduce((b, s) => ({ x0: Math.min(b.x0, s.x0), y0: Math.min(b.y0, s.y0), x1: Math.max(b.x1, s.x1), y1: Math.max(b.y1, s.y1) }), { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity });
  if (!shapes.length) Object.assign(ink, { x0: 0, y0: 0, x1: 0, y1: 0 });
  const W = Math.round(boxW || Math.max(1, Math.ceil(ink.x1 - ink.x0 + 2 * pad))), H = Math.round(boxH || Math.max(1, Math.ceil(ink.y1 - ink.y0 + 2 * pad)));
  if (!(W >= 1 && H >= 1 && W * H <= MAX_PIXELS)) throw new Error(`Canvas of ${W}x${H} is too large: give a smaller size, or width and height`);
  // shaped text stays where the shape put it
  const dx = set ? pad : align === 'left' ? pad - ink.x0 : align === 'right' ? W - pad - ink.x1 : (W - ink.x0 - ink.x1) / 2;
  const dy = set ? pad + set.top : valign === 'top' ? pad - ink.y0 : valign === 'bottom' ? H - pad - ink.y1 : (H - ink.y0 - ink.y1) / 2;

  const mask = new Float32Array(W * H);
  for (const s of shapes) {
    const left = Math.max(0, Math.floor(s.x0 + dx) - 1), top = Math.max(0, Math.floor(s.y0 + dy) - 1), w = Math.min(W, Math.ceil(s.x1 + dx) + 1) - left, h = Math.min(H, Math.ceil(s.y1 + dy) + 1) - top;
    if (w <= 0 || h <= 0) continue;
    const r = rasterizer(w, h);
    for (const p of s.polys) for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; r.line(a[0] + dx - left, a[1] + dy - top, b[0] + dx - left, b[1] + dy - top); }
    const cov = r.finish();
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const v = cov[y * w + x]; if (v) { const i = (y + top) * W + x + left; mask[i] += v * (1 - mask[i]); } }
  }

  const bounds = { x0: ink.x0 + dx, y0: ink.y0 + dy, x1: ink.x1 + dx, y1: ink.y1 + dy };
  const palette = def.colors.map((c, i) => (i === 0 && color ? color : colors?.[i] || c));
  palette.forEach(parseColor);
  const surface = makeSurface(W, H, mask);
  if (shapes.length) def.paint({ s: surface, em: px, colors: palette, seed, bounds, picture });
  let out = surface.image();
  const ground = background === undefined ? def.background : background;
  if (ground && ground !== 'transparent') out = blend(typeof ground === 'object' && ground.data ? fitCover(ground, W, H) : solid(W, H, ground), out);
  out.info = { size: px, lines: block.lines, missing: block.missing, bounds, writing, overflow: block.overflow };
  return out;
}

const PLACES = { center: [0.5, 0.5], top: [0.5, 0], bottom: [0.5, 1], left: [0, 0.5], right: [1, 0.5], 'top-left': [0, 0], 'top-right': [1, 0], 'bottom-left': [0, 1], 'bottom-right': [1, 1] };

/**
 * Sets lettering onto a picture and returns a new picture. Takes renderText's options, plus:
 *   position  center|top|bottom|left|right|top-left|top-right|bottom-left|bottom-right
 *   box       { x, y, width, height } in pixels, instead of position
 *   boxWidth, boxHeight  share of the picture the lettering may fill (the type is sized to fit, unless size is set)
 *   margin    space kept from the edges, as a share of the shorter side
 *   mode, opacity        blend mode (see compose.js) and strength
 *   color: 'auto'        black or white, whichever reads better where the text goes
 */
export function drawText(img, input, options = {}) {
  const { position = 'center', box = null, margin = 0.06, mode = 'normal', opacity = 1, ...rest } = options;
  const place = PLACES[position];
  if (!place) throw new Error(`Unknown position "${position}". Use ${Object.keys(PLACES).join(', ')}`);
  const def = styleOf(rest.style || 'plain'), vertical = (rest.writing || defaultWriting(def, cleanText(input))) === 'vertical';
  const edge = Math.round(Math.min(img.width, img.height) * margin), innerW = img.width - 2 * edge, innerH = img.height - 2 * edge;
  const { boxWidth = vertical ? 0.45 : 0.9, boxHeight = vertical ? 0.9 : 0.4, ...text } = rest;
  const bw = Math.max(8, Math.round(box?.width ?? innerW * boxWidth)), bh = Math.max(8, Math.round(box?.height ?? innerH * boxHeight));
  const x = Math.round(box?.x ?? edge + (innerW - bw) * place[0]), y = Math.round(box?.y ?? edge + (innerH - bh) * place[1]);
  const align = text.align || (place[0] === 0 ? 'left' : place[0] === 1 ? 'right' : 'center'), valign = text.valign || (place[1] === 0 ? 'top' : place[1] === 1 ? 'bottom' : 'middle');
  if (text.color === 'auto') {
    let sum = 0, n = 0;
    for (let v = Math.max(0, y); v < Math.min(img.height, y + bh); v += 4) for (let u = Math.max(0, x); u < Math.min(img.width, x + bw); u += 4) { const j = (v * img.width + u) * 4; sum += luma(img.data[j], img.data[j + 1], img.data[j + 2]); n++; }
    text.color = n && sum / n < 140 ? '#ffffff' : '#111111';
  }
  const layer = renderText(input, { background: 'transparent', ...text, width: bw, height: bh, align, valign });
  const out = blend(img, layer, { x, y, mode, opacity });
  out.info = { ...layer.info, box: { x, y, width: bw, height: bh } };
  return out;
}

