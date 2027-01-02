// What overlaps, where does it go, what is it made of? UpSet, Sankey, sunburst.
import { Path, sector, textWidth } from './scene.js';
import { frame, fmt } from './axes.js';
import { blendHex, inkOn } from './theme.js';
import { sum } from './stats.js';

/** data: { sets: { name: [items] } } or { names, intersections: [{ sets: [names], count }], sizes? }. options: max (bars shown), highlight [[names]], yLabel. */
export function upset(s, box, data, o, th) {
  let names, I, size;
  if (data.sets) {
    names = Object.keys(data.sets); size = Object.fromEntries(names.map((n) => [n, new Set(data.sets[n]).size])); const m = new Map();
    for (const it of new Set(Object.values(data.sets).flat())) { const key = names.filter((n) => data.sets[n].includes(it)); const q = key.join('\u0000'); m.has(q) ? m.get(q).count++ : m.set(q, { sets: key, count: 1 }); } I = [...m.values()];
  } else { names = data.names; I = data.intersections; size = data.sizes || Object.fromEntries(names.map((n) => [n, sum(I.filter((x) => x.sets.includes(n)).map((x) => x.count))])); }
  const k = th.font, total = I.length; I = [...I].sort((a, b) => b.count - a.count).slice(0, o.max || 20); names = [...names].sort((a, b) => size[b] - size[a]);
  const lab = Math.max(...names.map((n) => textWidth(n, k)), k * 4) + k * 1.4, sw = Math.min(box.w * 0.18, 130), rh = Math.min(k * 2.1, (box.h * 0.45) / names.length), mh = rh * names.length, x0 = box.x + sw + lab, B = { x: x0 - k * 4.6, y: box.y + k, w: box.x + box.w - x0 + k * 4.6, h: box.h - mh - k * 1.6 };
  const F = frame(s, B, th, { cats: I.map(() => ''), noLabels: true, hide: true }, { domain: [0, I[0].count * 1.06], label: o.yLabel || 'Items in overlap', grid: true, integer: true }), y0 = F.plot.y + F.plot.h + k * 0.9, on = (x) => (o.highlight || []).some((h) => h.length === x.sets.length && h.every((n) => x.sets.includes(n))), bw = Math.min(24, F.band.x * 0.62);
  names.forEach((n, r) => { const y = y0 + r * rh; if (r % 2 === 0) s.rect(box.x + sw, y, box.x + box.w - box.x - sw, rh, { fill: th.band }); s.text(F.plot.x - k * 0.9, y + rh / 2, n, { size: k, anchor: 'end', fill: th.ink }); const w = (size[n] / Math.max(...Object.values(size))) * (sw - k * 3.4); s.rect(box.x + sw - w - 2, y + rh * 0.2, w, rh * 0.6, { fill: th.ink2, r: 2, round: 'left', tip: `${n}: ${fmt(size[n])} in total` }).text(box.x + sw - w - 6, y + rh / 2, fmt(size[n]), { size: th.small, anchor: 'end', fill: th.ink2 }); });
  s.text(box.x + sw, y0 - k * 0.8, 'Set size', { size: th.small, anchor: 'end', fill: th.ink2 });
  I.forEach((q, i) => {
    const x = F.x(i), c = on(q) ? th.cat[1] : th.cat[0], h = F.y(0) - F.y(q.count), rs = q.sets.map((n) => names.indexOf(n)).sort((a, b) => a - b), cy = (r) => y0 + (r + 0.5) * rh;
    s.rect(x - bw / 2, F.y(q.count), bw, h, { fill: c, r: 3, round: 'top', tip: `${q.sets.join(' ∩ ')}: ${fmt(q.count)}`.replace(/∩/g, 'and') }); if (F.band.x > textWidth(fmt(q.count), th.small) + 1) s.text(x, F.y(q.count) - th.small * 0.75, fmt(q.count), { size: th.small, anchor: 'middle', fill: th.ink });
    names.forEach((_, r) => s.circle(x, cy(r), th.dot * 1.05, { fill: blendHex(th.muted, th.bg, 0.5) })); if (rs.length > 1) s.seg(x, cy(rs[0]), x, cy(rs[rs.length - 1]), { stroke: on(q) ? c : th.ink, width: 2 }); rs.forEach((r) => s.circle(x, cy(r), th.dot * 1.2, { fill: on(q) ? c : th.ink }));
  });
  if (total > I.length) s.warn(`Showing the ${I.length} largest of ${total} overlaps.`);
}

