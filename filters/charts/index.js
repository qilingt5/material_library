// Draws publication-style charts from data. Output is editable SVG or a toolkit image that any filter can take.
//   const c = drawChart('raincloud', { groups: [{ name: 'Control', values: [...] }] }, { yLabel: 'Rate (s^{-1})' });
//   c.toSVG();  c.toImage({ dpi: 300 });  c.warnings
import { Scene, textWidth } from './scene.js';
import { makeTheme, SIZES, THEMES, SCALES } from './theme.js';
import { ridgeline, raincloud, ecdf } from './distributions.js';
import { scatter } from './relations.js';
import { line, stackedArea, smallMultiples, eventRaster, bars } from './series.js';
import { forest, funnel, survival, waterfall, swimmer, lollipop } from './evidence.js';
import { heatmap, dotMatrix } from './matrix.js';
import { upset, sankey, sunburst } from './flows.js';
import { tree, network, parseNewick } from './trees.js';
import { chord, rose, radar } from './circular.js';
import { manhattan, volcano } from './genome.js';
import { field, phase } from './fields.js';
import { map } from './maps.js';
import { flowchart } from './schematic.js';

const T = (draw, theme, question, height, extra = {}) => ({ draw, theme, question, height, ...extra });
/** Every chart type: what it answers, its theme in SCIENCE_FIGURES.md and a good default height at double-column width. */
export const charts = {
  ridgeline: T(ridgeline, 'distributions', 'How does a distribution shift across ordered groups?', 400, { table: 'groups' }),
  raincloud: T(raincloud, 'distributions', 'Do a few groups differ, and what does every value look like?', 420, { table: 'groups' }),
  ecdf: T(ecdf, 'distributions', 'What share of values lies below a given point?', 380, { table: 'groups' }),
  scatter: T(scatter, 'relationships', 'How does one measure change with another?', 460, { table: 'points' }),
  line: T(line, 'time-series', 'What changed over time or dose?', 380, { table: 'series' }),
  stackedArea: T(stackedArea, 'time-series', 'How did the total and its parts change?', 360),
  smallMultiples: T(smallMultiples, 'time-series', 'Does one pattern repeat across many cases?', 480),
  eventRaster: T(eventRaster, 'time-series', 'When did events happen in each trial?', 420),
  bars: T(bars, 'sets-flows-and-parts', 'How do amounts compare across categories?', 380),
  forest: T(forest, 'intervals-and-evidence', 'How large is each effect, and how certain?', 400),
  funnel: T(funnel, 'intervals-and-evidence', 'Are small studies missing on one side?', 420),
  survival: T(survival, 'intervals-and-evidence', 'How long until an event, and how many are still followed?', 440),
  waterfall: T(waterfall, 'intervals-and-evidence', 'How did each individual respond?', 380),
  swimmer: T(swimmer, 'intervals-and-evidence', 'What happened to each individual over time?', 460),
  lollipop: T(lollipop, 'intervals-and-evidence', 'Where along a protein or gene do changes fall?', 320),
  heatmap: T(heatmap, 'matrices-and-heatmaps', 'Which pairs stand out in a large grid?', 480),
  dotMatrix: T(dotMatrix, 'matrices-and-heatmaps', 'How do two measures vary across a grid?', 400),
  upset: T(upset, 'sets-flows-and-parts', 'How do more than three sets overlap?', 440),
  sankey: T(sankey, 'sets-flows-and-parts', 'Where does everything go, and where is it lost?', 420),
  sunburst: T(sunburst, 'sets-flows-and-parts', 'What is a whole made of, level by level?', 480),
  tree: T(tree, 'networks-and-trees', 'What is descended from what?', 440),
  network: T(network, 'networks-and-trees', 'What is connected to what?', 480),
  chord: T(chord, 'circular', 'How much moves between each pair of places?', 500),
  rose: T(rose, 'circular', 'Which directions dominate?', 480),
  radar: T(radar, 'circular', 'What is the profile of each item on a few measures?', 320),
  manhattan: T(manhattan, 'genome-scale', 'Which few of a million tests matter, and where?', 360),
  volcano: T(volcano, 'genome-scale', 'Which changes are both large and reliable?', 460),
  field: T(field, 'fields-and-phases', 'How does a quantity vary over a plane?', 420),
  phase: T(phase, 'fields-and-phases', 'Which state holds under which conditions?', 440),
  map: T(map, 'maps', 'Where does it happen?', 420),
  flowchart: T(flowchart, 'schematics', 'What was done, and how many cases remained?', 460),
};
export const listCharts = () => Object.entries(charts).map(([name, c]) => ({ name, theme: c.theme, question: c.question }));

