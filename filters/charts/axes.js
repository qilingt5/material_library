// Axes, legends, colour bars and end labels shared by the charts.
import { textWidth, Path } from './scene.js';
import { colorAt } from './theme.js';
import { extent } from './stats.js';

/** Round tick values covering lo..hi. */
export function ticks(lo, hi, n = 5) {
  if (!(hi > lo)) return [lo];
  const raw = (hi - lo) / n, p = 10 ** Math.floor(Math.log10(raw)), m = raw / p, st = (m < 1.5 ? 1 : m < 3 ? 2 : m < 7 ? 5 : 10) * p, out = [];
  for (let i = Math.ceil(lo / st - 1e-9); i * st <= hi + st * 1e-9; i++) out.push(+(i * st).toPrecision(12));
  return out;
}
/** Round tick values for a log axis: powers of ten, with 2 and 5 (or powers of two) when the range is short. */
export function logTicks(lo, hi) {
  const d = Math.log10(hi / lo), out = [], c = d > 2.4 ? [1] : d > 1.1 ? [1, 2, 5] : null;
  if (!c) { if (Math.log2(hi / lo) >= 1.9) { for (let e = Math.ceil(Math.log2(lo) - 1e-9); 2 ** e <= hi * 1.0001; e++) out.push(2 ** e); return out; } return ticks(lo, hi, 5).filter((v) => v > 0); }
  for (let e = Math.floor(Math.log10(lo)); e <= Math.ceil(Math.log10(hi)); e++) for (const m of c) { const v = +(m * 10 ** e).toPrecision(6); if (v >= lo * 0.9999 && v <= hi * 1.0001) out.push(v); }
  return out;
}
export function fmt(v) {
  if (v === 0) return '0';
  const a = Math.abs(v), s = v < 0 ? '−' : '';
  if (a >= 1e6 && a < 1e12) return s + [[1e9, 'B'], [1e6, 'M']].filter(([k]) => a >= k).slice(0, 1).map(([k, u]) => +(a / k).toPrecision(3) + u)[0];
  if (a >= 1e12 || a < 1e-4) { const e = Math.floor(Math.log10(a) + 1e-9), m = +(a / 10 ** e).toPrecision(3); return `${s}${m === 1 ? '' : m + '×'}10^{${e}}`; }
  const t = String(+a.toPrecision(6)); return s + (a >= 1000 ? t.replace(/\B(?=(\d{3})+(?!\d))/g, (x, y, z, full) => (full.includes('.') && z > full.indexOf('.') ? x : ',')) : t);
}
/** One number style per axis: the same decimals on every tick. */
export function fmtAxis(vals) {
  const dec = Math.max(...vals.map((v) => (String(+v.toPrecision(10)).split('.')[1] || '').length)), plain = vals.every((v) => v === 0 || (Math.abs(v) >= 1e-3 && Math.abs(v) < 1e6));
  return plain && dec && dec <= 4 ? (v) => (v < 0 ? '−' : '') + Math.abs(v).toFixed(dec) : fmt;
}
export function padded(vals, { zero = false, pad = 0.06, log = false } = {}) {
  let [a, b] = extent(vals); if (!Number.isFinite(a)) return [0, 1];
  if (log) { const k = (b / a) ** pad || 1.1; return [a / k, b * k]; }
  if (zero) { a = Math.min(0, a); b = Math.max(0, b); } if (a === b) { a -= 0.5; b += 0.5; }
  const d = (b - a) * pad; return [zero && a === 0 ? 0 : a - d, zero && b === 0 ? 0 : b + d];
}

/**
 * Draws axes inside box and returns { x, y, plot, band } where x and y map data to drawing units.
 * Axis spec: { domain, label, log, ticks, format, grid, cats, hide, reverse }. cats makes a band axis (x(i) = centre of band i).
 */
