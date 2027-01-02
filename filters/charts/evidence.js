// How large is the effect, and how sure are we? Forest, funnel, survival, waterfall, swimmer and lollipop charts.
import { textWidth } from './scene.js';
import { frame, padded, reference, groupColors, legend, endLabels, endLabelWidth, fmt, ticks } from './axes.js';
import { kaplanMeier, sum } from './stats.js';
import { blendHex, inkOn } from './theme.js';

/**
 * data: { groups: [{ name?, rows: [{ label, est, lo, hi, weight?, p?, summary? }] }] }
 * options: ratio (default true: log axis, line at 1), xLabel, estLabel, pLabel, favours [left, right], colorByRow (same row position = same colour).
 */
export function forest(s, box, data, o, th) {
  const G = data.groups, R = G.flatMap((g) => g.rows), ratio = o.ratio !== false, k = th.font, named = G.some((g) => g.name), lines = R.length + (named ? G.length * 1.25 : 0), f2 = (v) => (v < 0 ? '−' : '') + Math.abs(v).toFixed(o.decimals ?? 2);
  if (ratio && R.some((r) => r.lo <= 0)) throw new Error('forest: ratios must be above zero. Use { ratio: false } for differences.');
  const txt = (r) => `${f2(r.est)} (${f2(r.lo)}${ratio ? '–' : ' to '}${f2(r.hi)})`, lw = Math.max(...R.map((r) => textWidth(r.label, k, r.summary ? 600 : 400)), ...G.map((g) => textWidth(g.name || '', k, 600))) + k, ew = Math.max(textWidth(o.estLabel || (ratio ? 'Ratio (95% CI)' : 'Effect (95% CI)'), k, 600), ...R.map((r) => textWidth(txt(r), k))) + k * 1.2, hasP = R.some((r) => r.p !== undefined), pw = hasP ? k * 5 : 0;
  const head = k * 2, B = { x: box.x + lw, y: box.y + head, w: box.w - lw - ew - pw, h: box.h - head - (o.favours ? k * 1.5 : 0) }, xd = o.xDomain || padded([...R.flatMap((r) => [r.lo, r.hi]), ratio ? 1 : 0], { log: ratio, pad: 0.05 });
  const F = frame(s, B, th, { domain: xd, log: ratio, label: o.xLabel || (ratio ? 'Ratio, log scale' : 'Effect') }, { domain: [lines, 0], hide: true, reverse: false }, { top: 0, right: k * 0.5 }), rh = (B.w < box.w * 0.28 && s.warn('The columns of text leave little room for the intervals. Use a wider size, shorter labels, or leave out the P column.'), F.plot.h / lines), xe = F.plot.x + F.plot.w + k * 1.2, ref = ratio ? 1 : 0;
  s.text(xe, box.y + k * 0.8, o.estLabel || (ratio ? 'Ratio (95% CI)' : 'Effect (95% CI)'), { size: k, weight: 600, fill: th.ink }); if (hasP) s.text(box.x + box.w, box.y + k * 0.8, o.pLabel || '*P*', { size: k, weight: 600, anchor: 'end', fill: th.ink });
  s.seg(box.x, box.y + head - k * 0.35, box.x + box.w, box.y + head - k * 0.35, { stroke: th.axis, width: 1 });
  s.seg(F.x(ref), F.plot.y, F.x(ref), F.plot.y + F.plot.h, { stroke: th.ink2, width: 1.25, dash: [6, 4] });
  const wm = Math.max(...R.map((r) => r.weight || 0)); let row = 0;
  for (const g of G) {
    if (named) { row += 0.25; s.text(box.x, F.plot.y + (row + 0.5) * rh, g.name, { size: k, weight: 600, fill: th.ink }); row++; }
    g.rows.forEach((r, i) => {
      const y = F.plot.y + (row + 0.5) * rh, c = r.color || (o.colorByRow ? th.cat[i % th.cat.length] : th.cat[0]), tip = `${r.label}: ${txt(r)}`, lo = Math.max(r.lo, xd[0]), hi = Math.min(r.hi, xd[1]);
      s.text(box.x + (named ? k : 0), y, r.label, { size: k, weight: r.summary ? 600 : 400, fill: th.ink });
      if (r.summary) s.poly([[F.x(lo), y], [F.x(r.est), y - rh * 0.3], [F.x(hi), y], [F.x(r.est), y + rh * 0.3]], { fill: th.ink, tip });
      else {
        s.seg(F.x(lo), y, F.x(hi), y, { stroke: c, width: th.lw, tip });
        if (r.hi > xd[1]) s.poly([[F.x(xd[1]) + 5, y], [F.x(xd[1]) - 2, y - 4], [F.x(xd[1]) - 2, y + 4]], { fill: c });
        s.marker(wm ? 'square' : 'circle', F.x(r.est), y, wm ? Math.max(2, Math.min(rh * 0.42, k * 0.75) * Math.sqrt((r.weight || 0) / wm)) : th.dot * 1.15, { fill: c, tip });
      }
      s.text(xe, y, txt(r), { size: k, weight: r.summary ? 600 : 400, fill: th.ink }); if (r.p !== undefined) s.text(box.x + box.w, y, typeof r.p === 'string' ? r.p : fmtP(r.p), { size: k, anchor: 'end', fill: th.ink }); row++;
    });
  }
  if (o.favours) { const y = box.y + box.h - k * 0.7, x = F.x(ref); s.text(x - k, y, '← ' + o.favours[0], { size: th.small, anchor: 'end', fill: th.ink2 }).text(x + k, y, o.favours[1] + ' →', { size: th.small, fill: th.ink2 }); }
}
export const fmtP = (p) => { if (p >= 0.001) return p.toFixed(p >= 0.1 ? 2 : 3); const e = Math.floor(Math.log10(p)); return `${(p / 10 ** e).toFixed(1)}×10^{${e}}`; };