function wrap(t, size, width) { const out = []; for (const part of String(t).split('\n')) { let cur = ''; for (const w of part.split(' ')) { const q = cur ? cur + ' ' + w : w; if (cur && textWidth(q, size) > width) { out.push(cur); cur = w; } else cur = q; } out.push(cur); } return out; }
function draw(s, box, type, data, o, th) {
  const c = charts[type]; if (!c) throw new Error(`Unknown chart "${type}". Available: ${Object.keys(charts).join(', ')}`);
  let { x, y, w, h } = box; const k = th.font;
  if (o.title) for (const l of wrap(o.title, th.title, w * 0.94)) { s.text(x, y + th.title * 0.6, l, { size: th.title, weight: 600, fill: th.ink }); y += th.title * 1.35; h -= th.title * 1.35; }
  if (o.subtitle) for (const l of wrap(o.subtitle, k, w)) { s.text(x, y + k * 0.6, l, { size: k, fill: th.ink2 }); y += k * 1.45; h -= k * 1.45; }
  if (o.title || o.subtitle) { y += k * 0.5; h -= k * 0.5; }
  if (o.note) { const L = wrap(o.note, th.small, w); h -= L.length * k * 1.3 + k * 0.5; L.forEach((l, i) => s.text(x, y + h + k * (1.2 + i * 1.3), l, { size: th.small, fill: th.ink2 })); }
  c.draw(s, { x, y, w, h }, data, o, th);
}
function finish(s, mm) {
  const scaleOf = ({ scale, dpi, width } = {}) => scale || (dpi ? ((mm / 25.4) * dpi) / s.width : width ? width / s.width : 2);
  return { width: s.width, height: s.height, mm, scene: s, warnings: s.warnings,
    /** options: outlines (text as shapes, so no font is needed), physical (size in mm for journals), transparent. */
    toSVG: (o = {}) => s.toSVG({ ...o, mm: o.physical ? mm : 0 }),
    /** options: dpi (at the printed size), or scale, or width in pixels; transparent. Returns { width, height, data } for any filter. */
    toImage: (o = {}) => s.toImage({ ...o, scale: scaleOf(o) }) };
}
const setup = (o, height) => { const z = SIZES[o.size || 'double']; if (!z) throw new Error(`Unknown size "${o.size}". Use one of: ${Object.keys(SIZES).join(', ')}`); const W = o.width || z.width, H = o.height || (o.size && o.size !== 'double' ? z.height : height || z.height); return { W, H, mm: (z.mm * W) / z.width, th: makeTheme(o.theme, { font: o.font || z.font, palette: o.palette }) }; };

/**
 * Draws one chart. Shared options: title, subtitle, note, xLabel, yLabel, size ('single' | 'double' | 'slide'), width, height, font, theme ('light' | 'dark' | 'grey' or your own), palette.
 * The result has toSVG(), toImage() and warnings: design problems found while drawing.
 */
export function drawChart(type, data, options = {}) {
  const { W, H, mm, th } = setup(options, charts[type]?.height), s = new Scene(W, H, { background: th.bg }), m = th.font * 1.3; s.title = options.title || type;
  draw(s, { x: m, y: m, w: W - m * 2, h: H - m * 2 }, type, data, options, th); return finish(s, mm);
}
/** Several charts in one figure, lettered a, b, c. items: [{ type, data, options, span? }]. options: cols, rowHeights, letters (default true), plus the shared options. */
export function drawPanels(items, options = {}) {
  const cols = options.cols || Math.min(2, items.length), rows = []; let r = [], n = 0; for (const it of items) { const sp = Math.min(cols, it.span || 1); if (n + sp > cols) { rows.push(r); r = []; n = 0; } r.push({ ...it, sp, c: n }); n += sp; } if (r.length) rows.push(r);
  const { W, H, mm, th } = setup(options, rows.length * 330), s = new Scene(W, H, { background: th.bg }), m = th.font * 1.3, gap = th.font * 2, k = th.font; s.title = options.title || 'figure'; let y = m, h = H - m * 2;
  if (options.title) { s.text(m, y + th.title * 0.6, options.title, { size: th.title, weight: 600, fill: th.ink }); y += th.title * 2; h -= th.title * 2; } if (options.note) { h -= k * 1.8; s.text(m, H - m - k * 0.3, options.note, { size: th.small, fill: th.ink2 }); }
  const rh = options.rowHeights || rows.map(() => 1), tot = rh.reduce((a, b) => a + b, 0), cw = (W - m * 2 - gap * (cols - 1)) / cols; let i = 0;
  rows.forEach((row, j) => { const H1 = ((h - gap * (rows.length - 1)) * rh[j]) / tot; row.forEach((it) => { const x = m + it.c * (cw + gap), w = cw * it.sp + gap * (it.sp - 1), L = options.letters !== false, pad = L ? k * 1.9 : 0; if (L) s.text(x, y + k * 0.7, String.fromCharCode(97 + i), { size: k * 1.35, weight: 600, fill: th.ink }); i++; draw(s, { x: x + pad, y, w: w - pad, h: H1 }, it.type, it.data, it.options || {}, th); }); y += H1 + gap; });
  return finish(s, mm);
}