export function frame(s, box, th, xs, ys, { style = 'open', top = th.font * 0.5, right = null } = {}) {
  const prep = (a, len) => {
    if (a.cats) return { ...a, t: a.cats.map((_, i) => i), lab: a.cats.map(String) };
    if (a.log && a.domain[0] <= 0) { s.warn('A log axis needs positive values; a linear axis was used.'); a = { ...a, log: false }; }
    const t = (a.ticks || (a.log ? logTicks(Math.min(...a.domain), Math.max(...a.domain)) : ticks(Math.min(...a.domain), Math.max(...a.domain), Math.max(2, Math.round(len / (th.font * 6)))))).filter((v) => (!a.integer || Number.isInteger(v)) && v >= Math.min(...a.domain) - 1e-9 && v <= Math.max(...a.domain) + 1e-9), f = a.format || (a.log ? fmt : fmtAxis(t));
    return { ...a, t, lab: t.map((v, i) => String(f(v, i))) };
  };
  let Y = prep(ys, box.h); const yl = Y.hide || Y.noLabels ? 0 : Math.max(0, ...Y.lab.map((l) => textWidth(l, th.font)));
  const left = (Y.label ? th.font * 1.7 : 0) + (Y.hide ? 0 : yl + th.tick + th.font * 0.5), w0 = box.w - left;
  let X = prep(xs, w0 * 0.8);
  const bw0 = X.cats ? w0 / X.cats.length : 0, wide = Math.max(0, ...X.lab.map((l) => textWidth(l, th.font))), rot = X.cats && wide > bw0 * 0.96 && !X.hide && !X.noLabels;
  const r = right ?? (X.cats || X.hide ? 0 : Math.max(0, ...[X.lab[X.lab.length - 1]].map((l) => textWidth(l || '', th.font) / 2)));
  const bottom = (X.hide ? 0 : (X.noLabels ? th.tick : th.tick + (rot ? wide * 0.7 + th.font * 1.1 : th.font * 1.45))) + (X.label ? th.font * 1.6 : 0);
  const plot = { x: box.x + left, y: box.y + top, w: box.w - left - r, h: box.h - top - bottom };
  if (plot.w < 20 || plot.h < 20) { s.warn('The chart is too small for its labels. Increase the width or height.'); plot.w = Math.max(20, plot.w); plot.h = Math.max(20, plot.h); }
  const map = (a, p0, len) => {
    if (a.cats) return (i) => p0 + ((i + 0.5) * len) / a.cats.length;
    const [d0, d1] = a.domain, g = a.log ? Math.log : (v) => v, u0 = g(d0), u1 = g(d1); return (v) => p0 + ((g(v) - u0) / (u1 - u0)) * len;
  };
  const x = map(X, X.reverse ? plot.x + plot.w : plot.x, X.reverse ? -plot.w : plot.w), y = Y.cats ? map(Y, plot.y, plot.h) : map(Y, Y.reverse ? plot.y : plot.y + plot.h, Y.reverse ? plot.h : -plot.h);
  const ax = { stroke: th.axis, width: 1, fill: null }, gr = { stroke: th.grid, width: 1, fill: null }, xb = plot.x + plot.w, yb = plot.y + plot.h;
  if (style === 'box') s.rect(plot.x, plot.y, plot.w, plot.h, { ...ax });
  if (Y.grid) Y.t.forEach((t) => s.seg(plot.x, y(t), xb, y(t), gr));
  if (X.grid) X.t.forEach((t) => s.seg(x(t), plot.y, x(t), yb, gr));
  if (!Y.hide) {
    if (style === 'open' && !Y.noLine) s.seg(plot.x, plot.y, plot.x, yb + 0.5, ax);
    Y.t.forEach((t, i) => { if (!Y.cats && !Y.noLine) s.seg(plot.x - th.tick, y(t), plot.x, y(t), ax); if (!Y.noLabels && !Y.noText) s.text(plot.x - th.tick - th.font * 0.35, y(t), Y.lab[i], { size: th.font, anchor: 'end', fill: Y.cats ? th.ink : th.ink2 }); });
  }
  if (!X.hide) {
    if (style === 'open' && !X.noLine) s.seg(plot.x - 0.5, yb, xb, yb, ax);
    let last = -Infinity;
    X.t.forEach((t, i) => {
      if (!X.cats && !X.noLine) s.seg(x(t), yb, x(t), yb + th.tick, ax); if (X.noLabels) return;
      const ty = yb + th.tick + th.font * 0.85, w = textWidth(X.lab[i], th.font), o = { size: th.font, fill: X.cats ? th.ink : th.ink2 };
      if (rot) s.text(x(t) + th.font * 0.3, yb + th.tick + th.font * 0.5, X.lab[i], { ...o, anchor: 'end', rotate: -40 });
      else if (X.cats || X.reverse || x(t) - w / 2 > last + th.font * 0.4) { s.text(x(t), ty, X.lab[i], { ...o, anchor: 'middle' }); last = x(t) + w / 2; }
    });
  }
  if (X.label) s.text(plot.x + plot.w / 2, box.y + box.h - th.font * 0.6, X.label, { size: th.font * 1.04, anchor: 'middle', fill: th.ink });
  if (Y.label) s.text(box.x + th.font * 0.65, plot.y + plot.h / 2, Y.label, { size: th.font * 1.04, anchor: 'middle', rotate: -90, fill: th.ink });
  return { x, y, plot, band: { x: X.cats ? plot.w / X.cats.length : 0, y: Y.cats ? plot.h / Y.cats.length : 0 } };
}

