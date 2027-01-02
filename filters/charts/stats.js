// Small statistics helpers used by the charts. Exported so results can be checked or reused.
export const num = (a) => a.filter((v) => v !== null && v !== undefined && Number.isFinite(+v)).map(Number);
export const sum = (a) => a.reduce((s, v) => s + v, 0);
export const mean = (a) => sum(a) / a.length;
export const sd = (a) => { const m = mean(a); return Math.sqrt(sum(a.map((v) => (v - m) ** 2)) / Math.max(1, a.length - 1)); };
export const extent = (a) => a.reduce(([l, h], v) => [Math.min(l, v), Math.max(h, v)], [Infinity, -Infinity]);
/** Quantile with linear interpolation (the default of R and NumPy). */
export function quantile(a, p) { const s = [...a].sort((x, y) => x - y), i = (s.length - 1) * p, k = Math.floor(i); return s[k] + (s[Math.min(k + 1, s.length - 1)] - s[k]) * (i - k); }
/** Tukey box: quartiles, whiskers at the last point within 1.5 IQR, and the points beyond. */
export function box(a) { const q1 = quantile(a, 0.25), q2 = quantile(a, 0.5), q3 = quantile(a, 0.75), i = 1.5 * (q3 - q1), inside = a.filter((v) => v >= q1 - i && v <= q3 + i), [lo, hi] = extent(inside); return { q1, q2, q3, lo, hi, out: a.filter((v) => v < lo || v > hi) }; }
/** Gaussian kernel density on n points, cut at the data range so no tail suggests values nobody observed. Silverman bandwidth. */
export function kde(a, { n = 96, bandwidth, domain } = {}) {
  const [lo, hi] = domain || extent(a), s = Math.min(sd(a), (quantile(a, 0.75) - quantile(a, 0.25)) / 1.34 || Infinity) || 1, h = bandwidth || 0.9 * s * a.length ** -0.2 || 1;
  return Array.from({ length: n }, (_, i) => { const x = lo + ((hi - lo) * i) / (n - 1); return [x, sum(a.map((v) => Math.exp(-0.5 * ((x - v) / h) ** 2))) / (a.length * h * Math.sqrt(2 * Math.PI))]; });
}
/** Two-sided 95% t value (Cornish-Fisher style expansion, within 0.01 for 4 or more degrees of freedom). */
export const t95 = (df) => { const z = 1.959964; return df < 4 ? [12.706, 4.303, 3.182][Math.max(0, df - 1)] : z + (z ** 3 + z) / (4 * df) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * df * df) + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * df ** 3); };
/** Least-squares line with a 95% confidence band for the mean. */
export function linearFit(pts) {
  const n = pts.length, mx = mean(pts.map((p) => p[0])), my = mean(pts.map((p) => p[1])), sxx = sum(pts.map(([x]) => (x - mx) ** 2)), sxy = sum(pts.map(([x, y]) => (x - mx) * (y - my))), syy = sum(pts.map(([, y]) => (y - my) ** 2));
  const slope = sxy / sxx, intercept = my - slope * mx, se = Math.sqrt(Math.max(0, syy - slope * sxy) / Math.max(1, n - 2)), t = t95(n - 2);
  return { slope, intercept, r2: syy ? (sxy * sxy) / (sxx * syy) : 1, n, at: (x) => { const y = intercept + slope * x, e = t * se * Math.sqrt(1 / n + (x - mx) ** 2 / sxx); return [y, y - e, y + e]; } };
}
/** Kaplan-Meier estimate. rows = [{time, event: 0|1}]. Returns steps with log-log 95% limits, censor times and an at-risk counter. */
export function kaplanMeier(rows) {
  const r = [...rows].sort((a, b) => a.time - b.time); let s = 1, v = 0; const steps = [{ t: 0, s: 1, lo: 1, hi: 1 }], censored = [];
  for (let i = 0; i < r.length;) {
    const t = r[i].time, at = r.length - i; let d = 0, c = 0; while (i < r.length && r[i].time === t) { r[i].event ? d++ : c++; i++; }
    if (d) { s *= 1 - d / at; v += at > d ? d / (at * (at - d)) : 0; const g = s > 0 && s < 1 ? (1.96 * Math.sqrt(v)) / Math.abs(Math.log(s)) : 0; steps.push({ t, s, lo: s > 0 ? s ** Math.exp(g) : 0, hi: s > 0 ? s ** Math.exp(-g) : 0 }); }
    if (c) censored.push({ t, s });
  }
  return { steps, censored, end: r.length ? r[r.length - 1].time : 0, atRisk: (t) => r.filter((x) => x.time >= t).length, at: (t) => steps.filter((x) => x.t <= t).pop().s };
}
/** Average-linkage clustering of row vectors. Returns { order, root } where nodes are { a, b, d, leaf }. */
export function cluster(M) {
  const n = M.length, D = M.map((p) => M.map((q) => Math.sqrt(sum(p.map((v, i) => ((v ?? 0) - (q[i] ?? 0)) ** 2)))));
  let C = M.map((_, i) => ({ leaf: i, m: [i], d: 0 }));
  while (C.length > 1) {
    let best = [Infinity]; for (let i = 0; i < C.length; i++) for (let j = i + 1; j < C.length; j++) { const d = sum(C[i].m.flatMap((a) => C[j].m.map((b) => D[a][b]))) / (C[i].m.length * C[j].m.length); if (d < best[0]) best = [d, i, j]; }
    const [d, i, j] = best, node = { a: C[i], b: C[j], d, m: [...C[i].m, ...C[j].m] }; C = C.filter((_, k) => k !== i && k !== j); C.push(node);
  }
  return { order: n ? C[0].m : [], root: C[0] };
}
/** Median centre of a group of points. */
export const centre = (pts) => [quantile(pts.map((p) => p[0]), 0.5), quantile(pts.map((p) => p[1]), 0.5)];
/** Contour polylines of a grid at a level (marching squares). Returns segments joined into lines, in grid coordinates. */
export function contour(Z, level) {
  const H = Z.length, W = Z[0].length, segs = [], lerp = (a, b) => (level - a) / (b - a);
  for (let j = 0; j < H - 1; j++) for (let i = 0; i < W - 1; i++) {
    const a = Z[j][i], b = Z[j][i + 1], c = Z[j + 1][i + 1], d = Z[j + 1][i]; if (![a, b, c, d].every(Number.isFinite)) continue;
    const k = (a >= level ? 8 : 0) | (b >= level ? 4 : 0) | (c >= level ? 2 : 0) | (d >= level ? 1 : 0); if (k === 0 || k === 15) continue;
    const T = () => [i + lerp(a, b), j], R = () => [i + 1, j + lerp(b, c)], B = () => [i + lerp(d, c), j + 1], L = () => [i, j + lerp(a, d)], mid = (a + b + c + d) / 4 >= level;
    const t = { 1: [[L, B]], 2: [[B, R]], 3: [[L, R]], 4: [[T, R]], 5: mid ? [[L, T], [B, R]] : [[L, B], [T, R]], 6: [[T, B]], 7: [[L, T]], 8: [[L, T]], 9: [[T, B]], 10: mid ? [[L, B], [T, R]] : [[L, T], [B, R]], 11: [[T, R]], 12: [[L, R]], 13: [[B, R]], 14: [[L, B]] }[k];
    for (const [p, q] of t) segs.push([p(), q()]);
  }
  const key = (p) => p[0].toFixed(4) + ',' + p[1].toFixed(4), ends = new Map(), used = new Set();
  segs.forEach((s, i) => s.forEach((p) => { const k = key(p); ends.has(k) ? ends.get(k).push(i) : ends.set(k, [i]); }));
  const lines = [], grow = (L) => { for (;;) { const e = L[L.length - 1], n = (ends.get(key(e)) || []).find((i) => !used.has(i)); if (n === undefined) return; used.add(n); const [p, q] = segs[n]; L.push(key(p) === key(e) ? q : p); } };
  segs.forEach((s, i) => { if (used.has(i)) return; used.add(i); const L = [...s]; grow(L); L.reverse(); grow(L); lines.push(L); });
  return lines;
}