/** Reads CSV text (quotes allowed) into row objects. Numbers become numbers and empty cells become null. */
export function parseCSV(text) {
  const rows = [[]]; let q = false, cell = ''; const push = () => { rows[rows.length - 1].push(cell); cell = ''; }; text = text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
  for (let i = 0; i < text.length; i++) { const c = text[i]; if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; } else if (c === '"') q = true; else if (c === ',') push(); else if (c === '\n') { push(); rows.push([]); } else cell += c; } push();
  const [head, ...body] = rows.filter((r) => r.length > 1 || r[0] !== ''); return body.map((r) => Object.fromEntries(head.map((h, i) => { const v = (r[i] ?? '').trim(); return [h.trim(), v === '' ? null : Number.isFinite(+v) ? +v : v]; })));
}
/**
 * Turns table rows into the data a chart needs. encode names the columns.
 * Without encode, columns are matched by name, so a table headed group,value needs nothing more.
 *   raincloud, ridgeline, ecdf: { group, value }        scatter: { x, y, group?, size?, label? }      line: { x, y, group?, lo?, hi? }
 *   survival: { time, event, group? }                   waterfall: { value, id?, group? }             volcano: { x, p, name? }        manhattan: { chr, pos, p, label? }
 *   forest: { label, est, lo, hi, group?, p?, weight? } heatmap: { row, col, value }                  bars: { category, value, group?, error? }   map: { place, value }
 */
export function fromTable(type, rows, encode) {
  const KEYS = ['group', 'value', 'x', 'y', 'size', 'label', 'lo', 'hi', 'time', 'event', 'id', 'p', 'name', 'chr', 'pos', 'est', 'weight', 'row', 'col', 'category', 'error', 'place'], e = encode || Object.fromEntries(KEYS.filter((k) => rows[0] && k in rows[0]).map((k) => [k, k])), need = { raincloud: ['value'], ridgeline: ['value'], ecdf: ['value'], scatter: ['x', 'y'], line: ['x', 'y'], survival: ['time', 'event'], waterfall: ['value'], volcano: ['x', 'p'], manhattan: ['chr', 'pos', 'p'], forest: ['label', 'est', 'lo', 'hi'], heatmap: ['row', 'col', 'value'], bars: ['category', 'value'], map: ['place', 'value'] }[type];
  if (!need) throw new Error(`"${type}" cannot be built from a table. Pass its data object instead.`);
  for (const k of need) if (!e[k]) throw new Error(`${type}: encode needs a column for "${k}"`); const cols = Object.keys(rows[0] || {}); for (const [k, c] of Object.entries(e)) if (!cols.includes(c)) throw new Error(`${type}: no column "${c}" for "${k}". Columns: ${cols.join(', ')}`);
  const pick = (r) => Object.fromEntries(Object.entries(e).map(([k, c]) => [k, r[c]])), R = rows.map(pick).filter((r) => need.every((k) => r[k] !== null)), by = (f) => { const m = new Map(); R.forEach((r) => { const g = String(r.group ?? ''); m.has(g) ? m.get(g).push(r) : m.set(g, [r]); }); return [...m].map(([name, v]) => f(name, v)); }, uniq = (k) => [...new Set(R.map((r) => String(r[k])))];
  const dropped = rows.length - R.length; const out = (() => { switch (type) {
    case 'raincloud': case 'ridgeline': case 'ecdf': return { groups: by((name, v) => ({ name, values: v.map((r) => r.value) })) };
    case 'scatter': return { groups: by((name, v) => ({ name, points: v.map((r) => [r.x, r.y, r.size, r.label]) })) };
    case 'line': return { series: by((name, v) => ({ name, points: v.sort((a, b) => a.x - b.x).map((r) => [r.x, r.y, r.lo, r.hi]) })) };
    case 'survival': return { groups: by((name, rows) => ({ name: name || 'All', rows })) };
    case 'waterfall': return { rows: R }; case 'volcano': case 'manhattan': return { points: R };
    case 'forest': return { groups: by((name, v) => ({ name: name || undefined, rows: v.map(({ group, ...r }) => (r.p === null ? { ...r, p: undefined } : r)) })) };
    case 'heatmap': { const rs = uniq('row'), cs = uniq('col'), m = new Map(R.map((r) => [r.row + '\u0000' + r.col, r.value])); return { rows: rs, cols: cs, values: rs.map((a) => cs.map((b) => m.get(a + '\u0000' + b) ?? null)) }; }
    case 'bars': { const cs = uniq('category'); return { categories: cs, series: by((name, v) => { const at = (c, k) => v.find((r) => String(r.category) === c)?.[k] ?? 0; return { name, values: cs.map((c) => at(c, 'value')), ...(e.error ? { errors: cs.map((c) => at(c, 'error')) } : {}) }; }) }; }
    default: return { values: Object.fromEntries(R.map((r) => [String(r.place), r.value])) };
  } })(); if (dropped) Object.defineProperty(out, 'dropped', { value: dropped }); return out;
}
export { Scene, Path, textWidth } from './scene.js';
export { THEMES, SCALES, SIZES, parseNewick };
export * as stats from './stats.js';
export { samples } from './samples.js';