/**
 * data: { nodes: [{ id, label?, column?, color?, group? }], links: [{ source, target, value, color? }] }. Widths are proportional to value.
 * options: columns (names above each column), colorBy 'source' | 'target', percent (of the first column), unit.
 */
export function sankey(s, box, data, o, th) {
  const N = new Map(data.nodes.map((n) => [n.id, { ...n, in: [], out: [] }])), L = data.links.map((l) => ({ ...l })), k = th.font;
  for (const l of L) { if (!N.has(l.source) || !N.has(l.target)) throw new Error(`sankey: link ${l.source} → ${l.target} names a node that does not exist`); N.get(l.source).out.push(l); N.get(l.target).in.push(l); }
  const col = (n, d = 0) => { if (d > N.size) throw new Error('sankey: links form a loop'); return n.column ?? (n.in.length ? 1 + Math.max(...n.in.map((l) => col(N.get(l.source), d + 1))) : 0); }, A = [...N.values()]; A.forEach((n) => { n.c = col(n); n.v = Math.max(sum(n.in.map((l) => l.value)), sum(n.out.map((l) => l.value))); });
  const nc = Math.max(...A.map((n) => n.c)) + 1, C = Array.from({ length: nc }, (_, c) => A.filter((n) => n.c === c)), head = o.columns ? k * 2 : 0, H = box.h - head, gap = Math.min(k * 1.7, (H * 0.4) / Math.max(1, ...C.map((c) => c.length - 1))), ky = Math.min(...C.map((c) => (H - gap * (c.length - 1)) / sum(c.map((n) => n.v)))), total = sum(C[0].map((n) => n.v)), name = (n) => n.label ?? n.id, val = (n) => (o.percent ? `${((n.v / total) * 100).toFixed(n.v / total < 0.1 ? 1 : 0)}% (${fmt(n.v)})` : fmt(n.v) + (o.unit ? ' ' + o.unit : ''));
  const endW = Math.max(...C[nc - 1].map((n) => Math.max(textWidth(name(n), k, 600), textWidth(val(n), th.small)))) + k, nw = k * 1.1, X = (c) => box.x + (c * (box.w - endW - nw)) / Math.max(1, nc - 1);
  let g = 0; const keys = [...new Set(A.map((n) => n.group).filter(Boolean))]; A.forEach((n) => { n.col = n.color || (n.group ? th.cat[keys.indexOf(n.group) % th.cat.length] : n.out.length || nc === 1 ? th.cat[g++ % th.cat.length] : null); }); A.forEach((n) => { n.col = n.col || th.ink2; });
  C.forEach((c) => { const h = sum(c.map((n) => n.v * ky)) + gap * (c.length - 1); let y = box.y + head + (o.align === 'top' ? 0 : (H - h) / 2); c.forEach((n) => { n.y = y; n.h = Math.max(1, n.v * ky); y += n.h + gap; }); });
  A.forEach((n) => { let y = n.y; [...n.out].sort((a, b) => N.get(a.target).y - N.get(b.target).y).forEach((l) => { l.y0 = y; y += l.value * ky; }); y = n.y; [...n.in].sort((a, b) => N.get(a.source).y - N.get(b.source).y).forEach((l) => { l.y1 = y; y += l.value * ky; }); });
  L.sort((a, b) => b.value - a.value).forEach((l) => { const a = N.get(l.source), b = N.get(l.target), x0 = X(a.c) + nw, x1 = X(b.c), h = l.value * ky, m = (x0 + x1) / 2, c = l.color || (o.colorBy === 'target' ? b.col : a.col); s.path(new Path().M(x0, l.y0).C(m, l.y0, m, l.y1, x1, l.y1).L(x1, l.y1 + h).C(m, l.y1 + h, m, l.y0 + h, x0, l.y0 + h).Z(), { fill: c, fillOpacity: 0.42, tip: `${name(a)} → ${name(b)}: ${fmt(l.value)}` }); });
  A.forEach((n) => { const x = X(n.c); s.rect(x, n.y, nw, n.h, { fill: n.col === th.ink2 && o.colorBy !== 'target' ? th.ink2 : n.col, r: 1.5, tip: `${name(n)}: ${val(n)}` }); const y = n.y + n.h / 2, tx = x + nw + k * 0.5; s.text(tx, y - k * 0.55, name(n), { size: k, weight: 600, fill: th.ink, halo: n.c === nc - 1 ? null : th.bg }).text(tx, y + k * 0.6, val(n), { size: th.small, fill: n.c === nc - 1 ? th.ink2 : th.ink, halo: n.c === nc - 1 ? null : th.bg }); });
  (o.columns || []).forEach((t, c) => s.text(X(c), box.y + k * 0.7, t, { size: k, weight: 600, fill: th.ink2 }));
  const thin = L.filter((l) => l.value * ky < 1); if (thin.length) s.warn(`${thin.length} flow(s) are under one unit wide and nearly invisible. Print their values in the text.`);
}

