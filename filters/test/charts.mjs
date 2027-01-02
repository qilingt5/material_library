// Draws every sample chart and checks the numbers behind the charts that compute something.
import assert from 'node:assert/strict';
import { charts, samples, drawChart, drawPanels, fromTable, parseCSV, parseNewick, listCharts, stats, textWidth, THEMES } from '../charts/index.js';
import { equalEarth } from '../charts/maps.js';
import { applyFilter } from '../index.js';

let failures = 0; const ok = (name, fn) => { try { fn(); console.log(`ok   ${name}`); } catch (e) { failures++; console.error(`FAIL ${name}: ${e.message}`); } };
const near = (a, b, e = 1e-6, m = '') => assert.ok(Math.abs(a - b) <= e, `${m} ${a} is not ${b}`);

ok('every chart type has a sample', () => assert.deepEqual([...new Set(Object.values(samples).map((s) => s.type))].sort(), Object.keys(charts).sort()));
for (const [n, q] of Object.entries(samples)) ok(`chart ${n}`, () => {
  const data = q.data, before = JSON.stringify(data), c = drawChart(q.type, data, q.options), svg = c.toSVG(), a = c.toImage({ scale: 1 }), b = drawChart(q.type, q.data, q.options).toImage({ scale: 1 });
  assert.equal(JSON.stringify(data), before, 'data must not be changed'); assert.ok(!/NaN|undefined|Infinity/.test(svg), 'bad number in the SVG'); assert.ok(svg.includes('Simulated data'), 'samples must say that they are simulated');
  assert.equal(a.width, c.width); assert.deepEqual(a.data, b.data, 'same data must give the same image'); let dark = 0; for (let i = 0; i < a.data.length; i += 4) if (a.data[i] + a.data[i + 1] + a.data[i + 2] < 600) dark++; assert.ok(dark > 1000, 'nearly empty'); assert.deepEqual(c.warnings, []);
  for (const o of [{ theme: 'dark' }, { size: 'slide' }, { size: 'single' }]) assert.ok(!/NaN|undefined/.test(drawChart(q.type, q.data, { ...q.options, ...o }).toSVG()), JSON.stringify(o));
  let checked = 0; // No label may leave the page.
  for (const t of c.scene.items.filter((i) => i.t === 't' && !i.rotate)) { const w = textWidth(t.str, t.size, t.weight), x = t.anchor === 'middle' ? t.x - w / 2 : t.anchor === 'end' ? t.x - w : t.x; checked++; assert.ok(x > -1 && x + w < c.width + 1, `"${t.str}" runs off the page`); }
  assert.ok(checked > 0, 'no labels were checked');
});

