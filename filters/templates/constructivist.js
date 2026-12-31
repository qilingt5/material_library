// The constructivist poster as a reusable template family: raw paper, black / pink / silver grey, geometric cuts, sticker outline,
// line and dot screens. A recipe names one value on each of four axes, so every output can be described, repeated and compared:
//
//   renderTemplate(photo, 'g02-c05-t01-p04', { width: 1200, height: 1500 })
//   planSet({ count: 8, seed: 1 })  ->  eight recipes that differ as much as possible, always the same ones for a seed
//
//   geometry g..     what is drawn around the subject
//   composition c..  poster angle, placing, size, slices, screen strength
//   texture t..      how the ink sits on the paper
//   palette p..      which of the four site colours does which job
import { apply as constructivism, slice, maskBackdrop, CLASSIC } from '../movements/constructivism.js';
import { hash } from '../artkit.js';
import { parseColor } from '../utils.js';
import { analyzeSubject, stage, subjectTypes } from './subject.js';

export const VERSION = 1;
export { analyzeSubject, subjectTypes };

// ---- palette ----

/** The four colours of the site rule. Paper may move between #e5e5e5 and #ececec, the range given for the style. */
export const SITE = { pink: '#FF4674', ink: '#141414', paper: '#e6e6e6', silver: '#949494' };
const { pink, ink, paper, silver } = SITE, LIGHT = '#ececec';

/** Slots: paper ground, `red` lead shapes, `second` support shapes, `line` black-slot shapes, `ink` + `backing` the subject. */
export const palettes = {
  p01: { name: 'paper', label: 'Pink and black on silver-grey paper (the baseline)', colors: { paper, red: pink, ink, second: silver, backing: LIGHT, line: ink } },
  p02: { name: 'black-lead', label: 'Black shapes lead, pink supports and outlines the subject', colors: { paper, red: ink, ink, second: pink, backing: LIGHT, line: pink, outlineColor: pink } },
  p03: { name: 'pink-ground', label: 'Printed on pink', colors: { paper: pink, red: LIGHT, ink, second: ink, backing: LIGHT, line: ink } },
  p04: { name: 'black-ground', label: 'Printed on black', colors: { paper: ink, red: pink, ink, second: silver, backing: LIGHT, line: LIGHT } },
  p05: { name: 'silver-ground', label: 'Printed on silver grey', colors: { paper: silver, red: pink, ink, second: LIGHT, backing: LIGHT, line: ink } },
  p06: { name: 'pink-subject', label: 'The subject itself on pink paper', colors: { paper, red: ink, ink, second: silver, backing: pink, line: ink, outlineColor: LIGHT } },
  // outside the site rule: only with allowOffPalette
  x01: { name: 'revolution-red', label: 'Historic red, black and cream', offPalette: true, colors: { paper: '#ecdfc3', red: '#c9281c', ink: '#17130f', second: '#8f8a7c', backing: '#f6ecd4', line: '#17130f' } },
  x02: { name: 'cobalt', label: 'Cobalt duotone', offPalette: true, colors: { paper: '#e9eaec', red: '#1f4fd8', ink: '#101525', second: '#8f96a3', backing: '#f1f2f4', line: '#101525' } },
  x03: { name: 'signal-yellow', label: 'Yellow and black, for warnings', offPalette: true, colors: { paper: '#e8e8e4', red: '#ffc61a', ink: '#141414', second: '#96948c', backing: '#f0f0ec', line: '#141414' } },
};

const isSite = (hex) => { const [r, g, b] = parseColor(hex); return [pink, ink, silver].some((c) => c.toLowerCase() === hex.toLowerCase()) || (r === g && g === b && r >= 0xe5 && r <= 0xec); };
export const onSitePalette = (colors) => Object.values(colors).every(isSite);

// ---- geometry ----

