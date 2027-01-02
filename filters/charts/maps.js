// Where does it happen? World or regional maps in the Equal Earth projection, which keeps areas comparable.
import { Path } from './scene.js';
import { colorbar, groupColors, legend, fmt } from './axes.js';
import { colorAt, ordered } from './theme.js';
import { extent } from './stats.js';
import { countries } from './world.js';

const A = [1.340264, -0.081106, 0.000893, 0.003796], M = Math.sqrt(3) / 2;
/** Equal Earth projection (Šavrič, Patterson and Jenny, 2018). Returns unscaled [x, y] with y up. */
export function equalEarth(lon, lat) { const t = Math.asin(M * Math.sin((lat * Math.PI) / 180)), t2 = t * t, t6 = t2 ** 3; return [((lon * Math.PI) / 180) * Math.cos(t) / (M * (A[0] + 3 * A[1] * t2 + t6 * (7 * A[2] + 9 * A[3] * t2))), t * (A[0] + A[1] * t2 + t6 * (A[2] + A[3] * t2))]; }

/**
 * data: { values?: { 'country name or ISO numeric code': number }, points?: [{ lon, lat, size?, group?, label? }], flows?: [{ from: [lon, lat], to: [lon, lat], value? }], features?: GeoJSON FeatureCollection }.
 * options: extent [west, south, east, north], scale, steps (classes), valueLabel, log. Countries without a value are grey.
 */
