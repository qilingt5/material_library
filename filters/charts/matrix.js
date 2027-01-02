// Which pairs stand out in a large grid? Heatmaps (clustered, triangular, annotated) and dot matrices.
import { textWidth } from './scene.js';
import { colorbar, fmt } from './axes.js';
import { colorAt, DIVERGING, inkOn } from './theme.js';
import { cluster, extent, num } from './stats.js';

function dendro(s, root, pos, depth, th) {     // pos(leafIndex) along the edge, depth(distance) away from it
  const walk = (n) => { if (n.leaf !== undefined) return { p: pos(n.leaf), d: depth(0) }; const a = walk(n.a), b = walk(n.b), d = depth(n.d); s.line([pt(a), pt({ p: a.p, d }), pt({ p: b.p, d }), pt(b)], { stroke: th.axis, width: 1 }); return { p: (a.p + b.p) / 2, d }; }, pt = (q) => dendro.pt(q);
  return walk(root);
}
/**
 * data: { rows: [names], cols: [names], values: [[...]], marks?: [[text]], rowGroups?: [names] }. null = not measured (drawn hatched).
 * options: scale, domain, center (makes the scale diverge around it), clusterRows, clusterCols, triangle 'lower', print (numbers in cells), valueLabel, square, steps (number of discrete classes).
 */