ok('statistics', () => {
  near(stats.quantile([1, 2, 3, 4], 0.25), 1.75); near(stats.sd([2, 4, 4, 4, 5, 5, 7, 9]), 2.138089935, 1e-6); near(stats.t95(10), 2.228, 0.002); near(stats.t95(100), 1.984, 0.002);
  const f = stats.linearFit([[1, 2.1], [2, 3.9], [3, 6.2], [4, 7.8], [5, 10.1]]); near(f.slope, 1.99, 1e-9); near(f.intercept, 0.05, 1e-9);
  const k = stats.kde(Array.from({ length: 400 }, (_, i) => Math.log((i + 0.5) / (399.5 - i))), {}), area = k.slice(1).reduce((a, p, i) => a + ((p[1] + k[i][1]) / 2) * (p[0] - k[i][0]), 0); assert.ok(area > 0.97 && area < 1.01, `density area ${area}`);
});
ok('Kaplan-Meier against a hand calculation', () => {
  const q = stats.kaplanMeier([[1, 1], [2, 1], [2, 0], [3, 1], [4, 0], [5, 1]].map(([time, event]) => ({ time, event }))); near(q.at(1), 5 / 6); near(q.at(2), 4 / 6); near(q.at(3), 4 / 9); near(q.at(5), 0); assert.equal(q.atRisk(0), 6); assert.equal(q.atRisk(2), 5); assert.equal(q.atRisk(2.5), 3); assert.equal(q.censored.length, 2);
});
ok('map projection', () => { near(equalEarth(0, 0)[0], 0); near(equalEarth(180, 0)[0], 2.70663, 1e-4); near(equalEarth(0, 90)[1], 1.31737, 1e-4); });
ok('tables and trees', () => {
  const r = parseCSV('group,value\n"a, b",1\nc,\n"say ""hi""",3\n'); assert.deepEqual(r, [{ group: 'a, b', value: 1 }, { group: 'c', value: null }, { group: 'say "hi"', value: 3 }]); const d = fromTable('raincloud', r); assert.equal(d.groups.length, 2); assert.equal(d.dropped, 1);
  const h = fromTable('heatmap', parseCSV('row,col,value\nr1,c1,1\nr1,c2,2\nr2,c1,3\n')); assert.deepEqual(h.values, [[1, 2], [3, null]]); drawChart('heatmap', h);
  for (const [t, csv] of Object.entries({ scatter: 'x,y,group\n1,2,a\n2,3,b\n4,4,a', line: 'x,y,lo,hi\n1,2,1,3\n2,3,2,4', survival: 'time,event\n1,1\n3,0', waterfall: 'value\n3\n-4', volcano: 'x,p,name\n2,0.001,g\n0,0.5,h', forest: 'label,est,lo,hi\ns,1.2,0.9,1.6', bars: 'category,value,error\na,3,1\nb,4,1', map: 'place,value\nFrance,3\nSpain,5', manhattan: 'chr,pos,p\n1,100,0.1\n2,50,1e-9' })) assert.ok(!/NaN|undefined/.test(drawChart(t, fromTable(t, parseCSV(csv))).toSVG()), t);
  const n = parseNewick("((A:1,'B c':2)90:0.5,C:3);"); assert.equal(n.children[0].name, '90'); assert.equal(n.children[0].children[1].name, 'B c'); assert.throws(() => parseNewick('((A,B);'), /Newick/);
});
ok('design checks warn', () => {
  const w = (t, d, o) => drawChart(t, d, o).warnings.join(' '), g = (n, k) => ({ groups: Array.from({ length: k }, (_, j) => ({ name: 'g' + j, values: Array.from({ length: n }, (_, i) => i + j) })) });
  assert.match(w('raincloud', g(5, 2)), /fewer than 15/); assert.match(w('raincloud', g(20, 9)), /./); assert.match(w('heatmap', { rows: ['a'], cols: ['b', 'c'], values: [[1, 2]] }, { scale: 'blue-red' }), /neutral middle/); assert.match(w('map', { values: { Atlantis: 1, France: 2, Spain: 3 } }), /Atlantis/);
  assert.throws(() => drawChart('nope', {}), /Unknown chart/); assert.throws(() => drawChart('forest', { groups: [{ rows: [{ label: 'x', est: 1, lo: -1, hi: 2 }] }] }), /above zero/); assert.throws(() => drawChart('sankey', { nodes: [{ id: 'a' }], links: [{ source: 'a', target: 'b', value: 1 }] }), /does not exist/);
});
ok('options beyond the samples', () => {
  const S = (n) => samples[n].data, clean = (n, c) => { assert.ok(!/NaN|undefined/.test(c.toSVG()), n); return c; };
  clean('mirror', drawChart('manhattan', { points: S('manhattan').points, lower: S('manhattan').points }, { cap: 18 })); clean('incidence', drawChart('survival', S('survival'), { incidence: true })); clean('stacked', drawChart('bars', S('bars'), { stacked: true, share: true }));
  clean('log line', drawChart('line', { series: [{ name: 'a', points: [[1, 10, 8, 13], [100, 90, 70, 120]] }] }, { xLog: true, yLog: true, markers: true })); clean('violin', drawChart('raincloud', S('raincloud'), { full: true, layers: ['cloud', 'box'] })); clean('spokes', drawChart('scatter', S('embedding'), { spokes: true, equal: true }));
  clean('contours', drawChart('field', { z: [[0, 1, 2], [1, 2, 3], [2, 3, 5]], x: [0, 1], y: [0, 1] }, { levels: 5, contours: true })); clean('overlay', drawChart('radar', { ...S('radar'), series: S('radar').series.slice(0, 2) }, { overlay: true })); clean('cladogram', drawChart('tree', { newick: '((A,B),(C,(D,E)));' }, { cladogram: true }));
  const up = clean('sets', drawChart('upset', { sets: { A: [1, 2, 3, 4], B: [3, 4, 5], C: [4, 5, 6, 7] } })); assert.ok(!up.toSVG().includes('>1.5<'), 'counts need whole-number ticks');
  assert.match(drawChart('forest', { groups: [{ rows: [{ label: 'A', est: -0.4, lo: -0.9, hi: -0.1 }] }] }, { ratio: false }).toSVG(), /−0.90 to −0.10/);
  const cn = drawChart('bars', { categories: ['对照组', 'B'], series: [{ name: 'x', values: [1, 2] }] }); assert.equal(cn.warnings.length, 1); assert.ok(cn.toSVG({ outlines: true }).includes('对照组'), 'letters without an outline stay as text');
});
ok('labels are escaped in SVG', () => { const s = drawChart('bars', { categories: ['<script>alert(1)</script>'], series: [{ name: 'a"b&c', values: [1] }] }, { title: '<img src=x onerror=y>' }).toSVG(); assert.ok(!/<script|<img/.test(s)); });
ok('panels, output sizes and filters', () => {
  const p = drawPanels(['line', 'forest', 'field'].map((n, i) => ({ type: samples[n].type, data: samples[n].data, options: samples[n].options, span: i === 1 ? 2 : 1 })), { cols: 2 }), img = drawChart('bars', samples.bars.data, { size: 'single' }).toImage({ dpi: 300 }); assert.deepEqual(p.warnings, []); near(img.width, (89 / 25.4) * 300, 1); assert.match(drawChart('bars', samples.bars.data).toSVG({ physical: true }), /width="183mm"/);
  assert.match(drawChart('forest', samples.forest.data, { ...samples.forest.options, size: 'single' }).warnings.join(), /little room/);
  const h = applyFilter('halftone', drawChart('volcano', samples.volcano.data).toImage({ scale: 1 })); assert.equal(h.width, 740); const src = drawChart('field', samples.field.data).toImage({ scale: 0.3 }); for (const mode of ['ridgeline', 'contour', 'heatmap', 'dots']) assert.equal(applyFilter('figure', src, { mode }).data.length, src.data.length); assert.throws(() => applyFilter('figure', src, { mode: 'x' }), /unknown mode/);
  assert.equal(listCharts().length, Object.keys(charts).length); assert.ok(THEMES.dark);
});
process.exit(failures ? 1 : 0);