/** Legend in rows across the top of box. Returns the box that is left. Items: { label, color, mark: 'dot'|'line'|'dash'|'rect'|'ring'|shape }. */
export function legend(s, box, items, th, { title } = {}) {
  if (!items.length) return box;
  const k = th.font, row = k * 1.65; let x = box.x, y = box.y + k * 0.7;
  if (title) { s.text(x, y, title, { size: k, weight: 600, fill: th.ink }); x += textWidth(title, k, 600) + k; }
  for (const it of items) {
    const w = k * (it.mark === 'line' || it.mark === 'dash' ? 2.5 : 1.35) + textWidth(it.label, k) + k * 1.3;
    if (x + w - k > box.x + box.w && x > box.x) { x = box.x; y += row; }
    key(s, x, y, it, th); s.text(x + w - k * 1.3 - textWidth(it.label, k), y, it.label, { size: k, fill: th.ink }); x += w;
  }
  const used = y - box.y + k * 1.25; return { ...box, y: box.y + used, h: box.h - used };
}
export function key(s, x, y, it, th) {
  const k = th.font, m = it.mark || 'dot';
  if (m === 'line' || m === 'dash') { s.seg(x, y, x + k * 2, y, { stroke: it.color, width: it.width || th.lw * 1.2, dash: m === 'dash' ? [6, 4] : undefined }); if (it.shape) s.marker(it.shape, x + k, y, th.dot * 1.1, { fill: it.color }); }
  else if (m === 'rect') s.rect(x, y - k * 0.42, k * 0.85, k * 0.85, { fill: it.color, r: 2 });
  else if (m === 'ring') s.circle(x + k * 0.42, y, th.dot * 1.1, { fill: th.bg, stroke: it.color, width: 1.5 });
  else s.marker(m === 'dot' ? 'circle' : m, x + k * 0.42, y, th.dot * 1.2, { fill: it.color });
}

