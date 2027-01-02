// What changed, and when? Lines, stacked areas, small multiples and event rasters.
import { Path } from './scene.js';
import { frame, padded, reference, groupColors, legend, endLabels, endLabelWidth, colorbar, fmt, ticks } from './axes.js';
import { colorAt, blendHex } from './theme.js';
import { extent, sum } from './stats.js';

/**
 * data: { series: [{ name, points: [[x, y, lo?, hi?]], emphasis?, context?, dash?, observed?: [[x, y]] }] }. lo and hi draw a band.
 * options: bars (lo/hi as error bars), markers, step, curve, labels 'end' | 'legend', references, shade [{ from, to, label }], xLog, yLog, zero.
 */
export function line(s, box, data, o, th) {
  const S = data.series, P = S.flatMap((q) => q.points), named = S.filter((q) => q.name && !q.context), lab = o.labels || (named.length > 8 ? 'legend' : 'end');
  const col = (() => { let k = 0; const c = groupColors(s, S.filter((q) => !q.context && !q.emphasis), th); return S.map((q) => q.color || (q.context ? th.muted : q.emphasis ? (S.some((z) => z.context) ? th.cat[0] : th.ink) : c[k++])); })();
  const xd = o.xDomain || [...extent(P.map((p) => p[0]))], yd = o.yDomain || padded([...P.flatMap((p) => p.slice(1, 4).filter(Number.isFinite)), ...S.flatMap((q) => (q.observed || []).map((p) => p[1])), ...(o.references || []).filter((r) => r.axis !== 'x').map((r) => r.value)], { zero: o.zero, log: o.yLog });
  let B = lab === 'legend' && named.length > 1 ? legend(s, box, named.map((q) => ({ label: q.name, color: col[S.indexOf(q)], mark: q.dash ? 'dash' : 'line' })), th) : box;
  const F = frame(s, B, th, { domain: xd, label: o.xLabel, log: o.xLog, format: o.xFormat, ticks: o.xTicks }, { domain: yd, label: o.yLabel, log: o.yLog, format: o.yFormat, grid: o.grid ?? true }, { right: lab === 'end' ? endLabelWidth(named.map((q) => q.name), th) : null });
  (o.shade || []).forEach((z) => { const a = F.x(z.from), b = F.x(z.to); s.rect(a, F.plot.y, b - a, F.plot.h, { fill: th.band }); if (z.label) s.text((a + b) / 2, F.plot.y + th.font * 0.7, z.label, { size: th.small, anchor: 'middle', fill: th.ink2 }); });
  (o.references || []).forEach((r) => reference(s, F, th, r));
  const order = S.map((_, i) => i).sort((a, b) => (S[b].context ? 1 : 0) - (S[a].context ? 1 : 0) || (S[a].emphasis ? 1 : 0) - (S[b].emphasis ? 1 : 0)), draw = (pts) => (o.step ? new Path().line(pts.flatMap((p, k) => (k ? [[p[0], pts[k - 1][1]], p] : [p]))) : o.curve ? new Path().curve(pts) : new Path().line(pts));
  s.clip({ x: F.plot.x - th.dot, y: F.plot.y - th.dot, w: F.plot.w + th.dot * 2, h: F.plot.h + th.dot * 2 }, () => {
    for (const i of order) {
      const q = S[i], c = col[i], band = q.points.filter((p) => Number.isFinite(p[2]) && Number.isFinite(p[3]));
      if (band.length && !o.bars) { const up = band.map((p) => [F.x(p[0]), F.y(p[3])]), dn = band.map((p) => [F.x(p[0]), F.y(p[2])]).reverse(); s.path((o.curve ? new Path().curve(up) : new Path().line(up)).line(dn, false).Z(), { fill: c, fillOpacity: 0.17 }); }
      if (band.length && o.bars) band.forEach((p) => { const x = F.x(p[0]), a = F.y(p[3]), b = F.y(p[2]); s.seg(x, a, x, b, { stroke: c, width: 1.2 }).seg(x - 3, a, x + 3, a, { stroke: c, width: 1.2 }).seg(x - 3, b, x + 3, b, { stroke: c, width: 1.2 }); });
      (q.observed || []).forEach((p) => s.circle(F.x(p[0]), F.y(p[1]), th.dot * 0.55, { fill: c, opacity: 0.5, tip: `${q.name}: ${fmt(+p[1].toPrecision(4))} at ${fmt(p[0])}` }));
      s.path(draw(q.points.map((p) => [F.x(p[0]), F.y(p[1])])), { stroke: c, width: q.context ? 1 : q.emphasis ? th.lw * 1.7 : th.lw * 1.1, dash: q.dash ? [6, 4] : undefined, opacity: q.context ? 0.75 : undefined, tip: q.name });
      if (o.markers && !q.context) q.points.forEach((p) => s.circle(F.x(p[0]), F.y(p[1]), th.dot * 0.95, { fill: c, stroke: th.bg, width: 1.5, tip: `${q.name}: ${fmt(p[1])} at ${fmt(p[0])}` }));
    }
  });
  if (lab === 'end') endLabels(s, named.map((q) => ({ label: q.name, color: col[S.indexOf(q)], dash: q.dash, bold: q.emphasis, y: F.y(q.points[q.points.length - 1][1]) })), F.plot.x + F.plot.w, th, F.plot.y, F.plot.y + F.plot.h);
  return F;
}