export function heatmap(s, box, data, o, th) {
  let { rows, cols, values: V } = data; const all = num(V.flat()), neg = Math.min(...all) < 0 && Math.max(...all) > 0, center = o.center ?? (neg ? 0 : undefined), scale = o.scale || (center !== undefined ? 'blue-red' : 'blues');
  let D = o.domain || extent(all); if (center !== undefined && !o.domain) { const m = Math.max(Math.abs(D[0] - center), Math.abs(D[1] - center)); D = [center - m, center + m]; }
  if (DIVERGING.has(scale) && center === undefined) s.warn(`The scale "${scale}" has a neutral middle, but the data has none. Use a one-direction scale such as 'blues', or set center.`);
  if (o.domain && (o.domain[0] > Math.min(...all) || o.domain[1] < Math.max(...all))) s.warn('Some values fall outside the colour domain and take its end colour. Say so in the caption.');
  const k = th.font, rc = o.clusterRows ? cluster(V) : null, cc = o.clusterCols ? cluster(cols.map((_, j) => V.map((r) => r[j]))) : null, ro = rc ? rc.order : rows.map((_, i) => i), co = cc ? cc.order : cols.map((_, j) => j), tri = o.triangle;
  const wide = Math.max(...cols.map((c) => textWidth(c, k))), lab = Math.max(...rows.map((r) => textWidth(r, k))) + k * 0.7, dr = rc ? k * 4.5 : 0, dc = cc ? k * 3.6 : 0, grp = data.rowGroups ? k * 1.1 + Math.max(...data.rowGroups.map((g) => textWidth(g, k, 600))) + k : 0, bar = k * (V.flat().some((v) => !Number.isFinite(v)) ? 6.2 : 5); const show = (v) => { const a = Math.abs(v).toFixed(o.decimals ?? 2); return (v < 0 && +a ? '−' : '') + a; };
  let w = box.w - dr - grp - lab - bar, cw = w / cols.length; const rot = wide > cw * 0.95, bot = rot ? wide * 0.72 + k * 1.2 : k * 1.6; let h = box.h - dc - bot, ch = h / rows.length;
  if (o.square ?? tri) { cw = ch = Math.min(cw, ch); w = cw * cols.length; h = ch * rows.length; }
  const left = tri ? lab : 0, x0 = box.x + dr + grp + left + (tri ? Math.max(0, (box.w - lab - w - bar) / 2) : 0), y0 = box.y + dc, c01 = (v) => (v - D[0]) / (D[1] - D[0] || 1), q = (t) => (o.steps ? (Math.min(o.steps - 1, Math.floor(Math.max(0, Math.min(1, t)) * o.steps)) + 0.5) / o.steps : t), gap = Math.min(1.5, cw * 0.06, ch * 0.06), dec = o.decimals ?? 2;
  let hole = false; const printable = o.print && Math.max(...all.map((v) => textWidth(v.toFixed(dec), th.small))) < cw - 2 && ch > th.small * 1.1; if (o.print && !printable) s.warn('Cells are too small to print their values.');
  ro.forEach((i, r) => co.forEach((j, c) => {
    if (tri && j >= i) return; const v = V[i][j], x = x0 + c * cw, y = y0 + r * ch;
    if (!Number.isFinite(v)) { hole = true; s.rect(x, y, cw - gap, ch - gap, { fill: th.band }); s.clip({ x, y, w: cw - gap, h: ch - gap }, () => { for (let d = -ch; d < cw; d += 5) s.seg(x + d, y + ch, x + d + ch, y, { stroke: th.muted, width: 0.8 }); }); return; }
    const f = colorAt(scale, q(c01(v))), ink = inkOn(f); s.rect(x, y, cw - gap, ch - gap, { fill: f, tip: `${rows[i]}, ${cols[j]}: ${fmt(+v.toPrecision(4))}` });
    const m = data.marks?.[i]?.[j], t = m || (printable ? show(v) : ''); if (t) s.text(x + cw / 2 - gap / 2, y + ch / 2 + (/^\*+$/.test(t) ? k * 0.15 : 0), t.replace(/\*/g, '\\*'), { size: m ? k * 1.1 : th.small, anchor: 'middle', fill: ink });
  }));
  ro.forEach((i, r) => { if (tri && i === 0) return; const y = y0 + (r + 0.5) * ch; if (ch > th.small * 0.95) tri ? s.text(x0 - k * 0.5, y, rows[i], { size: k, anchor: 'end', fill: th.ink }) : s.text(x0 + w + k * 0.5, y, rows[i], { size: k, fill: th.ink }); });
  if (ch <= th.small * 0.95) s.warn('Rows are too thin for their names, so names were left out. Increase the height.');
  co.forEach((j, c) => { if (tri && j === cols.length - 1) return; const x = x0 + (c + 0.5) * cw, y = y0 + h; rot ? s.text(x + k * 0.3, y + k * 0.6, cols[j], { size: k, anchor: 'end', rotate: -45, fill: th.ink }) : s.text(x, y + k * 0.9, cols[j], { size: k, anchor: 'middle', fill: th.ink }); });
  if (data.rowGroups && !rc) { const gs = []; data.rowGroups.forEach((g, i) => (gs.length && gs[gs.length - 1].g === g ? gs[gs.length - 1].n++ : gs.push({ g, i, n: 1 }))); gs.forEach((g, i) => { const y = y0 + g.i * ch; s.rect(x0 - k * 0.9, y + 1, k * 0.5, g.n * ch - 2 - gap, { fill: th.cat[i % th.cat.length], r: 1 }).text(x0 - k * 1.4, y + (g.n * ch) / 2, g.g, { size: k, weight: 600, anchor: 'end', fill: th.ink }); if (i) s.seg(x0, y - gap / 2, x0 + w, y - gap / 2, { stroke: th.bg, width: 2.5 }); }); }
  if (rc) { const at = new Map(ro.map((i, r) => [i, y0 + (r + 0.5) * ch])), m = rc.root.d || 1; dendro.pt = (p) => [p.d, p.p]; dendro(s, rc.root, (l) => at.get(l), (d) => x0 - 3 - (d / m) * (dr - k * 0.8), th); }
  if (cc) { const at = new Map(co.map((j, c) => [j, x0 + (c + 0.5) * cw])), m = cc.root.d || 1; dendro.pt = (p) => [p.p, p.d]; dendro(s, cc.root, (l) => at.get(l), (d) => y0 - 3 - (d / m) * (dc - k * 0.8), th); }
  const bx = tri ? x0 + w * 0.62 : box.x + box.w - bar + k * 1.8, by = tri ? y0 + k * 2.2 : y0 + k * 1.6, bh = Math.min(h * (tri ? 0.34 : 0.6), k * 12), steps = o.steps ? Array.from({ length: o.steps }, (_, i) => colorAt(scale, (i + 0.5) / o.steps)) : undefined;
  colorbar(s, bx, by, k * 0.95, bh, scale, D, th, { steps }); if (o.valueLabel) s.text(tri ? bx : box.x + box.w, by - k * 0.95, o.valueLabel, { size: k, anchor: tri ? 'start' : 'end', fill: th.ink });
  if (hole) { const y = by + bh + k * 1.7; s.rect(bx, y - k * 0.5, k * 0.95, k * 0.95, { fill: th.band }).clip({ x: bx, y: y - k * 0.5, w: k * 0.95, h: k * 0.95 }, () => { for (let d = -k; d < k; d += 4) s.seg(bx + d, y + k * 0.5, bx + d + k, y - k * 0.5, { stroke: th.muted, width: 0.8 }); }).text(bx + k * 1.35, y, 'no data', { size: th.small, fill: th.ink2 }); }
}