/** data: { studies: [{ effect, se, imputed?, name? }] }. The shaded surround marks where a study differs from the pooled effect at the 5% level. */
export function funnel(s, box, data, o, th) {
  const S = data.studies, w = (d) => 1 / d.se ** 2, pooled = o.pooled ?? sum(S.map((d) => d.effect * w(d))) / sum(S.map(w)), m = Math.max(...S.map((d) => d.se)) * 1.08, z = 1.96, xs = o.xDomain || padded([...S.map((d) => d.effect), pooled - z * m, pooled + z * m], { pad: 0.04 });
  const B = S.some((d) => d.imputed) ? legend(s, box, [{ label: 'Observed study', color: th.cat[0] }, { label: 'Imputed study', color: th.cat[0], mark: 'ring' }], th) : box, F = frame(s, B, th, { domain: xs, label: o.xLabel || 'Effect size' }, { domain: [m, 0], label: o.yLabel || 'Standard error (precise studies at the top)' });
  s.rect(F.plot.x, F.plot.y, F.plot.w, F.plot.h, { fill: th.band }).clip(F.plot, () => { const A = [F.x(pooled), F.y(0)], L = [F.x(pooled - z * m), F.y(m)], R = [F.x(pooled + z * m), F.y(m)]; s.poly([A, L, R], { fill: th.bg }).line([L, A, R], { stroke: th.muted, width: 1.2 }); });
  reference(s, F, th, { axis: 'x', value: pooled, label: `pooled ${fmt(+pooled.toFixed(2))}` });
  S.forEach((d) => s.circle(F.x(d.effect), F.y(d.se), th.dot * 1.1, { ...(d.imputed ? { fill: th.bg, stroke: th.cat[0], width: 1.5 } : { fill: th.cat[0], stroke: th.bg, width: 1 }), tip: `${d.name || 'Study'}: ${fmt(d.effect)}, SE ${fmt(d.se)}` }));
}

/**
 * data: { groups: [{ name, rows: [{ time, event: 0|1 }] }] }. Kaplan-Meier curves with 95% bands, censor ticks and a table of people at risk.
 * options: incidence (plot 1 - survival rising from zero, better for rare events), band, censors, stat (text for a test result you computed elsewhere), times.
 */