const beam = (at, width, ink, more = {}) => ({ type: 'beam', at, width, ink, ...more }), F = { layer: 'front' };
export const geometries = {
  g01: { name: 'classic', label: 'Disc, beams and seven stripes (the baseline layout)', shapes: CLASSIC },
  g02: { name: 'wedge', label: 'One huge wedge driven through the sheet', shapes: [
    { type: 'disc', x: 0.26, y: -0.2, r: 0.32, ink: 'second' }, { type: 'wedge', along: -0.66, length: 3, spread: 2.5, turn: 180, ink: 'red' },
    { type: 'stripes', at: -0.62, count: 6, gap: 0.055, width: 0.024, from: -0.12, stagger: 0, lead: 0.09, ink: 'ink' }, beam(0.36, 0.09, 'second', { from: 0.2 }), beam(0.49, 0.03, 'ink', { from: 0.1, ...F }), beam(0.545, 0.012, 'ink', { from: 0.1, ...F })] },
  g03: { name: 'target', label: 'Concentric rings', shapes: [
    { type: 'ring', r: 0.3, count: 5, gap: 0.12, width: 0.062, ink: 'red' }, beam(0.47, 0.05, 'ink', { from: -0.1 }), beam(-0.5, 0.03, 'second'), beam(0.4, 0.05, 'red', { to: -0.12, ...F }), beam(0.455, 0.012, 'ink', { to: -0.12, ...F })] },
  g04: { name: 'rays', label: 'Rays bursting from behind the subject', shapes: [
    { type: 'rays', count: 14, duty: 0.5, inner: 0.1, ink: 'red' }, { type: 'disc', r: 0.36, ink: 'second' }, { type: 'ring', r: 0.4, width: 0.02, ink: 'ink' }, beam(0.45, 0.07, 'ink', { from: -0.02, ...F }), beam(0.51, 0.018, 'red', { from: -0.02, ...F })] },
  g05: { name: 'half-sheet', label: 'The sheet split along the diagonal, half disc against it', shapes: [
    beam(1.5, 3, 'red'), { type: 'half', r: 0.42, turn: 0, ink: 'ink' }, { type: 'stripes', at: 0.1, count: 4, gap: 0.05, width: 0.02, from: 0.34, ink: 'paper' }, beam(-0.52, 0.03, 'second'), beam(0, 0.016, 'ink')] },
  g06: { name: 'ladder', label: 'A stair of bars', shapes: [
    { type: 'stripes', at: -0.52, count: 8, gap: 0.15, width: 0.085, from: -1.1, lead: 0.13, ink: 'red' }, { type: 'stripes', at: -0.445, count: 8, gap: 0.15, width: 0.014, from: -1.1, lead: 0.13, ink: 'ink' }, beam(0.42, 0.06, 'ink', { to: 0.02, ...F })] },
  g07: { name: 'chevrons', label: 'Arrowheads pointing along the beam', shapes: [
    { type: 'chevrons', x: 0, y: 0, count: 5, gap: 0.2, width: 0.1, reach: 1.4, turn: 0, ink: 'red' }, { type: 'chevrons', x: 0, y: 0, count: 2, gap: 0.09, width: 0.035, reach: 1.4, turn: 180, ink: 'ink' }, beam(-0.52, 0.03, 'second'), beam(0.47, 0.055, 'ink', { from: 0.1, ...F })] },
  g08: { name: 'twin-discs', label: 'Two discs and a crossing line', shapes: [
    { type: 'disc', x: 0.3, y: -0.22, r: 0.3, ink: 'red' }, { type: 'disc', x: -0.33, y: 0.24, r: 0.24, ink: 'ink' }, { type: 'ring', x: -0.33, y: 0.24, r: 0.275, width: 0.014, ink: 'second' }, beam(0, 0.018, 'ink', { turn: 0 }), beam(0.06, 0.04, 'second'), { type: 'disc', x: 0.36, y: 0.34, r: 0.055, ink: 'red', ...F }] },
  g09: { name: 'dot-field', label: 'A field of halftone dots fading across the sheet', shapes: [
    { type: 'dots', x: -0.62, y: 0, canvas: true, rot: 0, gap: 0.046, length: 1.28, reach: 1.2, size: 0.54, ink: 'red' }, beam(-0.46, 0.1, 'ink', { from: 0 }), beam(0.5, 0.03, 'second'), { type: 'stripes', at: 0.36, count: 4, gap: 0.026, width: 0.011, to: -0.12, ink: 'ink', ...F }, beam(0.45, 0.07, 'red', { from: 0.05, ...F })] },
  g10: { name: 'cross', label: 'Two beams crossing behind the subject', shapes: [
    beam(0, 0.34, 'red'), beam(0, 0.2, 'ink', { turn: 90 }), beam(0.16, 0.02, 'ink', { turn: 90 }), beam(0.24, 0.02, 'second'), { type: 'disc', x: 0, y: 0, r: 0.24, ink: 'second' }, beam(0.45, 0.05, 'ink', { from: 0.1, ...F })] },
  g11: { name: 'arcs', label: 'Broadcast arcs from one corner', shapes: [
    { type: 'ring', x: -0.5, y: 0.5, canvas: true, rot: -45, r: 0.3, count: 8, gap: 0.16, width: 0.075, sweep: 100, ink: 'red' }, { type: 'disc', x: -0.5, y: 0.5, canvas: true, r: 0.2, ink: 'ink' }, beam(-0.5, 0.03, 'second'), { type: 'stripes', at: 0.38, count: 5, gap: 0.022, width: 0.009, from: 0.14, ink: 'ink', ...F }] },
  g12: { name: 'corner-blocks', label: 'Triangles locked into the corners', shapes: [
    { type: 'wedge', x: 0.5, y: -0.5, canvas: true, rot: 135, length: 0.62, spread: 1.24, ink: 'red' }, { type: 'wedge', x: -0.5, y: 0.5, canvas: true, rot: -45, length: 0.5, spread: 1, ink: 'ink' }, { type: 'stripes', at: -0.05, count: 6, gap: 0.03, width: 0.01, ink: 'second' }, { type: 'ring', r: 0.42, width: 0.03, ink: 'second' }, beam(0.46, 0.05, 'red', { to: 0.04, ...F })] },
};

