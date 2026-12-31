// Checks the catalog as a whole: metadata, documentation, option handling and awkward inputs.
//   node test/catalog.mjs            all parts
//   node test/catalog.mjs 0/4        one shard of the per-filter checks (npm test runs the shards side by side)
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { filters, applyFilter, listFilters, catalog, groups } from '../index.js';

const here = path.dirname(fileURLToPath(import.meta.url)), [part, parts] = (process.argv[2] || '0/1').split('/').map(Number), names = Object.keys(filters);
let failures = 0;
const check = (label, fn) => { try { fn(); } catch (e) { failures++; console.error(`FAIL ${label}: ${e.message}`); } };
const make = (w, h, px) => { const data = new Uint8ClampedArray(w * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) data.set(px(x, y), (y * w + x) * 4); return { width: w, height: h, data }; };
const same = (a, b) => a.width === b.width && a.height === b.height && Buffer.compare(Buffer.from(a.data.buffer), Buffer.from(b.data.buffer)) === 0;
const spread = (img) => { let lo = 765, hi = 0; for (let i = 0; i < img.data.length; i += 4) { const v = img.data[i] + img.data[i + 1] + img.data[i + 2]; lo = Math.min(lo, v); hi = Math.max(hi, v); } return hi - lo; };

// ---- whole-catalog checks (first shard only) ----
if (part === 0) {
  const readme = fs.readFileSync(path.join(here, '..', 'README.md'), 'utf8'), files = fs.readdirSync(path.join(here, '..', 'movements')).filter((f) => f !== 'index.js').map((f) => f.replace('.js', ''));
  check('catalog size', () => assert.equal(names.length, 102));
  check('registry and metadata cover the same filters', () => assert.deepEqual([...names].sort(), Object.keys(catalog).sort()));
  check('every file in movements/ is registered', () => assert.deepEqual(files.filter((f) => !filters[f]), []));
  check('names are unique and match their key', () => { for (const n of names) assert.equal(filters[n].name, n); });
  check('group filter', () => { assert.equal(Object.keys(groups).reduce((s, g) => s + listFilters({ group: g }).length, 0), names.length); for (const g of Object.keys(groups)) assert.ok(listFilters({ group: g }).length, `${g} is empty`); });
  check('chronological order', () => { const y = listFilters({ sort: 'year' }).map((f) => f.year ?? Infinity); for (let i = 1; i < y.length; i++) assert.ok(y[i] >= y[i - 1]); });
  for (const f of listFilters()) check(`metadata of ${f.name}`, () => { assert.ok(f.description.length > 20 || f.group === 'tools'); assert.ok(groups[f.group] && f.movement); if (f.group !== 'tools') assert.ok(f.period && Number.isFinite(f.year)); assert.ok(readme.includes(`\`${f.name}\``), 'missing from README.md'); });
  // a documented option that the code never reads is a broken promise
  for (const n of files) check(`options of ${n}`, () => { const src = fs.readFileSync(path.join(here, '..', 'movements', `${n}.js`), 'utf8'); for (const k of Object.keys(filters[n].defaults)) assert.ok(src.includes(`o.${k}`), `option "${k}" is never used`); });
}

