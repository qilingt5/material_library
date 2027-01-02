// How are values spread? Ridgeline, raincloud (violin, box, points) and cumulative curves.
import { Path } from './scene.js';
import { frame, padded, reference, groupColors, legend, fmt } from './axes.js';
import { ordered } from './theme.js';
import { kde, box as tukey, num, quantile } from './stats.js';
import { rng } from '../utils.js';

const clean = (g) => g.map((x) => ({ ...x, values: num(x.values) })).filter((x) => x.values.length);

/** data: { groups: [{ name, values }] } in order, bottom row first. options: scale, overlap, points, references. */
export function ridgeline(s, box, data, o, th) {
  const G = clean(data.groups), n = G.length, col = o.palette ? groupColors(s, G, th) : ordered(o.scale || 'viridis', n), D = o.xDomain || padded(G.flatMap((g) => g.values), { pad: 0.03 }), over = o.overlap ?? 1.9;
  const K = G.map((g) => kde(g.values, { n: 160, bandwidth: o.bandwidth })), top = Math.max(...K.flatMap((k) => k.map((p) => p[1]))), lift = Math.max(...K.map((k, i) => (Math.max(...k.map((p) => p[1])) / (o.sameHeight ? Math.max(...k.map((p) => p[1])) : top)) * over - (n - i))), head = Math.max(th.font, (box.h * 0.86 * Math.max(0, lift)) / (n + Math.max(0, lift)));
  const F = frame(s, box, th, { domain: D, label: o.xLabel, grid: true, noLine: true }, { cats: G.map((g) => g.name).reverse(), label: o.yLabel, noLine: true, noText: true }, { style: 'none', top: head });
  for (let i = n - 1; i >= 0; i--) {
    const y0 = F.plot.y + F.plot.h - i * F.band.y, k = (F.band.y * over) / (o.sameHeight ? Math.max(...K[i].map((p) => p[1])) : top), pts = K[i].map(([x, d]) => [F.x(x), y0 - d * k]);
    s.seg(F.plot.x, y0, F.plot.x + F.plot.w, y0, { stroke: th.axis, width: 0.8, opacity: 0.6 });
    s.path(new Path().M(pts[0][0], y0).line(pts, false).L(pts[pts.length - 1][0], y0).Z(), { fill: col[i], fillOpacity: 0.92, tip: `${G[i].name}: median ${quantile(G[i].values, 0.5).toPrecision(3)}, n = ${G[i].values.length}` });
    s.line(pts, { stroke: th.bg, width: 1.6 }).text(F.plot.x - th.font * 0.7, y0 - th.font * 0.45, G[i].name, { size: th.font, anchor: 'end', fill: th.ink });
  }
  (o.references || []).forEach((r) => reference(s, F, th, { axis: 'x', ...r }));
}

/**
 * data: { groups: [{ name, values }] }. Half violin, box and every point.
 * options: layers ['cloud','box','points'], full (two-sided violin), references [{ value, label }], compare [{ a, b, text }], scale (ordered groups), bounds [min, max].
 */