// ---- composition ----

/** place: see stage(). `window` is the shape a busy picture is cut into. geometry: false drops the geometry layer. */
export const compositions = {
  c01: { name: 'diagonal', label: 'The baseline -32 degree diagonal', angle: -32, place: { scale: 0.8, window: 'slab' } },
  c02: { name: 'counter', label: 'Falling diagonal', angle: 32, place: { scale: 0.8, window: 'slab' } },
  c03: { name: 'steep', label: 'Nearly upright', angle: -60, place: { scale: 0.76, x: 0.54, window: 'slab' } },
  c04: { name: 'level', label: 'Horizontal, calm', angle: 0, place: { scale: 0.76, window: 'block' } },
  c05: { name: 'close-up', label: 'Larger than the sheet', angle: -20, screen: 1.05, place: { scale: 1.08, y: 0.55, window: 'slab' } },
  c06: { name: 'small-high', label: 'Small subject, geometry leads', angle: -45, place: { scale: 0.52, x: 0.6, y: 0.4, window: 'disc' } },
  c07: { name: 'off-left', label: 'Subject left, open right side', angle: 18, place: { scale: 0.68, x: 0.33, y: 0.55, window: 'tower' } },
  c08: { name: 'sliced', label: 'One slice of the picture pulled along the beam', angle: -32, cuts: [{ at: -0.04, width: 0.2, shift: 0.1, gap: 0.014 }], place: { scale: 0.8, window: 'slab' } },
  c09: { name: 'double-slice', label: 'Two slices in opposite directions', angle: 50, cuts: [{ at: -0.17, width: 0.15, shift: -0.065, gap: 0.014 }, { at: 0.15, width: 0.15, shift: 0.065, gap: 0.014 }], place: { scale: 0.8, window: 'block' } },
  c10: { name: 'bare', label: 'No geometry layer: slices and a heavy pink sticker border', angle: -14, geometry: false, border: 0.042, cuts: [{ at: 0.02, width: 0.24, shift: 0.12, gap: 0.016 }], place: { scale: 0.88, window: 'slab' } },
};

// ---- texture ----