/** Colour bar. Vertical by default; its label sits above. */
export function colorbar(s, x, y, w, h, scale, domain, th, { label, format, steps, tickValues, horizontal = false, log = false } = {}) {
  const n = steps ? steps.length : 64, flip = scale.flip ? (t) => 1 - t : (t) => t, name = scale.name || scale;
  for (let i = 0; i < n; i++) { const c = steps ? steps[i] : colorAt(name, flip((i + 0.5) / n)); horizontal ? s.rect(x + (i * w) / n, y, w / n + (i < n - 1 ? 0.4 : 0), h, { fill: c }) : s.rect(x, y + h - ((i + 1) * h) / n, w, h / n + (i ? 0.4 : 0), { fill: c }); }
  const t = tickValues || (log ? logTicks(...domain) : ticks(...domain, horizontal ? 4 : Math.max(2, Math.round(h / (th.font * 4))))), f = format || fmtAxis(t), g = log ? Math.log : (v) => v, at = (v) => (g(v) - g(domain[0])) / (g(domain[1]) - g(domain[0]));
  t.forEach((v) => (horizontal ? s.text(x + at(v) * w, y + h + th.font * 0.85, f(v), { size: th.small, anchor: 'middle', fill: th.ink2 }) : s.text(x + w + th.font * 0.4, y + h - at(v) * h, f(v), { size: th.small, fill: th.ink2 })));
  if (label) s.text(x, y - th.font * 0.85, label, { size: th.font, fill: th.ink });
}

/** Names at the right-hand ends of lines: ink text beside a coloured key, moved apart with thin leader lines when they would collide. */
export function endLabels(s, items, x, th, lo, hi) {
  const gap = th.font * 1.3, L = items.map((it) => ({ ...it, p: it.y })).sort((a, b) => a.p - b.p);
  for (let pass = 0; pass < 60; pass++) for (let i = 1; i < L.length; i++) { const d = gap - (L[i].p - L[i - 1].p); if (d > 0) { L[i].p += d / 2; L[i - 1].p -= d / 2; } }
  const over = L.length ? L[L.length - 1].p - hi : 0; if (over > 0) L.forEach((l) => { l.p -= over; }); const under = L.length ? lo - L[0].p : 0; if (under > 0) L.forEach((l) => { l.p += under; });
  const k = th.font;
  for (const l of L) {
    if (Math.abs(l.p - l.y) > 2) s.path(new Path().M(x + 2, l.y).L(x + k * 0.5, l.y).L(x + k, l.p), { stroke: th.muted, width: 1 });
    s.seg(x + k * 1.1, l.p, x + k * 2.1, l.p, { stroke: l.color, width: th.lw * 1.4, dash: l.dash ? [3, 2] : undefined, cap: l.dash ? undefined : 'round' });
    s.text(x + k * 2.5, l.p, l.label, { size: k, weight: l.bold ? 600 : 400, fill: th.ink });
  }
}
export const endLabelWidth = (labels, th) => Math.max(0, ...labels.map((l) => textWidth(l, th.font, 600))) + th.font * 2.8;

/** Dashed reference line across the plot, named at its end. axis 'x' or 'y'. */
export function reference(s, F, th, { axis = 'y', value, label, above = false }) {
  const { plot: p } = F, st = { stroke: th.ink2, width: 1.25, dash: [6, 4] };
  if (axis === 'y') { const y = F.y(value); s.seg(p.x, y, p.x + p.w, y, st); if (label) s.text(p.x + p.w - 2, y - th.font * 0.7, label, { size: th.small, anchor: 'end', fill: th.ink2, halo: th.bg }); }
  else { const x = F.x(value), r = x > p.x + p.w * 0.7; s.seg(x, p.y, x, p.y + p.h, st); if (label) above ? s.text(x, p.y - th.font * 0.7, label, { size: th.small, anchor: 'middle', fill: th.ink2 }) : s.text(x + (r ? -4 : 4), p.y + th.font * 0.5, label, { size: th.small, anchor: r ? 'end' : 'start', fill: th.ink2, halo: th.bg }); }
}
/** Colours for named groups: fixed order, never repeated. Groups past the eighth turn grey with a warning. */
export function groupColors(s, groups, th, { allPairs = false } = {}) {
  const free = groups.filter((g) => !g.color).length;
  if (free > th.cat.length) s.warn(`${free} groups need ${free} colours, but only ${th.cat.length} can be told apart. The rest are grey: merge them, split into panels, or highlight a few.`);
  else if (allPairs && free > 3) s.warn(`${free} groups share one cloud. Colour alone separates only three reliably, so marker shape is varied too.`);
  let k = 0; return groups.map((g) => g.color || th.cat[k++] || th.muted);
}
