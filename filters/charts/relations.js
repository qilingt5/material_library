// How does one measure change with another? Scatter with fits, margins, spokes and labels.
import { frame, padded, reference, groupColors, legend, fmt } from './axes.js';
import { textWidth } from './scene.js';
import { SHAPES } from './theme.js';
import { linearFit, kde, centre, extent } from './stats.js';

/**
 * data: { groups: [{ name, points: [[x, y, size?, label?]] }] }
 * options: fit 'linear', marginals, spokes (lines to the group centre), direct (names on the cloud instead of a legend), equal (same unit length on both axes),
 * xLog, yLog, sizeLabel, references, bare (arrows instead of axes, for t-SNE and UMAP maps).
 */
export function scatter(s, box, data, o, th) {
  const G = data.groups, P = G.flatMap((g) => g.points), col = groupColors(s, G, th, { allPairs: !o.direct }), shape = (i) => G[i].shape || (G.length > 3 && !o.direct ? SHAPES[i % SHAPES.length] : 'circle');
  const sized = P.some((p) => Number.isFinite(p[2])), smax = sized ? Math.max(...P.map((p) => p[2] || 0)) : 1, rad = (p) => (sized ? Math.max(1.6, Math.sqrt((p[2] || 0) / smax) * th.font * (o.maxSize || 2)) : Math.max(1.5, Math.min(th.dot, 90 / Math.sqrt(P.length))));
  let B = { ...box }, items = G.length > 1 && !o.direct ? G.map((g, i) => ({ label: g.name, color: col[i], mark: shape(i) === 'circle' ? 'dot' : shape(i) })) : [];
  B = legend(s, B, items, th);
  const m = o.marginals ? Math.min(box.h, box.w) * 0.15 : 0, xl = o.xLabel, yl = o.yLabel;
  let xd = o.xDomain || padded(P.map((p) => p[0]), { log: o.xLog, pad: sized ? 0.12 : undefined }), yd = o.yDomain || padded(P.map((p) => p[1]), { log: o.yLog, pad: sized ? 0.12 : undefined });
  const keyW = sized && o.sizeLabel ? Math.max(th.font * (o.maxSize || 2) * 2 + th.font * 4, textWidth(o.sizeLabel, th.small) + th.font) : 0, inner = { x: B.x, y: B.y + m, w: B.w - m - keyW, h: B.h - m };
  if (o.equal) { const w = inner.w - th.font * 5, h = inner.h - th.font * 4, k = Math.max((xd[1] - xd[0]) / w, (yd[1] - yd[0]) / h), c = (d, L) => { const q = (d[0] + d[1]) / 2; return [q - (k * L) / 2, q + (k * L) / 2]; }; xd = c(xd, w); yd = c(yd, h); }
  const F = frame(s, inner, th, { domain: xd, label: o.bare ? undefined : xl, log: o.xLog, hide: o.bare }, { domain: yd, label: o.bare ? undefined : yl, log: o.yLog, hide: o.bare, grid: o.grid ?? (!o.bare && !o.fit) }, { style: o.bare ? 'none' : 'open', top: m ? 2 : th.font * 0.5 });
  if (o.bare) { const a = th.font * 3.2, x = F.plot.x + 4, y = F.plot.y + F.plot.h - 4, st = { stroke: th.ink2, width: 1.2 }; s.line([[x, y - a], [x, y], [x + a, y]], st).poly([[x + a + 5, y], [x + a, y - 3], [x + a, y + 3]], { fill: th.ink2 }).poly([[x, y - a - 5], [x - 3, y - a], [x + 3, y - a]], { fill: th.ink2 }).text(x + a + 9, y, xl || '', { size: th.small, fill: th.ink2 }).text(x, y - a - th.font, yl || '', { size: th.small, fill: th.ink2, anchor: 'start' }); }
  (o.references || []).forEach((r) => reference(s, F, th, r));
  const fits = o.fit ? G.map((g) => (g.points.length > 2 ? linearFit(g.points.map((p) => [o.xLog ? Math.log10(p[0]) : p[0], o.yLog ? Math.log10(p[1]) : p[1]])) : null)) : [];
  s.clip(F.plot, () => {
    fits.forEach((f, i) => { if (!f) return; const [a, b] = extent(G[i].points.map((p) => (o.xLog ? Math.log10(p[0]) : p[0]))), X = Array.from({ length: 41 }, (_, k) => a + ((b - a) * k) / 40), un = (v) => (o.yLog ? 10 ** v : v), ux = (v) => (o.xLog ? 10 ** v : v); s.poly([...X.map((x) => [F.x(ux(x)), F.y(un(f.at(x)[1]))]), ...X.slice().reverse().map((x) => [F.x(ux(x)), F.y(un(f.at(x)[2]))])], { fill: col[i], fillOpacity: 0.16 }); });
    G.forEach((g, i) => {
      if (o.spokes) { const c = centre(g.points); g.points.forEach((p) => s.seg(F.x(c[0]), F.y(c[1]), F.x(p[0]), F.y(p[1]), { stroke: col[i], width: 0.8, opacity: 0.35 })); }
      g.points.forEach((p) => s.marker(shape(i), F.x(p[0]), F.y(p[1]), rad(p), { fill: col[i], opacity: g.opacity ?? (P.length > 400 ? 0.5 : 0.75), tip: `${p[3] ? p[3] + ': ' : ''}${g.name ? g.name + ', ' : ''}x = ${fmt(+p[0].toPrecision(4))}, y = ${fmt(+p[1].toPrecision(4))}` }));
      if (o.spokes) { const c = centre(g.points); s.marker(shape(i), F.x(c[0]), F.y(c[1]), th.dot * 1.9, { fill: col[i], stroke: th.bg, width: 2 }); }
    });
    fits.forEach((f, i) => { if (!f) return; const [a, b] = extent(G[i].points.map((p) => (o.xLog ? Math.log10(p[0]) : p[0]))), q = (x) => [F.x(o.xLog ? 10 ** x : x), F.y(o.yLog ? 10 ** f.at(x)[0] : f.at(x)[0])]; s.line([q(a), q(b)], { stroke: col[i], width: th.lw * 1.3, tip: `${G[i].name || 'Fit'}: slope ${f.slope.toPrecision(3)}, R² = ${f.r2.toFixed(2)}, n = ${f.n}` }); });
  });
  if (o.pointLabels ?? P.filter((p) => p[3]).length <= 30) P.forEach((p) => { if (!p[3]) return; const x = F.x(p[0]), d = rad(p) + 3, left = x + d + textWidth(String(p[3]), th.small) > F.plot.x + F.plot.w; s.text(left ? x - d : x + d, F.y(p[1]), p[3], { size: th.small, anchor: left ? 'end' : 'start', fill: th.ink, halo: th.bg }); });
  if (o.direct) G.forEach((g) => { const c = centre(g.points); s.text(F.x(c[0]), F.y(c[1]), g.name, { size: th.font * 1.05, weight: 600, anchor: 'middle', fill: th.ink, halo: th.bg }); });
  if (m) G.forEach((g, i) => {
    const gap = 5, side = (k, log) => { const v = g.points.map((p) => (log ? Math.log10(p[k]) : p[k])); return kde(v).map(([a, d]) => [log ? 10 ** a : a, d]); };
    const scale = (k, log) => Math.max(...G.flatMap((q) => kde(q.points.map((p) => (log ? Math.log10(p[k]) : p[k]))).map((p) => p[1])));
    const kx = side(0, o.xLog), ky = side(1, o.yLog), hx = (m - gap) / scale(0, o.xLog), hy = (m - gap) / scale(1, o.yLog), ty = F.plot.y - gap, rx = F.plot.x + F.plot.w + gap;
    const a = kx.map(([v, d]) => [F.x(v), ty - d * hx]), b = ky.map(([v, d]) => [rx + d * hy, F.y(v)]), st = { fill: col[i], fillOpacity: 0.3 };
    s.poly([[a[0][0], ty], ...a, [a[a.length - 1][0], ty]], st).line(a, { stroke: col[i], width: 1.4 }).poly([[rx, b[0][1]], ...b, [rx, b[b.length - 1][1]]], st).line(b, { stroke: col[i], width: 1.4 });
  });
  if (sized && o.sizeLabel) {
    const v = [1, 0.4, 0.08].map((k) => +(smax * k).toPrecision(1)), R = (q) => Math.sqrt(q / smax) * th.font * (o.maxSize || 2), R0 = R(v[0]), x = box.x + box.w - keyW + th.font, y = F.plot.y + R0 * 2 + th.font * 1.6;
    s.text(x, F.plot.y + th.font * 0.6, o.sizeLabel, { size: th.small, fill: th.ink2, halo: th.bg }); v.forEach((q) => { const r = R(q), ty = y - 2 * r; s.circle(x + R0, y - r, r, { stroke: th.ink2, width: 1, fill: null }).seg(x + R0, ty, x + R0 * 2 + 8, ty, { stroke: th.ink2, width: 0.7 }).text(x + R0 * 2 + 11, ty, fmt(q), { size: th.small, fill: th.ink2 }); });
  }
}