/** data: { x: [...], series: [{ name, values }] }. The first series sits on the flat baseline, so put the most important one first. options: share (0-100%). */
export function stackedArea(s, box, data, o, th) {
  const S = data.series, X = data.x, col = groupColors(s, S, th), tot = X.map((_, k) => sum(S.map((q) => q.values[k] || 0))), v = (i, k) => (S[i].values[k] || 0) / (o.share ? tot[k] || 1 : 1), yd = [0, o.share ? 1 : Math.max(...tot) * 1.04];
  const B = legend(s, box, S.map((q, i) => ({ label: q.name, color: col[i], mark: 'rect' })), th), F = frame(s, B, th, { domain: extent(X), label: o.xLabel, format: o.xFormat }, { domain: yd, label: o.yLabel, grid: true, format: o.share ? (t) => Math.round(t * 100) + '%' : o.yFormat });
  let base = X.map(() => 0);
  S.forEach((q, i) => { const top = base.map((b, k) => b + v(i, k)), up = X.map((x, k) => [F.x(x), F.y(top[k])]), dn = X.map((x, k) => [F.x(x), F.y(base[k])]).reverse(); s.poly([...up, ...dn], { fill: col[i], tip: q.name }); if (i < S.length - 1) s.line(up, { stroke: th.bg, width: 1.5 }); base = top; });
}

/**
 * data: { panels: [{ name, value?, points: [[x, mid, lo?, hi?]], members?: [[[x, y]...]] }] }. Every panel has the same axes, so heights can be compared.
 * options: cols, scale (colours the band by value), valueLabel, references.
 */