export function survival(s, box, data, o, th) {
  const G = data.groups, K = G.map((g) => kaplanMeier(g.rows)), col = groupColors(s, G, th), end = o.xMax || Math.max(...K.map((q) => q.end)), T = o.times || ticks(0, end, 6), k = th.font, inc = o.incidence, v = (p) => (inc ? 1 - p : p), tab = o.table === false ? 0 : k * (1.9 + G.length * 1.5);
  const ymax = inc ? Math.min(1, Math.max(...K.flatMap((q) => q.steps.map((p) => 1 - p.lo))) * 1.08) : 1, lw = o.table === false ? 0 : Math.max(...G.map((g) => textWidth(g.name, k))) + k * 1.4, B = { ...box, h: box.h - tab }, pre = k * 5.2, shift = Math.max(0, lw - pre);
  const F = frame(s, { ...B, x: B.x + shift, w: B.w - shift }, th, { domain: [0, end], label: o.xLabel || 'Time', ticks: T }, { domain: [0, ymax], label: o.yLabel || (inc ? 'Cumulative incidence' : 'Survival'), grid: true, format: (t) => +(t * 100).toPrecision(6) + '%' }, { right: endLabelWidth(G.map((g) => g.name), th) });
  s.clip({ ...F.plot, y: F.plot.y - 3, h: F.plot.h + 3 }, () => K.forEach((q, i) => {
    const st = [...q.steps, { ...q.steps[q.steps.length - 1], t: Math.min(q.end, end) }], walk = (f) => st.flatMap((p, j) => (j ? [[F.x(p.t), F.y(v(st[j - 1][f]))], [F.x(p.t), F.y(v(p[f]))]] : [[F.x(p.t), F.y(v(p[f]))]]));
    if (o.band !== false) s.poly([...walk('lo'), ...walk('hi').reverse()], { fill: col[i], fillOpacity: 0.15 });
    s.line(walk('s'), { stroke: col[i], width: th.lw * 1.15, tip: `${G[i].name}: ${G[i].rows.length} people, ${G[i].rows.filter((r) => r.event).length} events` });
    if (o.censors !== false) q.censored.forEach((c) => s.seg(F.x(c.t), F.y(v(c.s)) - 3.5, F.x(c.t), F.y(v(c.s)) + 3.5, { stroke: col[i], width: 1 }));
  }));
  endLabels(s, K.map((q, i) => ({ label: G[i].name, color: col[i], y: F.y(v(q.at(end))) })), F.plot.x + F.plot.w, th, F.plot.y, F.plot.y + F.plot.h);
  if (o.stat) s.text(F.plot.x + k, inc ? F.plot.y + k : F.plot.y + F.plot.h - k, o.stat, { size: k, fill: th.ink, halo: th.bg });
  if (tab) {
    const y = box.y + box.h - tab + k * 1.1; s.text(box.x, y, 'Number at risk', { size: k, weight: 600, fill: th.ink });
    G.forEach((g, i) => { const Y = y + (i + 1) * k * 1.5; s.text(box.x, Y, g.name, { size: k, fill: th.ink }); T.forEach((t) => s.text(F.x(t), Y, fmt(K[i].atRisk(t)), { size: k, anchor: 'middle', fill: th.ink })); });
  }
}

