// Data that is circular, or has many cross-links: chord, wind rose, radar.
import { Path, sector, textWidth } from './scene.js';
import { legend, groupColors, fmt, ticks } from './axes.js';
import { ordered } from './theme.js';
import { sum } from './stats.js';
const TAU = Math.PI * 2;

/** data: { names, matrix } with matrix[i][j] = flow from i to j. Ribbons take the colour of their source and start further out than they end. options: highlight (names kept in colour), unit. */
export function chord(s, box, data, o, th) {
  const { names, matrix: M } = data, n = names.length, k = th.font, col = groupColors(s, names.map((m) => ({ name: m })), th), out = M.map(sum), inn = names.map((_, j) => sum(M.map((r) => r[j]))), tot = sum(out) + sum(inn), gap = 0.045, full = TAU - gap * n, lw = Math.max(...names.map((m) => textWidth(m, k, 600))), cx = box.x + box.w / 2, cy = box.y + box.h / 2, R = Math.min(box.w / 2 - lw - k * 1.4, box.h / 2 - k * 2.2), r1 = R - k * 0.95, pt = (a, r) => [cx + r * Math.sin(a), cy - r * Math.cos(a)];
  let a = 0; const arcs = names.map((_, i) => { const w = ((out[i] + inn[i]) / tot) * full, q = { a0: a, a1: a + w }; a += w + gap; return q; }), cur = arcs.map((q) => q.a0), slots = [];
  const order = (i) => names.map((_, j) => (i + n - j) % n || n).map((v, j) => [v, j]).sort((x, y) => x[0] - y[0]).map((x) => x[1]);
  names.forEach((_, i) => order(i).forEach((j) => { for (const [f, t] of i === j ? [[i, i]] : [[i, j], [j, i]]) { const v = M[f][t]; if (!v) continue; const w = (v / tot) * full, key = `${f}>${t}`, sl = (slots[key] = slots[key] || { f, t, v }); if (f === i) { sl.s = [cur[i], cur[i] + w]; cur[i] += w; } if (t === i) { sl.e = [cur[i], cur[i] + w]; cur[i] += w; } } }));
  Object.values(slots).sort((x, y) => y.v - x.v).forEach((q) => {
    const on = !o.highlight || o.highlight.includes(names[q.f]), rs = r1 - 2, re = r1 - k * 0.9, h = Math.PI / 2, p = new Path().arc(cx, cy, rs, q.s[0] - h, q.s[1] - h, true), e0 = pt(q.e[0], re), b = 0.12, c0 = pt(q.s[1], rs * b), c1 = pt(q.e[0], re * b); p.C(...c0, ...c1, ...e0); p.arc(cx, cy, re, q.e[0] - h, q.e[1] - h, false); p.C(...pt(q.e[1], re * b), ...pt(q.s[0], rs * b), ...pt(q.s[0], rs)).Z();
    s.path(p, { fill: on ? col[q.f] : th.muted, fillOpacity: on ? 0.55 : 0.28, stroke: th.bg, width: 0.8, tip: `${names[q.f]} to ${names[q.t]}: ${fmt(q.v)}${o.unit ? ' ' + o.unit : ''}` });
  });
  arcs.forEach((q, i) => { s.path(sector(cx, cy, r1, R, q.a0, q.a1), { fill: col[i], tip: `${names[i]}: ${fmt(out[i])} out, ${fmt(inn[i])} in` }); const m = (q.a0 + q.a1) / 2, [x, y] = pt(m, R + k * (1 + 0.7 * Math.abs(Math.cos((q.a0 + q.a1) / 2)))), sn = Math.sin(m), an = Math.abs(sn) < 0.25 ? 'middle' : sn > 0 ? 'start' : 'end', dy = Math.abs(sn) < 0.25 ? (Math.cos(m) > 0 ? -k * 1.1 : k * 0.2) : -k * (0.55 + 0.55 * Math.cos(m)); s.text(x, y + dy, names[i], { size: k, weight: 600, anchor: an, fill: th.ink }).text(x, y + dy + k * 1.15, `${fmt(out[i])} out, ${fmt(inn[i])} in`, { size: th.small, anchor: an, fill: th.ink2 }); });
}

