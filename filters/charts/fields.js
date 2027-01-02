// Which state holds where? Continuous fields with contours, spectrograms and phase diagrams.
import { Path } from './scene.js';
import { frame, colorbar, ticks, legend, fmt } from './axes.js';
import { colorAt, DIVERGING, blendHex, SHAPES, lum } from './theme.js';
import { extent, num, contour } from './stats.js';

/**
 * data: { z: [[rows from the top]], x: [min, max], y: [bottom, top], lines?: [[second field, same shape]], path?: [[x, y]] }.
 * options: scale, domain, center, levels (number of filled classes, or 0 for smooth), contours (lines of z), valueLabel, lineLabel, resolution.
 */
export function field(s, box, data, o, th) {
  const Z = data.z, H = Z.length, W = Z[0].length, all = num(Z.flat()), k = th.font, D0 = o.domain || extent(all), div = o.center !== undefined, m = div ? Math.max(D0[1] - o.center, o.center - D0[0]) : 0, D = div ? [o.center - m, o.center + m] : D0, scale = o.scale || (div ? 'blue-red' : 'viridis'); if (DIVERGING.has(scale) && !div) s.warn(`The scale "${scale}" needs a midpoint. Set center, or use 'viridis'.`);
  const edges = o.levels ? ticks(...D, o.levels) : null, cls = edges ? [D[0], ...edges.filter((e) => e > D[0] && e < D[1]), D[1]] : null, col = (v) => { if (!Number.isFinite(v)) return null; let t = (v - D[0]) / (D[1] - D[0] || 1); if (cls) { let i = 0; while (i < cls.length - 2 && v >= cls[i + 1]) i++; t = ((cls[i] + cls[i + 1]) / 2 - D[0]) / (D[1] - D[0]); } return colorAt(scale, Math.round(t * 200) / 200); };
  const vl = o.valueLabel ? k * 1.7 : 0, F = frame(s, { ...box, y: box.y + vl, h: box.h - vl, w: box.w - k * 5.2 }, th, { domain: data.x, label: o.xLabel, log: false }, { domain: data.y, label: o.yLabel }, { style: 'open', top: k * 0.4, right: k }), P = F.plot, nx = Math.min(o.resolution || (o.levels ? 480 : 220), Math.round(P.w)), ny = Math.round((nx * P.h) / P.w), at = (u, v) => { const x = u * (W - 1), y = v * (H - 1), i = Math.min(W - 2, Math.floor(x)), j = Math.min(H - 2, Math.floor(y)), a = x - i, b = y - j, q = [Z[j][i], Z[j][i + 1], Z[j + 1][i], Z[j + 1][i + 1]]; return q.every(Number.isFinite) ? (q[0] * (1 - a) + q[1] * a) * (1 - b) + (q[2] * (1 - a) + q[3] * a) * b : NaN; };
  s.grid(P.x, P.y, P.w, P.h, Array.from({ length: ny }, (_, j) => Array.from({ length: nx }, (_, i) => col(at((i + 0.5) / nx, (j + 0.5) / ny)))));
  const px = ([i, j]) => [P.x + (i / (W - 1)) * P.w, P.y + (j / (H - 1)) * P.h], iso = (A, L, st, lab) => L.forEach((lv) => contour(A, lv).forEach((ln) => { const q = ln.map(px), len = q.reduce((a, p, i) => (i ? a + Math.hypot(p[0] - q[i - 1][0], p[1] - q[i - 1][1]) : 0), 0); s.line(q, st); if (lab && len > k * 9) { const i = Math.floor(q.length * 0.5), [x, y] = q[i], [x1, y1] = q[Math.min(q.length - 1, i + 2)], [xa, ya] = q[Math.max(0, i - 2)]; let a = (Math.atan2(y1 - ya, x1 - xa) * 180) / Math.PI; if (a > 90) a -= 180; if (a < -90) a += 180; if (x > P.x + k * 2 && x < P.x + P.w - k * 2 && y > P.y + k && y < P.y + P.h - k) s.text(x, y, fmt(lv), { size: th.small, anchor: 'middle', rotate: a, fill: st.stroke, halo: lum(st.stroke) > 0.5 ? '#222222' : '#ffffff' }); } }));
  s.clip(P, () => { if (o.contours) iso(Z, Array.isArray(o.contours) ? o.contours : ticks(...D, o.contours === true ? 6 : o.contours), { stroke: '#ffffff', width: 1, opacity: 0.8 }, o.contourLabels); if (data.lines) iso(data.lines, o.lineLevels || ticks(...extent(num(data.lines.flat())), 7), { stroke: '#191919', width: 1 }, true); if (data.path) s.line(data.path.map(([x, y]) => [F.x(x), F.y(y)]), { stroke: '#ffffff', width: th.lw * 1.5, cap: 'round' }); });
  s.rect(P.x, P.y, P.w, P.h, { stroke: th.axis, width: 1 });
  colorbar(s, P.x + P.w + k * 1.4, P.y, k, P.h, scale, D, th, {}); if (o.valueLabel) s.text(box.x + box.w, box.y + k * 0.6, o.valueLabel, { size: k, anchor: 'end', fill: th.ink });
  (o.labels || []).forEach((l) => s.text(F.x(l.x), F.y(l.y), l.text, { size: k, weight: 600, anchor: 'middle', fill: '#ffffff', halo: '#222222' }));
}

