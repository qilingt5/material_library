// Runs every filter on a synthetic gradient image and checks shape, determinism and sanity.
import assert from 'node:assert/strict';
import { filters, applyFilter, listFilters } from '../index.js';
import { styles as gradeStyles } from '../colorGrade.js';
import { maps } from '../falseColor.js';

function testImage(w = 96, h = 72) {
  const data = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const j = (y * w + x) * 4;
    data[j] = (x / w) * 255; data[j + 1] = (y / h) * 255; data[j + 2] = 128 + 100 * Math.sin(x / 7) * Math.cos(y / 9); data[j + 3] = 255;
    if (x > 30 && x < 60 && y > 20 && y < 50) data[j] = data[j + 1] = data[j + 2] = 235; // bright block
  }
  return { width: w, height: h, data };
}

const ALPHA_OK = new Set(['cutout', 'finish']);   // these produce transparency by design
const src = testImage();
const before = Uint8ClampedArray.from(src.data);
let failures = 0;
for (const { name } of listFilters()) {
  try {
    const a = applyFilter(name, src), b = applyFilter(name, src);
    assert.equal(a.width, src.width); assert.equal(a.height, src.height);
    assert.equal(a.data.length, src.data.length);
    assert.deepEqual(a.data, b.data, 'deterministic output');
    assert.deepEqual(src.data, before, 'input must not be mutated');
    let sum = 0, min = 255, max = 0;
    for (let i = 0; i < a.data.length; i += 4) { const v = a.data[i] + a.data[i + 1] + a.data[i + 2]; sum += v; min = Math.min(min, a.data[i]); max = Math.max(max, a.data[i]); if (!ALPHA_OK.has(name)) assert.equal(a.data[i + 3], 255); }
    assert.ok(max > min, 'output must not be flat');
    console.log(`ok   ${name.padEnd(11)} mean=${(sum / (a.data.length / 4) / 3).toFixed(1)} range=${min}..${max}`);
  } catch (e) { failures++; console.error(`FAIL ${name}: ${e.message}`); }
}
// extra: option variants + chaining
for (const [n, o] of [['halftone', { mode: 'cmyk', misregistration: 0.2 }], ['blackWhite', { mode: 'threshold' }], ['cyberpunk', { glitch: 0.8 }], ['sketch', { wobble: 0, hatching: 0 }],
  ...Object.keys(gradeStyles).map((style) => ['colorGrade', { style }]), ...Object.keys(maps).map((map) => ['falseColor', { map }]), ['solarize', { mode: 'negative' }]]) {
  try { applyFilter(n, src, o); console.log(`ok   ${n} ${JSON.stringify(o)}`); } catch (e) { failures++; console.error(`FAIL ${n}: ${e.message}`); }
}
try { applyFilter(['sepia', { name: 'vignette', options: { strength: 0.8 } }], src); console.log('ok   chain'); } catch (e) { failures++; console.error('FAIL chain', e.message); }
// glitch: frame-driven, seeded, randomisable
{
  const g = (o) => applyFilter('glitch', src, o);
  const same = (a, b) => a.data.every((v, i) => v === b.data[i]);
  assert.ok(same(g({ seed: 4, frame: 3 }), g({ seed: 4, frame: 3 })), 'same seed+frame must repeat');
  assert.ok(!same(g({ seed: 4, frame: 0 }), g({ seed: 4, frame: 9 })), 'different frames must differ');
  assert.ok(!same(g({ seed: 4 }), g({ seed: 5 })), 'different seeds must differ');
  assert.ok(same(g({ intensity: 0 }), src), 'intensity 0 returns the source pixels');
  assert.ok(same(g({ burstChance: 0, idle: 0 }), src), 'a closed burst window leaves frames clean');
  const rnd = (await import('../glitch.js')).randomize;
  assert.deepEqual(rnd(9), rnd(9)); assert.notDeepEqual(rnd(9), rnd(10));
  for (let s = 1; s <= 20; s++) applyFilter('glitch', src, { ...rnd(s), frame: s });
  assert.equal([...(await import('../index.js')).frames('glitch', src, {}, 5)].length, 5);
  console.log('ok   glitch (frames, seeds, burst, randomize)');
}
assert.throws(() => applyFilter('nope', src), /Unknown filter/);
process.exit(failures ? 1 : 0);