export const textures = {
  t01: { name: 'line', label: 'Fine line screen (the baseline surface)', options: { pitch: 105, wear: 0.5 } },
  t02: { name: 'bold-line', label: 'Coarse line screen', options: { pitch: 62, wear: 0.5 } },
  t03: { name: 'dots', label: 'Newspaper dots', options: { pitch: 78, dots: true, wear: 0.5 } },
  t04: { name: 'dry-press', label: 'Worn ink on rough paper', options: { pitch: 92, wear: 2, grain: 2.1 } },
  t05: { name: 'cross-line', label: 'Screen across the beam direction', options: { pitch: 84, screenTurn: 90, wear: 0.5 } },
  t06: { name: 'stencil', label: 'Solid black, almost no screen', options: { pitch: 105, screen: 0.55, wear: 0.5 } },
};

export const axes = { geometry: geometries, composition: compositions, texture: textures, palette: palettes };
export const BASE = { geometry: 'g01', composition: 'c01', texture: 't01', palette: 'p01' };

/** 'g02-c05', 'wedge', { geometry: 'g02' } or a full recipe -> { geometry, composition, texture, palette, seed }. Missing axes keep the baseline. */
export function parseRecipe(spec, { seed = 52 } = {}) {
  const r = { ...BASE, seed };
  if (spec && typeof spec === 'object') { for (const [k, v] of Object.entries(spec)) { if (k in axes) r[k] = resolve(v, k); else if (k === 'seed') r.seed = v; } return r; }
  for (let rest = String(spec || '').trim().toLowerCase(); rest; rest = rest.replace(/^[-_/,\s]+/, '')) {
    const m = /^s(\d+)(?![^-_/,\s])/.exec(rest); if (m) { r.seed = +m[1]; rest = rest.slice(m[0].length); continue; }
    const [key, id, axis] = find(rest); r[axis] = id; rest = rest.slice(key.length);
  }
  return r;
}
/** Longest id or name the text starts with, so 'cross-line' is not read as 'cross'. */
function find(text) {
  let hit = null; for (const [axis, set] of Object.entries(axes)) for (const [id, v] of Object.entries(set)) for (const key of [id, v.name]) if (text.startsWith(key) && !/^[a-z0-9]/.test(text.slice(key.length)) && (!hit || key.length > hit[0].length)) hit = [key, id, axis];
  if (!hit) throw new Error(`Unknown template "${text}". Use an id or name from: ${Object.entries(axes).map(([a, s]) => `${a} ${Object.entries(s).map(([id, v]) => `${id}/${v.name}`).join(' ')}`).join('; ')}`);
  return hit;
}
const resolve = (v, axis) => { const [key, id, a] = find(String(v)); if (key !== String(v)) find(String(v).slice(key.length + 1) || '?'); if (a !== axis) throw new Error(`"${v}" is a ${a}, not a ${axis}`); return id; };

/** 'g02-c05-t01-p04-s52': the name that goes into file names and manifests. */
export const recipeId = (r) => `${r.geometry}-${r.composition}-${r.texture}-${r.palette}-s${r.seed}`;
export const describeRecipe = (r) => ['geometry', 'composition', 'texture', 'palette'].map((a) => axes[a][r[a]].name).join(' / ');

/** The constructivism options a recipe stands for (before the subject type adds its own). */
export function recipeOptions(recipe, { allowOffPalette = false } = {}) {
  const r = parseRecipe(recipe), c = compositions[r.composition], p = palettes[r.palette];
  if (!allowOffPalette && (p.offPalette || !onSitePalette(p.colors))) throw new Error(`Palette ${r.palette} (${p.name}) is outside the four site colours. Pass allowOffPalette to use it.`);
  return { ...p.colors, angle: c.angle, geometry: c.geometry ?? true, shapes: geometries[r.geometry].shapes, cuts: c.cuts || [], screen: c.screen ?? 1, ...textures[r.texture].options, seed: r.seed, clean: true,
    ...(c.border ? { outline: c.border, outlineColor: [p.colors.paper, p.colors.backing].includes(pink) ? LIGHT : p.colors.red === ink || p.colors.red === LIGHT ? pink : p.colors.red } : {}) };
}

/**
 * Renders one subject with one recipe. `subject` is an image or the result of analyzeSubject(), which is worth keeping when one
 * picture goes through several recipes. `options` overrides any constructivism option; `place` overrides the placing.
 */