export function smallMultiples(s, box, data, o, th) {
  const P = data.panels, n = P.length, cols = o.cols || Math.ceil(Math.sqrt(n * 1.3)), rows = Math.ceil(n / cols), vals = P.map((p) => p.value).filter(Number.isFinite), coded = vals.length > 0, scale = o.scale || 'magma', vd = coded ? extent(vals) : null, flip = scale === 'magma' || scale === 'viridis';
  const all = P.flatMap((p) => p.points), xd = o.xDomain || extent(all.map((p) => p[0])), yd = o.yDomain || padded([...all.flatMap((p) => p.slice(1, 4).filter(Number.isFinite)), ...P.flatMap((p) => (p.members || []).flat().map((q) => q[1]))]);
  const k = th.font, right = coded ? k * 5.5 : 0, left = k * (o.yLabel ? 4.4 : 2.8), bottom = k * (o.xLabel ? 3.3 : 1.7), gap = k * 0.55, strip = k * 1.45, W = (box.w - left - right - gap * (cols - 1)) / cols, H = (box.h - bottom - gap * (rows - 1)) / rows;
  const shade = (v) => colorAt(scale, flip ? 0.95 - 0.75 * ((v - vd[0]) / (vd[1] - vd[0] || 1)) : 0.25 + 0.7 * ((v - vd[0]) / (vd[1] - vd[0] || 1)));
  P.forEach((p, i) => {
    const c = i % cols, r = Math.floor(i / cols), x = box.x + left + c * (W + gap), y = box.y + r * (H + gap), color = coded ? shade(p.value) : p.highlight ? th.cat[1] : th.cat[0], low = i + cols >= n;
    s.rect(x, y, W, strip, { fill: th.band }).text(x + W / 2, y + strip / 2, p.name, { size: th.small, anchor: 'middle', fill: th.ink });
    const F = frame(s, { x, y: y + strip, w: W, h: H - strip }, th, { domain: xd, hide: true, grid: false }, { domain: yd, hide: true, grid: true }, { style: 'none', top: 0, right: 0 }), q = F.plot;
    (o.references || []).forEach((t) => (t.axis === 'x' ? s.seg(F.x(t.value), q.y, F.x(t.value), q.y + q.h, { stroke: th.ink2, width: 1, dash: [3, 3] }) : s.seg(q.x, F.y(t.value), q.x + q.w, F.y(t.value), { stroke: th.ink2, width: 1, dash: [3, 3] })));
    s.clip(q, () => {
      const b = p.points.filter((t) => Number.isFinite(t[2])); if (b.length) s.poly([...b.map((t) => [F.x(t[0]), F.y(t[3])]), ...b.map((t) => [F.x(t[0]), F.y(t[2])]).reverse()], { fill: color, fillOpacity: 0.45 });
      (p.members || []).forEach((m) => s.line(m.map((t) => [F.x(t[0]), F.y(t[1])]), { stroke: color, width: 0.8, opacity: 0.55 }));
      s.line(p.points.map((t) => [F.x(t[0]), F.y(t[1])]), { stroke: coded ? th.ink : color, width: th.lw, tip: p.name });
    });
    s.rect(x, y, W, H, { stroke: th.muted, width: 0.8 });
    if (c === 0) ticks(...yd, Math.max(2, Math.round(q.h / (k * 2.6)))).forEach((t) => s.seg(x - 3, F.y(t), x, F.y(t), { stroke: th.axis, width: 1 }).text(x - k * 0.55, F.y(t), fmt(t), { size: th.small, anchor: 'end', fill: th.ink2 }));
    if (low) ticks(...xd, Math.max(2, Math.round(q.w / (k * 3.2)))).forEach((t) => s.seg(F.x(t), y + H, F.x(t), y + H + 3, { stroke: th.axis, width: 1 }).text(F.x(t), y + H + k * 1.05, fmt(t), { size: th.small, anchor: 'middle', fill: th.ink2 }));
  });
  const mw = cols * (W + gap) - gap, mh = rows * (H + gap) - gap;
  if (o.xLabel) s.text(box.x + left + mw / 2, box.y + box.h - k * 0.6, o.xLabel, { size: k * 1.04, anchor: 'middle', fill: th.ink });
  if (o.yLabel) s.text(box.x + k * 0.65, box.y + mh / 2, o.yLabel, { size: k * 1.04, anchor: 'middle', rotate: -90, fill: th.ink });
  if (coded) colorbar(s, box.x + left + mw + k * 1.3, box.y + k * 1.9, k, Math.min(mh - k * 3, k * 16), scale, vd, th, { label: o.valueLabel, steps: Array.from({ length: 48 }, (_, i) => blendHex(shade(vd[0] + ((i + 0.5) / 48) * (vd[1] - vd[0])), th.bg, 0.25)) });
}

/** data: { trials: [[t, ...], ...] } event times per trial. Dots show every event; the line is the smoothed rate, which has its own panel above so that each axis means one thing. */
export function eventRaster(s, box, data, o, th) {
  const T = data.trials, all = T.flat(), xd = o.xDomain || extent(all), h = o.bandwidth || (xd[1] - xd[0]) / 40, n = 200, X = Array.from({ length: n }, (_, i) => xd[0] + ((xd[1] - xd[0]) * i) / (n - 1)), rate = X.map((x) => sum(all.map((t) => Math.exp(-0.5 * ((x - t) / h) ** 2))) / (T.length * h * Math.sqrt(2 * Math.PI)));
  const split = box.h * 0.42, lw = th.font * 3.2, top = { ...box, h: split }, F = frame(s, top, th, { domain: xd, noLabels: true }, { domain: [0, Math.max(...rate) * 1.1], label: o.yLabel || 'Rate', grid: true });
  const pts = X.map((x, i) => [F.x(x), F.y(rate[i])]); s.poly([[pts[0][0], F.y(0)], ...pts, [pts[n - 1][0], F.y(0)]], { fill: th.cat[0], fillOpacity: 0.14 }).line(pts, { stroke: th.cat[0], width: th.lw * 1.2 });
  const y0 = box.y + split + th.font * 0.4, H = box.y + box.h - y0 - th.font * 3.1, G = frame(s, { x: F.plot.x, y: y0, w: F.plot.w + (box.x + box.w - F.plot.x - F.plot.w), h: box.y + box.h - y0 }, th, { domain: xd, label: o.xLabel }, { domain: [0, T.length], hide: true }, { top: 0, right: box.x + box.w - F.plot.x - F.plot.w });
  const rh = G.plot.h / T.length; T.forEach((t, i) => t.forEach((v) => s.seg(G.x(v), G.plot.y + (i + 0.15) * rh, G.x(v), G.plot.y + (i + 0.85) * rh, { stroke: th.ink, width: 1.1, opacity: 0.75 })));
  s.text(box.x + th.font * 0.65, G.plot.y + G.plot.h / 2, `${T.length} trials`, { size: th.font * 1.04, rotate: -90, anchor: 'middle', fill: th.ink });
  (o.references || []).forEach((r) => { const x = F.x(r.value); s.seg(x, F.plot.y, x, G.plot.y + G.plot.h, { stroke: th.ink2, width: 1.25, dash: [6, 4] }); if (r.label) s.text(x + 4, F.plot.y + th.font * 0.5, r.label, { size: th.small, fill: th.ink2, halo: th.bg }); });
}