export function raincloud(s, box, data, o, th) {
  const G = clean(data.groups), L = o.layers || ['cloud', 'box', 'points'], col = o.scale ? ordered(o.scale, G.length) : o.sameColor ? G.map((g) => g.color || th.cat[0]) : groupColors(s, G, th), all = G.flatMap((g) => g.values), cmp = o.compare || [];
  const few = G.filter((g) => g.values.length < 15); if (L.includes('cloud') && few.length) s.warn(`${few.map((g) => g.name).join(', ')}: fewer than 15 values, so the density shape is mostly smoothing. Consider layers: ['box', 'points'].`);
  const D = o.yDomain || padded(all), span = D[1] - D[0]; if (cmp.length && !o.yDomain) D[1] += span * 0.09 * cmp.length;
  const names = o.showN === false ? G.map((g) => g.name) : G.map((g) => `${g.name}`), B = { ...box, h: box.h - (o.showN === false ? 0 : th.font * 1.2) };
  const F = frame(s, B, th, { cats: names, label: undefined, noLine: false }, { domain: D, label: o.yLabel, log: o.yLog, grid: o.grid ?? true });
  const bw = F.band.x, cw = Math.min(bw * (o.full ? 0.4 : 0.38), 70), peak = Math.max(...G.map((g) => Math.max(...kde(g.values).map((p) => p[1]))));
  (o.references || []).forEach((r) => reference(s, F, th, r));
  G.forEach((g, i) => {
    const c = F.x(i), b = tukey(g.values), rnd = rng((o.seed || 1) + i * 97), cx = o.full ? c : c - bw * 0.05, pw = Math.min(bw * 0.24, 46);
    if (L.includes('cloud')) {
      const K = kde(g.values, { bandwidth: o.bandwidth }), k = cw / (o.sameWidth ? Math.max(...K.map((p) => p[1])) : peak), lf = K.map(([v, d]) => [cx - d * k, F.y(v)]), rt = o.full ? K.map(([v, d]) => [cx + d * k, F.y(v)]).reverse() : [[cx, F.y(K[K.length - 1][0])], [cx, F.y(K[0][0])]];
      s.poly([...lf, ...rt], { fill: col[i], fillOpacity: 0.55, tip: `${g.name}: median ${b.q2.toPrecision(3)}, IQR ${b.q1.toPrecision(3)} to ${b.q3.toPrecision(3)}, n = ${g.values.length}` });
    }
    const px = o.full || !L.includes('cloud') ? c : c + bw * 0.06 + pw / 2 + (L.includes('box') ? bw * 0.07 : 0);
    if (L.includes('points')) g.values.forEach((v) => s.circle(px + (rnd() - 0.5) * pw, F.y(v), Math.max(1.5, Math.min(th.dot * 0.85, 26 / Math.sqrt(g.values.length))), { fill: col[i], tip: `${g.name}: ${fmt(v)}`, opacity: g.values.length > 150 ? 0.35 : 0.65 }));
    if (L.includes('box')) {
      const w = o.full || !L.includes('cloud') ? Math.min(bw * 0.2, 14) : Math.min(bw * 0.09, 11), x = o.full || !L.includes('cloud') ? c : c + bw * 0.035, st = { stroke: th.ink, width: 1.2 };
      s.seg(x, F.y(b.hi), x, F.y(b.lo), st).rect(x - w / 2, F.y(b.q3), w, F.y(b.q1) - F.y(b.q3), { ...st, fill: th.bg }).seg(x - w / 2, F.y(b.q2), x + w / 2, F.y(b.q2), { stroke: th.ink, width: 2.4 });
    }
    if (o.showN !== false) s.text(c, B.y + B.h + th.font * 0.5, `n = ${g.values.length}`, { size: th.small, anchor: 'middle', fill: th.ink2 });
  });
  cmp.forEach((c, k) => { const at = (v) => (typeof v === 'number' ? v : G.findIndex((g) => g.name === v)), x0 = F.x(at(c.a)), x1 = F.x(at(c.b)), y = F.y(D[1]) + (cmp.length - k) * th.font * 1.5; s.line([[x0, y + 4], [x0, y], [x1, y], [x1, y + 4]], { stroke: th.ink, width: 1 }).text((x0 + x1) / 2, y - th.font * 0.65, c.text, { size: th.font, anchor: 'middle', fill: th.ink }); });
}

/** data: { groups: [{ name, values }] }. Cumulative share of values at or below x; exact where a violin is approximate. */
export function ecdf(s, box, data, o, th) {
  const G = clean(data.groups), col = o.scale ? ordered(o.scale, G.length) : groupColors(s, G, th), D = o.xDomain || padded(G.flatMap((g) => g.values), { pad: 0.03 });
  const B = legend(s, box, G.length > 1 ? G.map((g, i) => ({ label: g.name, color: col[i], mark: 'line' })) : [], th);
  const F = frame(s, B, th, { domain: D, label: o.xLabel }, { domain: [0, 1], label: o.yLabel || 'Cumulative share', grid: true, format: (v) => Math.round(v * 100) + '%' }, { top: th.font * (o.references?.length ? 1.6 : 0.5) });
  (o.references || []).forEach((r) => reference(s, F, th, { axis: 'x', above: true, ...r }));
  G.forEach((g, i) => {
    const v = [...g.values].sort((a, b) => a - b), p = new Path().M(F.x(D[0]), F.y(0)); v.forEach((x, k) => p.L(F.x(x), F.y(k / v.length)).L(F.x(x), F.y((k + 1) / v.length))); p.L(F.x(D[1]), F.y(1));
    s.path(p, { stroke: col[i], width: th.lw, tip: `${g.name}: median ${quantile(v, 0.5).toPrecision(3)}` });
  });
}