/** data: nested { name, value?, children?, color? }. Inner ring first. options: percent, depth. Small slices are left unlabelled, never clipped. */
export function sunburst(s, box, data, o, th) {
  const V = (n) => (n.children?.length ? sum(n.children.map(V)) : n.value || 0), dep = (n) => 1 + Math.max(0, ...(n.children || []).map(dep)), D = Math.min(o.depth || 9, dep(data) - 1), R = Math.min(box.w, box.h) / 2 - 2, cx = box.x + box.w / 2, cy = box.y + box.h / 2, r0 = R * 0.24, w = (R - r0) / D, total = V(data), k = th.font;
  s.text(cx, cy - k * 0.5, fmt(total), { size: k * 1.6, weight: 600, anchor: 'middle', fill: th.ink }).text(cx, cy + k * 0.9, data.name || '', { size: th.small, anchor: 'middle', fill: th.ink2 });
  const draw = (n, a0, a1, d, c) => {
    if (d > D) return; const ri = r0 + (d - 1) * w, ro = ri + w, f = n.color || blendHex(c, th.bg, [0, 0.28, 0.52, 0.68][d - 1] ?? 0.7), v = V(n), m = (a0 + a1) / 2, r = (ri + ro) / 2, arc = (a1 - a0) * r, pct = `${((v / total) * 100).toFixed(v / total < 0.1 ? 1 : 0)}%`;
    s.path(sector(cx, cy, ri, ro, a0, a1), { fill: f, stroke: th.bg, width: 1.8, tip: `${n.name}: ${fmt(v)} (${pct})` });
    const words = n.name.split(' '), stack = textWidth(n.name, k) >= w - 8 && words.length === 2 && Math.max(...words.map((t) => textWidth(t, k, 600))) < w - 6 && arc > k * 5, tw = textWidth(n.name, k, 600), x = cx + r * Math.sin(m), y = cy - r * Math.cos(m), ink = inkOn(f);
    if (stack) { words.forEach((t, i) => s.text(x, y + (i - 1) * k * 1.2, t, { size: k, weight: 600, anchor: 'middle', fill: ink })); s.text(x, y + k * 1.25, pct, { size: th.small, anchor: 'middle', fill: ink }); }
    else if (tw < w - 8 && arc > k * 2.6) { const two = arc > k * 3; s.text(x, y - (two ? k * 0.6 : 0), n.name, { size: k, weight: 600, anchor: 'middle', fill: ink }); if (two) s.text(x, y + k * 0.65, pct, { size: th.small, anchor: 'middle', fill: ink }); }
    else if (tw < w - 8 && arc > k * 1.25) { let t = (m * 180) / Math.PI - 90; if (t > 90) t -= 180; s.text(x, y, n.name, { size: th.small, anchor: 'middle', rotate: t, fill: ink }); }
    let a = a0; (n.children || []).forEach((q) => { const da = ((a1 - a0) * V(q)) / v; draw(q, a, a + da, d + 1, n.color || c); a += da; });
  };
  let a = 0; (data.children || []).forEach((n, i) => { const da = (Math.PI * 2 * V(n)) / total; draw(n, a, a + da, 1, n.color || th.cat[i % th.cat.length]); a += da; });
}