/** data: { rows: [{ id?, value, group? }] }. One bar per case, sorted. options: thresholds [{ value, label }], groups (fixed colour order), yLabel. */
export function waterfall(s, box, data, o, th) {
  const R = [...data.rows].sort((a, b) => b.value - a.value), names = o.groups || [...new Set(R.map((r) => r.group).filter(Boolean))], col = groupColors(s, names.map((n) => ({ name: n })), th), c = (r) => (r.group ? col[names.indexOf(r.group)] : th.cat[0]);
  const B = legend(s, box, names.map((n, i) => ({ label: n, color: col[i], mark: 'rect' })), th), F = frame(s, o.xLabel ? { ...B, h: B.h - th.font * 1.9 } : B, th, { domain: [0, R.length], hide: true }, { domain: o.yDomain || padded([0, ...R.map((r) => r.value)], { zero: true }), label: o.yLabel, grid: true, format: o.yFormat }), bw = F.plot.w / R.length, w = Math.min(24, bw - Math.min(2, bw * 0.2));
  R.forEach((r, i) => s.rect(F.plot.x + i * bw + (bw - w) / 2, F.y(0), w, F.y(r.value) - F.y(0), { fill: c(r), r: Math.min(3, w / 3), round: r.value < 0 ? 'bottom' : 'top', tip: `${r.id || 'Case ' + (i + 1)}: ${fmt(r.value)}${r.group ? ', ' + r.group : ''}` }));
  s.seg(F.plot.x, F.y(0), F.plot.x + F.plot.w, F.y(0), { stroke: th.axis, width: 1 });
  (o.thresholds || []).forEach((t) => { const y = F.y(t.value); s.seg(F.plot.x, y, F.plot.x + F.plot.w, y, { stroke: th.ink2, width: 1.25, dash: [6, 4] }); const right = t.value > 0; s.text(right ? F.plot.x + F.plot.w : F.plot.x + 4, y + (right ? -1 : 1) * th.font * 0.75, t.label, { size: th.small, anchor: right ? 'end' : 'start', fill: th.ink2, halo: th.bg }); });
  if (o.xLabel) s.text(F.plot.x + F.plot.w / 2, box.y + box.h - th.font * 0.4, o.xLabel, { size: th.font, anchor: 'middle', fill: th.ink });
}

/** data: { rows: [{ id?, duration, group?, ongoing?, events?: [{ t, type }] }] }. One bar per case, longest first. options: eventTypes (fixed order), phases [{ from, to, label }]. */
export function swimmer(s, box, data, o, th) {
  const R = [...data.rows].sort((a, b) => b.duration - a.duration), names = o.groups || [...new Set(R.map((r) => r.group).filter(Boolean))], types = o.eventTypes || [...new Set(R.flatMap((r) => (r.events || []).map((e) => e.type)))], shp = ['circle', 'diamond', 'triangle', 'square', 'star', 'cross'];
  if (types.length > 4) s.warn(`${types.length} event symbols are hard to tell apart at this size. Keep the ones that carry the message.`);
  const tint = names.map((_, i) => blendHex(th.cat[i], th.bg, 0.55)), ec = (i) => [th.ink, th.cat[7], th.cat[5], th.cat[6], th.cat[3], th.ink2][i % 6], k = th.font, items = [...names.map((n, i) => ({ label: n, color: tint[i], mark: 'rect' })), ...types.map((t, i) => ({ label: t, color: ec(i), mark: shp[i % 6] })), ...(R.some((r) => r.ongoing) ? [{ label: 'Ongoing →', color: th.bg, mark: 'dot' }] : [])];
  const B = legend(s, box, items, th), strip = o.phases ? k * 1.5 : 0, showIds = o.ids && B.h / R.length > k * 1.1, F = frame(s, { ...B, y: B.y + strip, h: B.h - strip }, th, { domain: [0, o.xMax || Math.max(...R.map((r) => r.duration)) * 1.04], label: o.xLabel, grid: true }, showIds ? { cats: R.map((r) => r.id), noLine: true } : { domain: [R.length, 0], hide: true }, { top: 0 }), rh = F.plot.h / R.length, h = Math.min(rh * 0.68, 16);
  (o.phases || []).forEach((p, i) => { const a = F.x(p.from), b = Math.min(F.x(p.to ?? Infinity), F.plot.x + F.plot.w); s.rect(a + 1, B.y, b - a - 2, strip - 3, { fill: th.band }).text((a + b) / 2, B.y + strip / 2 - 1.5, p.label, { size: th.small, anchor: 'middle', fill: th.ink }); if (i) s.seg(a, B.y + strip, a, F.plot.y + F.plot.h, { stroke: th.ink2, width: 1.25, dash: [6, 4] }); });
  R.forEach((r, i) => {
    const y = F.plot.y + (i + 0.5) * rh, x = F.x(r.duration); s.rect(F.plot.x, y - h / 2, x - F.plot.x, h, { fill: r.group ? tint[names.indexOf(r.group)] : blendHex(th.cat[0], th.bg, 0.55), r: 3, round: 'right', tip: `${r.id || 'Case ' + (i + 1)}: ${fmt(r.duration)}` });
    if (r.ongoing) s.seg(x, y, x + k * 0.8, y, { stroke: th.ink, width: 1.4 }).poly([[x + k * 1.25, y], [x + k * 0.7, y - 3.2], [x + k * 0.7, y + 3.2]], { fill: th.ink });
    (r.events || []).forEach((e) => { const j = types.indexOf(e.type); s.marker(shp[j % 6], F.x(e.t), y, Math.min(rh * 0.36, th.dot * 1.1), { fill: ec(j), stroke: th.bg, width: 0.8, tip: `${e.type} at ${fmt(e.t)}` }); });
  });
}

