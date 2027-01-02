// How was it done? Flowcharts with lanes, side exits and sample counts.
import { textWidth } from './scene.js';
import { blendHex, inkOn } from './theme.js';

/**
 * data: { lanes?: [names], nodes: [{ id, text, row, col, shape?: 'box'|'round'|'diamond'|'note', tone?: 'strong'|'accent'|'plain', span? }], links: [{ from, to, label?, dash? }] }.
 * text may hold line breaks (\n). Rows are placed top to bottom; with lanes, a node's row picks its lane through laneRows or one lane per row.
 */
export function flowchart(s, box, data, o, th) {
  const N = data.nodes, k = th.font, rows = Math.max(...N.map((n) => n.row)) + 1, cols = Math.max(...N.map((n) => n.col)) + 1, lanes = data.lanes, lw = lanes ? k * 2.2 : 0, cw = (box.w - lw) / cols, rh = box.h / rows, lr = o.laneRows || lanes?.map((_, i) => [i, i]), map = new Map();
  if (lanes) lanes.forEach((t, i) => { const [a, b] = lr[i], y = box.y + a * rh, h = (b - a + 1) * rh, f = blendHex(th.cat[0], th.bg, 0.15 + (0.6 * i) / Math.max(1, lanes.length - 1)); s.rect(box.x, y + 2, box.w, h - 4, { fill: th.band, r: 5 }).rect(box.x, y + 2, lw - 4, h - 4, { fill: f, r: 5, round: 'left' }).text(box.x + lw / 2 - 2, y + h / 2, t, { size: k, weight: 600, anchor: 'middle', rotate: -90, fill: inkOn(f) }); if (textWidth(t, k, 600) > h - 8) s.warn(`The lane name "${t}" is longer than its lane.`); });
  N.forEach((n) => { const L = String(n.text).split('\n'), pad = n.shape === 'diamond' ? k * 4 : k * 1.6, w = Math.min(cw - k, Math.max(o.nodeWidth || cw * 0.62, ...L.map((t, i) => textWidth(t, k, i || L.length === 1 ? 400 : 600) + pad))), h = Math.min(rh - k * 1.4, L.length * k * 1.4 + k * (n.shape === 'diamond' ? 2.4 : 1.2)); if (L.some((t) => textWidth(t, k) > w - k * 0.6)) s.warn(`The text of "${n.id}" is wider than its box. Add a line break or widen the chart.`); map.set(n.id, { ...n, L, w, h, x: box.x + lw + (n.col + 0.5) * cw, y: box.y + (n.row + 0.5) * rh }); });
  const st = { stroke: th.ink2, width: 1.3 }, tip = (x, y, d) => s.poly({ r: [[x, y], [x - 6, y - 3.4], [x - 6, y + 3.4]], l: [[x, y], [x + 6, y - 3.4], [x + 6, y + 3.4]], d: [[x, y], [x - 3.4, y - 6], [x + 3.4, y - 6]], u: [[x, y], [x - 3.4, y + 6], [x + 3.4, y + 6]] }[d], { fill: th.ink2 });
  (data.links || []).forEach((l) => {
    const a = map.get(l.from), b = map.get(l.to); if (!a || !b) throw new Error(`flowchart: link ${l.from} → ${l.to} names a node that does not exist`); const S = { ...st, dash: l.dash ? [5, 4] : undefined }; let lx, ly, an = 'start';
    if (a.row === b.row) { const d = b.x > a.x ? 1 : -1, x0 = a.x + (d * a.w) / 2, x1 = b.x - (d * b.w) / 2; s.seg(x0, a.y, x1 - d * 5, b.y, S); tip(x1, b.y, d > 0 ? 'r' : 'l'); lx = (x0 + x1) / 2; ly = a.y - k * 0.75; an = 'middle'; }
    else if (l.side) { const d = b.x > a.x ? 1 : -1, x1 = b.x - (d * b.w) / 2; s.line([[a.x, a.y + a.h / 2], [a.x, b.y], [x1 - d * 5, b.y]], S); tip(x1, b.y, d > 0 ? 'r' : 'l'); lx = (a.x + x1) / 2; ly = b.y - k * 0.75; an = 'middle'; }
    else { const d = b.y > a.y ? 1 : -1, y0 = a.y + (d * a.h) / 2, y1 = b.y - (d * b.h) / 2, m = y1 - d * Math.min(k * 1.5, Math.abs(y1 - y0) / 2); s.line(Math.abs(a.x - b.x) < 1 ? [[a.x, y0], [b.x, y1 - d * 5]] : [[a.x, y0], [a.x, m], [b.x, m], [b.x, y1 - d * 5]], S); tip(b.x, y1, d > 0 ? 'd' : 'u'); lx = b.x + k * 0.6; ly = m + d * k * 0.65; }
    if (l.label) s.text(lx, ly, l.label, { size: th.small, anchor: an, fill: th.ink, halo: th.bg });
  });
  for (const n of map.values()) {
    const f = n.tone === 'strong' ? th.cat[0] : n.tone === 'accent' ? blendHex(th.cat[1], th.bg, 0.72) : n.shape === 'note' ? th.bg : blendHex(th.cat[0], th.bg, 0.84), ink = inkOn(f), e = { fill: f, stroke: n.shape === 'note' ? th.muted : n.tone === 'strong' ? null : blendHex(n.tone === 'accent' ? th.cat[1] : th.cat[0], th.bg, 0.3), width: 1.1 };
    if (n.shape === 'diamond') s.poly([[n.x, n.y - n.h / 2], [n.x + n.w / 2, n.y], [n.x, n.y + n.h / 2], [n.x - n.w / 2, n.y]], e); else s.rect(n.x - n.w / 2, n.y - n.h / 2, n.w, n.h, { ...e, r: n.shape === 'round' ? n.h / 2 : 5 });
    n.L.forEach((t, i) => s.text(n.x, n.y + (i - (n.L.length - 1) / 2) * k * 1.4, t, { size: k, weight: i === 0 && n.L.length > 1 ? 600 : 400, anchor: 'middle', fill: ink }));
  }
}