/** data: { directions?: [names], series: [{ name, values: [n] }] } from north, clockwise. Stacked. options: ordered (default true: one hue, light to dark), unit, ringLabelAngle. */
export function rose(s, box, data, o, th) {
  const S = data.series, n = S[0].values.length, k = th.font, col = o.ordered === false ? groupColors(s, S, th) : S.length > 1 ? ordered(o.scale || 'blues', S.length, 0.28, 0.95) : [th.cat[0]], B = legend(s, box, S.length > 1 ? S.map((q, i) => ({ label: q.name, color: col[i], mark: 'rect' })) : [], th, { title: o.legendTitle }), cx = B.x + B.w / 2, cy = B.y + B.h / 2, R = Math.min(B.w, B.h) / 2 - k * 1.9, tot = Array.from({ length: n }, (_, i) => sum(S.map((q) => q.values[i]))), T = ticks(0, Math.max(...tot), 4).filter((t) => t > 0), step = T[1] ? T[1] - T[0] : T[0], max = T[T.length - 1] >= Math.max(...tot) ? T[T.length - 1] : (T.push(+(T[T.length - 1] + step).toPrecision(8)), T[T.length - 1]), r = (v) => (v / max) * R, w = TAU / n, D = data.directions || { 4: 'N E S W'.split(' '), 8: 'N NE E SE S SW W NW'.split(' ') }[n] || (n === 16 ? 'N  NE  E  SE  S  SW  W  NW  '.split(' ') : Array.from({ length: n }, (_, i) => (i % Math.round(n / 12 || 1) === 0 ? Math.round((i * 360) / n) + '°' : '')));
  T.forEach((t) => s.circle(cx, cy, r(t), { stroke: th.grid, width: 1, fill: null })); for (let i = 0; i < 8; i++) s.seg(cx, cy, cx + R * Math.sin((i * TAU) / 8), cy - R * Math.cos((i * TAU) / 8), { stroke: th.grid, width: 1 });
  const base = Array(n).fill(0); S.forEach((q, j) => q.values.forEach((v, i) => { if (v > 0) s.path(sector(cx, cy, r(base[i]), r(base[i] + v), i * w - w * 0.44, i * w + w * 0.44), { fill: col[j], stroke: th.bg, width: 0.8, tip: `${D[i] || Math.round((i * 360) / n) + '°'}, ${q.name || ''}: ${fmt(v)}${o.unit || ''}` }); base[i] += v; }));
  const low = tot.map((v, i) => [v + tot[(i + 1) % n], i]).sort((a, b) => a[0] - b[0])[0][1], la = o.ringLabelAngle ?? (low + 0.5) * w; T.forEach((t) => s.text(cx + r(t) * Math.sin(la), cy - r(t) * Math.cos(la), fmt(t) + (o.unit || ''), { size: th.small, anchor: 'middle', fill: th.ink2, halo: th.bg }));
  D.forEach((d, i) => { if (d) s.text(cx + (R + k * 1.1) * Math.sin(i * w), cy - (R + k * 0.95) * Math.cos(i * w), d, { size: k, weight: 600, anchor: 'middle', fill: th.ink }); });
}

/** data: { axes: [names], series: [{ name, values }], reference?: { name, values } }. One panel per series, because overlaid outlines hide each other. options: max, overlay (up to two series). */
export function radar(s, box, data, o, th) {
  const A = data.axes, S = data.series, n = A.length, k = th.font, top = Math.max(...S.flatMap((q) => q.values), ...(data.reference?.values || [])), tk = ticks(0, top, 4), max = o.max || (tk[tk.length - 1] >= top ? tk[tk.length - 1] : +(tk[tk.length - 1] + tk[1]).toPrecision(8)), over = o.overlay && S.length <= 2, panels = over ? [S] : S.map((q) => [q]), col = groupColors(s, S, th), cols = Math.min(panels.length, Math.max(1, Math.round(Math.sqrt((panels.length * box.w) / box.h)))), rows = Math.ceil(panels.length / cols);
  if (o.overlay && S.length > 2) s.warn('Overlaid radar outlines hide each other past two series, so each has its own panel.');
  const B = legend(s, box, [...(over ? S.map((q, i) => ({ label: q.name, color: col[i], mark: 'line' })) : []), ...(data.reference ? [{ label: data.reference.name, color: th.ink2, mark: 'dash' }] : [])], th), W = B.w / cols, H = B.h / rows, lw = Math.max(...A.map((a) => textWidth(a, th.small)));
  panels.forEach((P, pi) => {
    const px = B.x + (pi % cols) * W, py = B.y + Math.floor(pi / cols) * H, top = over ? 0 : k * 1.6, sx = Math.max(...A.map((_, i) => Math.abs(Math.sin((i * TAU) / n)))), R = Math.max(k * 2, Math.min((W / 2 - lw - k) / sx, (H - top) / 2 - k * 1.5)), cx = px + W / 2, cy = py + top + (H - top) / 2, at = (i, v) => [cx + R * (v / max) * Math.sin((i * TAU) / n), cy - R * (v / max) * Math.cos((i * TAU) / n)];
    if (!over) s.text(cx, py + k * 0.7, P[0].name, { size: k * 1.05, weight: 600, anchor: 'middle', fill: th.ink });
    [0.25, 0.5, 0.75, 1].forEach((t) => s.poly(A.map((_, i) => at(i, max * t)), { stroke: th.grid, width: 1, fill: null })); A.forEach((a, i) => { s.line([[cx, cy], at(i, max)], { stroke: th.grid, width: 1 }); const sn = Math.sin((i * TAU) / n), [x, y] = at(i, max * (1 + (k * 0.75) / R)); s.text(x, y, a, { size: th.small, anchor: Math.abs(sn) < 0.15 ? 'middle' : sn > 0 ? 'start' : 'end', fill: th.ink }); });
    if (data.reference) s.poly(data.reference.values.map((v, i) => at(i, v)), { stroke: th.ink2, width: 1.3, dash: [4, 3], fill: null });
    P.forEach((q) => { const c = col[S.indexOf(q)], p = q.values.map((v, i) => at(i, v)); s.poly(p, { fill: c, fillOpacity: 0.2, stroke: c, width: th.lw }); p.forEach(([x, y], i) => s.circle(x, y, th.dot * 0.8, { fill: c, stroke: th.bg, width: 1, tip: `${q.name}, ${A[i]}: ${fmt(q.values[i])}` })); });
    if (pi === 0) s.text(cx + 3, cy - R * 0.5, fmt(max / 2), { size: th.small * 0.9, fill: th.ink2, halo: th.bg }).text(cx + 3, cy - R + k * 0.5, fmt(max), { size: th.small * 0.9, fill: th.ink2, halo: th.bg });
  });
}