/**
 * data: { regions: [{ name, polygon: [[x, y]], color?, at?: [x, y] }], lines?: [{ name?, points, dash? }], points?: [{ name, points: [[x, y, error?]], shape? }] }.
 * Regions are tinted and named in place; measured points sit on top.
 */
export function phase(s, box, data, o, th) {
  const R = data.regions || [], Q = data.points || [], all = [...R.flatMap((r) => r.polygon), ...Q.flatMap((q) => q.points), ...(data.lines || []).flatMap((l) => l.points)], xd = o.xDomain || extent(all.map((p) => p[0])), yd = o.yDomain || extent(all.map((p) => p[1])), k = th.font, pc = Q.map((q, i) => q.color || [th.ink, th.cat[7], th.cat[5], th.cat[6]][i % 4]);
  const B = legend(s, box, Q.map((q, i) => ({ label: q.name, color: pc[i], mark: q.shape || SHAPES[i % 5] })), th), F = frame(s, B, th, { domain: xd, label: o.xLabel, log: o.xLog }, { domain: yd, label: o.yLabel, log: o.yLog }, { top: k * 0.4 }), cen = (p) => { let a = 0, x = 0, y = 0; p.forEach((c, i) => { const d = p[(i + 1) % p.length], w = c[0] * d[1] - d[0] * c[1]; a += w; x += (c[0] + d[0]) * w; y += (c[1] + d[1]) * w; }); return Math.abs(a) < 1e-9 ? p[0] : [x / (3 * a), y / (3 * a)]; };
  s.clip(F.plot, () => { R.forEach((r, i) => s.poly(r.polygon.map(([x, y]) => [F.x(x), F.y(y)]), { fill: blendHex(r.color || th.cat[i % th.cat.length], th.bg, 0.72), stroke: th.bg, width: 1.5, tip: r.name })); (data.lines || []).forEach((l) => s.path(l.smooth === false ? new Path().line(l.points.map(([x, y]) => [F.x(x), F.y(y)])) : new Path().curve(l.points.map(([x, y]) => [F.x(x), F.y(y)])), { stroke: th.ink2, width: 1.4, dash: l.dash ? [6, 4] : undefined })); });
  R.forEach((r) => { const c = r.at || cen(r.polygon.map(([x, y]) => [F.x(x), F.y(y)])), [x, y] = r.at ? [F.x(r.at[0]), F.y(r.at[1])] : c; s.text(x, y, r.name, { size: k * 1.1, weight: 600, anchor: 'middle', fill: th.ink }); });
  (data.lines || []).forEach((l) => { if (l.name) { const p = l.points[Math.floor(l.points.length * (l.labelAt ?? 0.7))]; s.text(F.x(p[0]) + 4, F.y(p[1]) - k * 0.8, l.name, { size: th.small, fill: th.ink2, halo: th.bg }); } });
  Q.forEach((q, i) => q.points.forEach((p) => { const x = F.x(p[0]), y = F.y(p[1]); if (p[2]) { const a = F.y(p[1] + p[2]), b = F.y(p[1] - p[2]); s.seg(x, a, x, b, { stroke: pc[i], width: 1.2 }).seg(x - 3, a, x + 3, a, { stroke: pc[i], width: 1.2 }).seg(x - 3, b, x + 3, b, { stroke: pc[i], width: 1.2 }); } s.marker(q.shape || SHAPES[i % 5], x, y, th.dot * 1.15, { fill: pc[i], stroke: th.bg, width: 1, tip: `${q.name}: ${fmt(p[0])}, ${fmt(p[1])}` }); }));
}