/**
 * data: { length, domains: [{ start, end, name }], variants: [{ pos, count, group?, label?, side?: 'up'|'down' }] }.
 * Stems above (and, for a second group, below) a bar showing the parts of the protein or gene.
 */
export function lollipop(s, box, data, o, th) {
  const V = data.variants, names = o.groups || [...new Set(V.map((v) => v.group).filter(Boolean))], col = groupColors(s, names.map((n) => ({ name: n })), th), c = (v) => (v.group ? col[names.indexOf(v.group)] : th.cat[0]), k = th.font, two = V.some((v) => v.side === 'down'), max = Math.max(...V.map((v) => v.count || 1));
  const B = legend(s, box, names.map((n, i) => ({ label: n, color: col[i] })), th), th2 = k * 1.9, lab = V.some((v) => v.label) ? k * 1.6 : k * 0.4, left = (o.yLabel ? k * 1.7 : 0) + (max > 1 ? textWidth(fmt(max), th.small) + k : 0), F = frame(s, { ...B, x: B.x + left, w: B.w - left }, th, { domain: [0, data.length], label: o.xLabel || 'Position' }, { domain: [0, 1], hide: true }, { top: 0 }), P = F.plot, avail = P.h - th2 - k * 0.8 - lab * (two ? 2 : 1), up = two ? avail / 2 : avail, yT = P.y + lab + up, yA = (v) => yT - ((v.count || 1) / max) * up * 0.95, yB = (v) => yT + th2 + ((v.count || 1) / max) * up * 0.95;
  if (max > 1) ticks(0, max, 4).filter((t) => t % 1 === 0).forEach((t) => { const y = yT - (t / max) * up * 0.95; s.seg(P.x, y, P.x + P.w, y, { stroke: th.grid, width: 1 }).text(P.x - k * 0.5, y, fmt(t), { size: th.small, anchor: 'end', fill: th.ink2 }); });
  V.forEach((v) => { const d = v.side === 'down', x = F.x(v.pos), y = d ? yB(v) : yA(v), r = th.dot * (max > 1 ? 0.95 + 0.9 * Math.sqrt((v.count || 1) / max) : 1.3); s.seg(x, d ? yT + th2 : yT, x, y, { stroke: th.muted, width: 1.4 }).circle(x, y, r, { fill: c(v), stroke: th.bg, width: 1.2, tip: `${v.label || 'Position ' + v.pos}: ${v.count || 1}` }); if (v.label) s.text(x, y + (d ? 1 : -1) * (r + k * 0.65), v.label, { size: th.small, anchor: 'middle', fill: th.ink, halo: th.bg }); });
  s.rect(P.x, yT + th2 * 0.28, P.w, th2 * 0.44, { fill: th.muted });
  data.domains.forEach((d, i) => { const x = F.x(d.start), w = F.x(d.end) - x, f = d.color || blendHex(th.cat[0], th.bg, i % 2 ? 0.35 : 0.1); s.rect(x, yT + 1, w, th2 - 2, { fill: f, r: 3, tip: `${d.name}: ${d.start} to ${d.end}` }); if (textWidth(d.name, th.small) < w - 6) s.text(x + w / 2, yT + th2 / 2, d.name, { size: th.small, anchor: 'middle', fill: inkOn(f) }); });
  if (o.yLabel) s.text(box.x + k * 0.5, yT - up / 2, o.yLabel, { size: k, anchor: 'middle', rotate: -90, fill: th.ink });
}