/**
 * data: { categories: [...], series: [{ name, values, errors?, points?: [[...]] }] }.
 * options: stacked, share, references, values (print numbers).
 */
export function bars(s, box, data, o, th) {
  const C = data.categories, S = data.series, col = groupColors(s, S, th), m = S.length, tot = C.map((_, k) => sum(S.map((q) => q.values[k] || 0))), stack = o.stacked || o.share;
  const top = stack ? (o.share ? 1 : Math.max(...tot)) : Math.max(0, ...S.flatMap((q) => q.values.map((v, k) => Math.max(v + (q.errors?.[k] || 0), ...(q.points?.[k] || [v]))))), low = stack ? 0 : Math.min(0, ...S.flatMap((q) => q.values.map((v, k) => v - (q.errors?.[k] || 0))));
  const B = legend(s, box, m > 1 ? S.map((q, i) => ({ label: q.name, color: col[i], mark: 'rect' })) : [], th), F = frame(s, B, th, { cats: C, label: o.xLabel }, { domain: [low * 1.06, top * 1.08], label: o.yLabel, grid: true, format: o.share ? (t) => Math.round(t * 100) + '%' : undefined });
  (o.references || []).forEach((r) => reference(s, F, th, r));
  const w = Math.min(th.font * 2.4, (F.band.x * 0.72) / (stack ? 1 : m) - 2);
  C.forEach((c, k) => {
    let base = 0;
    S.forEach((q, i) => {
      const v = (q.values[k] || 0) / (o.share ? tot[k] || 1 : 1), x = stack ? F.x(k) - w / 2 : F.x(k) + (i - (m - 1) / 2) * (w + 2) - w / 2, y0 = F.y(base), y1 = F.y(base + v), end = !stack || i === m - 1;
      s.rect(x, y1 + (stack && i < m - 1 ? 1 : 0), w, y0 - y1 - (stack && i < m - 1 ? 1 : 0), { fill: col[i], fillOpacity: q.points ? 0.55 : 1, r: end ? 3 : 0, round: v < 0 ? 'bottom' : 'top', tip: `${c}, ${q.name || ''}: ${o.share ? Math.round(v * 100) + '%' : fmt(v)}` });
      (q.points?.[k] || []).forEach((p, j, a) => s.circle(x + w * (0.22 + (0.56 * (j + 0.5)) / a.length), F.y(p), th.dot * 0.75, { fill: col[i], stroke: th.bg, width: 1, tip: `${q.name}: ${fmt(+p.toPrecision(4))}` }));
      if (q.errors) { const X = x + w / 2, a = F.y(q.values[k] + q.errors[k]), b = F.y(q.values[k] - q.errors[k]); s.seg(X, a, X, b, { stroke: th.ink, width: 1.3 }).seg(X - 3.5, a, X + 3.5, a, { stroke: th.ink, width: 1.3 }).seg(X - 3.5, b, X + 3.5, b, { stroke: th.ink, width: 1.3 }); }
      if (o.values && !stack) s.text(x + w / 2, F.y(Math.max(q.values[k] + (q.errors?.[k] || 0), ...(q.points?.[k] || [0]))) - th.font * 0.75, fmt(q.values[k]), { size: th.small, anchor: 'middle', fill: th.ink });
      if (stack) base += v;
    });
  });
}