/** data: { rows, cols, size: [[0..1 or count]], color: [[value]] }. Size shows one measure and colour strength another. options: sizeLabel, colorLabel, scale, sizeFormat. */
export function dotMatrix(s, box, data, o, th) {
  const { rows, cols, size: Z, color: C } = data, k = th.font, cs = num(C.flat()), D = o.domain || [Math.min(0, ...cs), Math.max(...cs)], zm = o.sizeMax || Math.max(...num(Z.flat())), lab = Math.max(...rows.map((r) => textWidth(r, k))) + k, wide = Math.max(...cols.map((c) => textWidth(c, k))), side = k * 1.5 + Math.max(k * 6, textWidth(o.sizeLabel || 'Size', k, 600), textWidth(o.colorLabel || 'Value', k)), w = box.w - lab - side, cw = w / cols.length, rot = wide > cw * 0.95, bot = rot ? wide * 0.72 + k * 1.2 : k * 1.6, h = box.h - bot, ch = h / rows.length, x0 = box.x + lab, R = Math.min(cw, ch) * 0.46, scale = o.scale || 'blues', sf = o.sizeFormat || ((v) => (zm <= 1 ? Math.round(v * 100) + '%' : fmt(v))), c = (v) => colorAt(scale, 0.16 + 0.84 * ((v - D[0]) / (D[1] - D[0] || 1)));
  rows.forEach((r, i) => { const y = box.y + (i + 0.5) * ch; if (i % 2 === 0) s.rect(x0, y - ch / 2, w, ch, { fill: th.band }); s.text(x0 - k * 0.6, y, r, { size: k, anchor: 'end', fill: th.ink }); cols.forEach((q, j) => { const v = Z[i][j]; if (v > 0) s.circle(x0 + (j + 0.5) * cw, y, Math.max(0.8, Math.sqrt(v / zm) * R), { fill: c(C[i][j]), tip: `${r}, ${q}: ${sf(v)}, ${fmt(+C[i][j].toPrecision(3))}` }); }); });
  cols.forEach((q, j) => { const x = x0 + (j + 0.5) * cw, y = box.y + h; rot ? s.text(x + k * 0.3, y + k * 0.7, q, { size: k, anchor: 'end', rotate: -45, fill: th.ink }) : s.text(x, y + k, q, { size: k, anchor: 'middle', fill: th.ink }); });
  const lx = x0 + w + k * 1.5; let y = box.y + k * 0.7; s.text(lx, y, o.sizeLabel || 'Size', { size: k, weight: 600, fill: th.ink }); y += k * 0.9;
  [0.25, 0.5, 1].forEach((t) => { const r = Math.sqrt(t) * R; y += r + 3; s.circle(lx + R, y, r, { fill: th.muted }).text(lx + R * 2 + k * 0.6, y, sf(zm * t), { size: th.small, fill: th.ink2 }); y += r + 3; });
  y += k * 2.2; colorbar(s, lx, y, k * 0.95, Math.min(k * 8, box.y + box.h - y - k), scale, D, th, { label: o.colorLabel || 'Value', steps: Array.from({ length: 48 }, (_, i) => c(D[0] + ((i + 0.5) / 48) * (D[1] - D[0]))) });
}