export function map(s, box, data, o, th) {
  const k = th.font, V = data.values || {}, ext = o.extent, shapes = data.features ? data.features.features.map((f) => ({ id: String(f.id ?? f.properties?.id ?? ''), name: f.properties?.name || '', polygons: f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates })) : countries.filter((c) => c.name !== 'Antarctica');
  const names = new Set(shapes.flatMap((c) => [c.name, c.id])), lost = Object.keys(V).filter((n) => !names.has(n)); if (lost.length) s.warn(`No outline matches: ${lost.slice(0, 8).join(', ')}${lost.length > 8 ? ' and others' : ''}.`);
  const P = data.points || [], gs = [...new Set(P.map((p) => p.group).filter(Boolean))], col = groupColors(s, gs.map((g) => ({ name: g })), th, { allPairs: true }), v = Object.values(V), has = v.length > 0, B0 = legend(s, box, gs.map((g, i) => ({ label: g, color: col[i] })), th), B = { ...B0, h: B0.h - (has ? k * 3.6 : 0) };
  const cut = (ring, side, at) => { const out = []; ring.forEach((p, i) => { const q = ring[(i + 1) % ring.length], a = side * (p[0] - at) <= 0, b = side * (q[0] - at) <= 0; if (a) out.push(p); if (a !== b) out.push([at, p[1] + ((q[1] - p[1]) * (at - p[0])) / (q[0] - p[0])]); }); return out; };
  const pieces = (ring, m) => { let o2 = 0; const u = ring.map((p, i) => { if (i) { const d = p[0] - ring[i - 1][0]; if (d > 180) o2 -= 360; else if (d < -180) o2 += 360; } return [p[0] + o2, p[1]]; }); return [-360, 0, 360].map((d) => cut(cut(u.map((p) => [p[0] + d, p[1]]), 1, m + 180), -1, m - 180)).filter((r) => r.length > 2); };
  const mid = ext ? (ext[0] + ext[2]) / 2 : 0, pr = (lon, lat) => equalEarth(lon - mid, lat), edge = ext ? [0, 0.25, 0.5, 0.75, 1].flatMap((t) => [pr(ext[0] + (ext[2] - ext[0]) * t, ext[1]), pr(ext[0] + (ext[2] - ext[0]) * t, ext[3]), pr(ext[0] + 1e-6, ext[1] + (ext[3] - ext[1]) * t), pr(ext[2] - 1e-6, ext[1] + (ext[3] - ext[1]) * t)]) : [[-180, 0], [180, 0], [0, 84], [0, -56]].map((p) => pr(...p));
  const ex = extent(edge.map((p) => p[0])), ey = extent(edge.map((p) => p[1])), q = Math.min(B.w / (ex[1] - ex[0]), B.h / (ey[1] - ey[0])), w = (ex[1] - ex[0]) * q, h = (ey[1] - ey[0]) * q, ox = B.x + (B.w - w) / 2, oy = B.y + (B.h - h) / 2, xy = (lon, lat) => { const p = pr(lon, lat); return [ox + (p[0] - ex[0]) * q, oy + (ey[1] - p[1]) * q]; };
  const lg = o.log ? Math.log10 : (x) => x, D = has ? o.domain || extent(v) : [0, 1], st = o.steps ? ordered(o.scale || 'blues', o.steps, 0.12, 0.98) : null, c = (x) => { const t = (lg(x) - lg(D[0])) / (lg(D[1]) - lg(D[0]) || 1); return st ? st[Math.min(st.length - 1, Math.max(0, Math.floor(t * st.length)))] : colorAt(o.scale || 'blues', 0.08 + 0.92 * t); }, none = th.name === 'dark' ? '#3a3a3a' : ext ? '#dedee1' : '#e9e9ea';
  s.clip({ x: ox, y: oy, w, h }, () => {
    shapes.forEach((f) => { const val = V[f.name] ?? V[f.id], p = new Path(); f.polygons.forEach((poly) => poly.forEach((ring) => { for (const r of pieces(ring, mid)) p.line(r.map(([a, b]) => xy(a, b))).Z(); })); if (p.c.length) s.path(p, { fill: Number.isFinite(val) ? c(val) : none, stroke: th.bg, width: 0.7, tip: Number.isFinite(val) ? `${f.name}: ${fmt(val)}` : undefined }); });
    const fm = Math.max(1, ...(data.flows || []).map((f) => f.value || 1)); (data.flows || []).forEach((f) => { const a = xy(...f.from), b = xy(...f.to), d = Math.hypot(b[0] - a[0], b[1] - a[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - d * 0.28], sw = 0.8 + (2.6 * (f.value || 1)) / fm; s.path(new Path().M(...a).Q(...m, ...b), { stroke: th.cat[1], width: sw, opacity: 0.8, cap: 'round', tip: f.label || (f.value ? fmt(f.value) : undefined) }); const g = Math.atan2(b[1] - m[1], b[0] - m[0]), r = 6 + sw * 1.6; s.poly([b, [b[0] - r * Math.cos(g - 0.45), b[1] - r * Math.sin(g - 0.45)], [b[0] - r * Math.cos(g + 0.45), b[1] - r * Math.sin(g + 0.45)]], { fill: th.cat[1] }); });
    const sm = Math.max(0, ...P.map((p) => p.size || 0)); [...P].sort((a, b) => (b.size || 0) - (a.size || 0)).forEach((p) => { const [x, y] = xy(p.lon, p.lat), r = sm ? Math.max(1.6, Math.sqrt((p.size || 0) / sm) * k * 1.1) : th.dot * 0.85; s.circle(x, y, r, { fill: p.group ? col[gs.indexOf(p.group)] : th.cat[1], opacity: 0.8, stroke: th.bg, width: 0.9, tip: `${p.label || ''}${p.size ? ' ' + fmt(p.size) : ''}`.trim() || undefined }); });
  });
  if (ext) s.rect(ox, oy, w, h, { stroke: th.axis, width: 1 });
  P.filter((p) => p.label && o.pointLabels !== false).forEach((p) => { const [x, y] = xy(p.lon, p.lat); s.text(x + k * 0.9, y - k * 0.2, p.label, { size: th.small, fill: th.ink, halo: th.bg }); });
  if (has) { const bw = Math.min(box.w * 0.4, k * 26), x = box.x + box.w / 2 - bw / 2, y = box.y + box.h - k * 2.2; colorbar(s, x, y, bw, k * 0.8, o.scale || 'blues', D, th, { horizontal: true, label: o.valueLabel, log: o.log, steps: st || Array.from({ length: 64 }, (_, i) => colorAt(o.scale || 'blues', 0.08 + (0.92 * (i + 0.5)) / 64)) }); s.rect(x + bw + k * 2, y, k * 1.1, k * 0.8, { fill: none }).text(x + bw + k * 3.5, y + k * 0.4, 'no data', { size: th.small, fill: th.ink2 }); }
}