// ---- per-filter checks ----
const photo = (w, h) => make(w, h, (x, y) => { const d = Math.hypot((x - w * 0.5) * 1.5, y - h * 0.52) / Math.min(w, h), s = d < 0.3 ? 1 : 0; return [s ? 225 - 260 * d : 40 + 60 * x / w, s ? 170 - 200 * d + 30 * Math.sin(x / 3) : 60 + 70 * y / h, s ? 130 : 110 - 40 * x / w, 255]; });
const grey = (img) => make(img.width, img.height, (x, y) => { const j = (y * img.width + x) * 4, l = 0.2126 * img.data[j] + 0.7152 * img.data[j + 1] + 0.0722 * img.data[j + 2]; return [l, l, l, 255]; });
const base = photo(90, 70), small = photo(160, 128), INPUTS = {
  'one pixel': make(1, 1, () => [120, 80, 200, 255]), 'three pixels': make(3, 1, (x) => [x * 100, 90, 30, 255]), 'thin strip': photo(5, 80), 'wide strip': photo(120, 4),
  black: make(40, 32, () => [0, 0, 0, 255]), white: make(40, 32, () => [255, 255, 255, 255]), transparent: make(40, 32, (x) => [200, 60, 60, x < 20 ? 0 : 128]),
};
const GROWS = new Set(['finish']), CLEAR = new Set(['cutout', 'finish']);
names.filter((_, i) => i % parts === part).forEach((n) => {
  const seeded = Object.hasOwn(filters[n].defaults, 'seed'), isNew = fs.existsSync(path.join(here, '..', 'movements', `${n}.js`));
  for (const [label, img] of Object.entries(INPUTS)) check(`${n} on ${label}`, () => {
    const copy = Uint8ClampedArray.from(img.data), out = applyFilter(n, img); if (!GROWS.has(n)) assert.deepEqual([out.width, out.height], [img.width, img.height]); assert.equal(out.data.length, out.width * out.height * 4); assert.deepEqual(img.data, copy, 'input was modified');
    if (isNew) for (let i = 3; i < out.data.length; i += 4) assert.equal(out.data[i], 255, 'output must be opaque');
  });
  if (CLEAR.has(n)) return;
  check(`${n} on a black-and-white photo`, () => assert.ok(spread(applyFilter(n, grey(base))) > 60, 'almost no contrast left'));
  if (isNew) {
    const a = applyFilter(n, base); check(`${n} changes the picture`, () => assert.ok(!same(a, base)));
    check(`${n} repeats for one seed`, () => assert.ok(same(a, applyFilter(n, base)))); if (seeded) check(`${n} varies with the seed`, () => assert.ok(!same(a, applyFilter(n, base, { seed: 987 })), 'seed has no effect'));
    // every numeric or boolean option must do something visible
    for (const [k, v] of Object.entries(filters[n].defaults)) if (k !== 'seed' && (typeof v === 'boolean' || typeof v === 'number')) check(`${n} option ${k}`, () => { const other = { [k]: typeof v === 'boolean' ? !v : v ? v * 0.4 : 0.7 }, acts = (img) => !same(applyFilter(n, img), applyFilter(n, img, other)); assert.ok(acts(small) || acts(photo(480, 400)), 'has no effect'); });        // offsets of a pixel or less need the larger picture
  }
});

// ---- named modes and palettes ----
const VARIANTS = {
  basRelief: ['material', 'limestone', 'alabaster', 'basalt', 'concrete'], kintsugi: ['glaze', 'celadon', 'white', 'tenmoku', 'cobalt', 'none'], azulejo: ['mode', 'tiles', 'porcelain'], persianMiniature: ['ground', 'gold', 'lilac', 'green', 'none'],
  silverpoint: ['ground', 'blue', 'rose', 'buff', 'green', '#c9b8a0'], solarization: ['toning', 'silver', 'selenium', 'gold'], cubism: ['palette', 'analytic', 'synthetic'], artDeco: ['scheme', 'midnight', 'ruby', 'jade'], opArt: ['mode', 'waves', 'rings', 'discs'],
  psychedelic: ['scheme', 'fillmore', 'avalon', 'electric'], streetStencil: ['wall', 'concrete', 'brick'], risograph: ['texture', 'grain', 'screen'], dither: ['palette', 'mac', 'gameboy', 'cga', 'c64', 'ega', ['#102030', '#e0d0b0']],
  asciiArt: ['mode', 'terminal', 'ansi', 'typewriter'], plotter: ['mode', 'waves', 'spiral', 'zigzag'], woodcut: ['tones', 0, 1, 2], suprematism: ['ground', '#f1ece0', '#1b1a1c'],
};
Object.entries(VARIANTS).filter((_, i) => i % parts === part).forEach(([n, [key, ...values]]) => check(`${n} ${key}`, () => {
  const seen = values.map((v) => applyFilter(n, base, { [key]: v })); for (let i = 1; i < seen.length; i++) for (let j = 0; j < i; j++) assert.ok(!same(seen[i], seen[j]), `${values[i]} equals ${values[j]}`);
}));
if (part === 0) {
  for (const p of ['bayer', 'atkinson', 'floyd']) check(`dither ${p}`, () => applyFilter('dither', base, { pattern: p }));
  for (const [n, o] of [['basRelief', { material: 'jelly' }], ['kintsugi', { glaze: 'jelly' }], ['azulejo', { mode: 'jelly' }], ['persianMiniature', { ground: 'jelly' }], ['solarization', { toning: 'jelly' }], ['cubism', { palette: 'jelly' }], ['artDeco', { scheme: 'jelly' }], ['opArt', { mode: 'jelly' }], ['psychedelic', { scheme: 'jelly' }], ['streetStencil', { wall: 'jelly' }], ['risograph', { texture: 'jelly' }], ['dither', { palette: 'jelly' }], ['dither', { pattern: 'jelly' }], ['asciiArt', { mode: 'jelly' }], ['plotter', { mode: 'jelly' }]]) check(`${n} rejects ${JSON.stringify(o)}`, () => assert.throws(() => applyFilter(n, base, o), /Unknown|Use /));
}
console.log(`${failures ? 'FAIL' : 'ok  '} catalog checks, shard ${part + 1} of ${parts}${failures ? `: ${failures} problem(s)` : ''}`);
process.exit(failures ? 1 : 0);