export function renderTemplate(subject, recipe, { width = 1200, height = 1200, as = null, allowOffPalette = false, options = {}, place = {} } = {}) {
  const r = parseRecipe(recipe), base = recipeOptions(r, { allowOffPalette }), sub = subject.data ? analyzeSubject(subject, { as }) : subject, type = subjectTypes[sub.type].options, c = compositions[r.composition];
  const s = stage(sub, { width, height, place: { ...c.place, ...place }, angle: options.angle ?? base.angle });
  const image = constructivism(s.image, { ...type, ...base, screen: base.screen * type.screen, contour: type.contour * (base.contour ?? 1), pitch: base.pitch * (type.pitch ?? 1), ...options, mask: s.mask, tones: s.tones });
  let { mask, tones } = s; const cuts = options.cuts ?? base.cuts;     // what the subject should look like, for the checks
  if (cuts.length) { const m = maskBackdrop(mask, width, height), [g, t, slit] = slice([m.ground, tones], width, height, cuts, m.cx * width, m.cy * height, options.angle ?? base.angle); mask = g.map((v, i) => Math.min(1 - v, 1 - slit[i])); tones = t; }
  return { image, recipe: r, id: recipeId(r), subject: sub, mask, tones, colors: { ...palettes[r.palette].colors, ...(base.outlineColor ? { outlineColor: base.outlineColor } : {}) } };
}

// ---- planning a set ----

const WEIGHT = { geometry: 1, composition: 0.8, palette: 0.9, texture: 0.35 };
export const recipeDistance = (a, b) => Object.keys(WEIGHT).reduce((s, k) => s + (a[k] === b[k] || (k === 'geometry' && !drawn(a) && !drawn(b)) ? 0 : WEIGHT[k]), 0);
const drawn = (r) => compositions[r.composition].geometry !== false;

/**
 * An endless, repeatable list of recipes, each as different as possible from the ones before it.
 * vary: axes that may change (one axis = a family, e.g. ['geometry']); fixed: values to hold, e.g. { palette: 'p01' };
 * avoid: recipes that are already in use.
 */
export function* recipes({ seed = 1, vary = Object.keys(axes), fixed = {}, avoid = [], allowOffPalette = false } = {}) {
  for (const a of vary) if (!axes[a]) throw new Error(`Unknown family "${a}". Use ${Object.keys(axes).join(', ')}`);
  const hold = parseRecipe({ ...fixed }), pool = (a) => (vary.includes(a) && !(a in fixed) ? Object.keys(axes[a]).filter((id) => a !== 'palette' || allowOffPalette || !palettes[id].offPalette) : [hold[a]]);
  const all = [], bare = new Set();
  for (const g of pool('geometry')) for (const c of pool('composition')) for (const t of pool('texture')) for (const p of pool('palette')) {
    const r = { geometry: g, composition: c, texture: t, palette: p, seed: 52 }; if (!drawn(r)) { const k = `${c}${t}${p}`; if (bare.has(k)) continue; bare.add(k); } all.push(r);     // without a geometry layer the geometry axis changes nothing
  }
  const used = avoid.map((r) => parseRecipe(r)), order = all.map((r, i) => ({ r, tie: hash(i, seed, 7), near: Infinity, sum: 0 }));
  const count = (o, u) => { const d = recipeDistance(o.r, u); o.near = Math.min(o.near, d); for (const k of Object.keys(WEIGHT)) if (o.r[k] === u[k]) o.sum += WEIGHT[k]; };
  for (const u of used) for (const o of order) count(o, u);
  const left = new Set(order);
  while (left.size) {
    let best = null; for (const o of left) if (!best || o.near > best.near + 1e-9 || (Math.abs(o.near - best.near) < 1e-9 && (o.sum < best.sum - 1e-9 || (Math.abs(o.sum - best.sum) < 1e-9 && o.tie < best.tie)))) best = o;
    left.delete(best); if (best.near === 0) continue;
    yield { ...best.r, seed: hold.seed + (seed - 1) }; for (const o of left) count(o, best.r);
  }
}
export function planSet({ count = 8, ...rest } = {}) {
  const out = []; for (const r of recipes(rest)) { out.push(r); if (out.length === count) break; }
  return out;
}
