// Tests for the constructivist template family: recipes, site palette, determinism, checks, sets and the session.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as constructivism from '../movements/constructivism.js';
import { shapeTypes } from '../shapes.js';
import { axes, geometries, compositions, palettes, SITE, onSitePalette, parseRecipe, recipeId, recipeOptions, recipeDistance, planSet, recipes, renderTemplate, analyzeSubject } from '../templates/constructivist.js';
import { inspect, signature, compare, createSession, renderSet, pictureId, LIMITS } from '../templates/check.js';
import { createImage, parseColor } from '../utils.js';

let n = 0; const ok = (m) => { n++; console.log('ok  ', m); };
const same = (a, b) => a.width === b.width && a.data.length === b.data.length && a.data.every((v, i) => v === b.data[i]);
const paint = (w, h, f) => { const img = createImage(w, h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) img.data.set(f(x / w, y / h, x, y), (y * w + x) * 4); return img; };
// a two-colour figure on nothing, the same on white, a shaded ball on a studio backdrop, and a picture that is busy everywhere
const figure = (u, v) => (Math.hypot(u - 0.5, v - 0.3) < 0.16 ? [230, 60, 60, 255] : v > 0.46 && v < 0.86 && Math.abs(u - 0.5) < 0.26 - (0.86 - v) * 0.3 ? (Math.abs(u - 0.5) < 0.04 ? [250, 240, 230, 255] : [30, 40, 90, 255]) : null);
const icon = paint(300, 300, (u, v) => figure(u, v) || [0, 0, 0, 0]), logo = paint(300, 300, (u, v) => figure(u, v) || [255, 255, 255, 255]);
const ball = paint(320, 260, (u, v, x, y) => { const d = Math.hypot(u - 0.5, (v - 0.5) * 0.81) / 0.26, k = ((x * 7919 + y * 104729) % 13) - 6; return d < 1 ? [200, 170, 120, 0].map((c, i) => (i === 3 ? 255 : c * (0.35 + 0.65 * Math.max(0, 1 - Math.hypot(u - 0.42, v - 0.38) * 3.2)) + k)) : [96 + v * 50 + k / 3, 98 + v * 50 + k / 3, 104 + v * 50 + k / 3, 255]; });
const busy = paint(320, 240, (u, v, x, y) => { const k = 90 + 80 * Math.sin(x / 5 + Math.sin(y / 9) * 3) + 60 * Math.cos(y / 4 + x / 17); return [k, k * 0.8 + ((x * y) % 31), 140 - k * 0.3, 255]; });
const S = { width: 300, height: 300 };

// recipes
assert.equal(recipeId(parseRecipe('')), 'g01-c01-t01-p01-s52'); assert.equal(recipeId(parseRecipe('wedge-black-ground')), 'g02-c01-t01-p04-s52'); assert.equal(parseRecipe('cross-line').texture, 't05');
for (const r of planSet({ count: 30, seed: 4 })) assert.deepEqual(parseRecipe(recipeId(r)), r);
for (const bad of ['nope', 'g99', 'wedgex', { geometry: 'c01' }]) assert.throws(() => parseRecipe(bad)); ok('recipes: ids, names, round trip, bad input refused');
const names = Object.values(axes).flatMap((a) => Object.values(a).map((v) => v.name)); assert.equal(new Set(names).size, names.length);
for (const g of Object.values(geometries)) for (const s of g.shapes) { assert.ok(shapeTypes.includes(s.type)); assert.ok(['red', 'second', 'ink', 'paper'].includes(s.ink)); } ok('templates: unique names, known shapes and inks');

// site palette rule
for (const [id, p] of Object.entries(palettes)) { assert.equal(onSitePalette(p.colors), !p.offPalette, id); if (p.offPalette) assert.throws(() => renderTemplate(icon, id, S), /outside the four site colours/); else recipeOptions(id); }
assert.ok(!onSitePalette({ paper: '#e4e4e4' }) && !onSitePalette({ paper: '#ededed' }) && onSitePalette({ paper: '#ececec', red: SITE.pink }));
for (const r of planSet({ count: 60 })) assert.ok(!palettes[r.palette].offPalette); assert.ok(renderTemplate(icon, 'x02', { ...S, allowOffPalette: true }).image); ok('palette: locked to the site colours unless asked');

// subject types
assert.deepEqual([icon, logo, ball, busy].map((i) => analyzeSubject(i).type), ['flat', 'flat', 'photo', 'scene']);
assert.equal(analyzeSubject(ball, { as: 'scene' }).mask, null); assert.throws(() => analyzeSubject(ball, { as: 'x' })); for (const c of [[20, 20, 20], [250, 250, 250]]) { const r = renderTemplate(paint(300, 300, (u, v) => (figure(u, v) ? [...c, 255] : [0, 0, 0, 0])), '', S), i = 90 * 300 + 150; assert.ok(r.tones[i] < 0.1 && r.image.data[i * 4] < 70, 'a one-colour logo prints solid'); }
ok('subject types recognised, and can be forced; silhouettes print solid');

// planning
assert.deepEqual(planSet({ count: 12, seed: 3 }), planSet({ count: 12, seed: 3 })); assert.notDeepEqual(planSet({ count: 12, seed: 3 }).map((r) => r.geometry), planSet({ count: 12, seed: 4 }).map((r) => r.geometry));
const plan = planSet({ count: 10 }); for (let i = 0; i < plan.length; i++) for (let j = 0; j < i; j++) assert.ok(recipeDistance(plan[i], plan[j]) >= 1.5, `${recipeId(plan[i])} ${recipeId(plan[j])}`);
for (const f of Object.keys(axes)) for (const r of planSet({ count: 20, vary: [f] })) for (const o of Object.keys(axes)) if (o !== f) assert.equal(r[o], parseRecipe('')[o]);
assert.ok(planSet({ count: 9, fixed: { palette: 'p04' } }).every((r) => r.palette === 'p04')); const all = [...recipes({ seed: 2 })]; assert.equal(new Set(all.map(recipeId)).size, all.length); assert.ok(all.length > 3500); ok(`planning: repeatable, spread out, families hold the rest (${all.length} recipes)`);

// rendering
const before = Uint8ClampedArray.from(ball.data), a = renderTemplate(ball, 'g03-c08-t03-p04', S), b = renderTemplate(ball, 'g03-c08-t03-p04', S); assert.ok(same(a.image, b.image)); assert.deepEqual(ball.data, before); assert.equal(renderTemplate(icon, 'g01', { width: 300, height: 420 }).image.height, 420); ok('rendering: deterministic, input untouched, any format');
const far = (x, y) => compare(signature(x.image), signature(y.image)), base = renderTemplate(icon, '', S), seeded = far(base, renderTemplate(icon, 's77', S)).total; assert.ok(seeded < LIMITS.surface, `seed ${seeded}`);
for (const t of ['g08', 'c03', 'p04']) { const d = far(base, renderTemplate(icon, t, S)).colour; assert.ok(d > LIMITS.distance, `${t} ${d}`); } ok('difference: a new seed stays under the limit, a new template is over it');

// checks: every template on its own passes on a clean subject, and the faults they exist for are caught
for (const [axis, set] of Object.entries(axes)) for (const [id, v] of Object.entries(set)) if (!v.offPalette) { const c = inspect(renderTemplate(icon, id, S)); assert.ok(c.pass, `${axis} ${id}: ${c.problems.join('; ')}`); } ok('checks: every single template passes');
const spoil = (f) => { const r = renderTemplate(icon, '', S), img = { ...r.image, data: Uint8ClampedArray.from(r.image.data) }; f(img.data, r); return inspect({ ...r, image: img }).problems.join('; '); }, fill = (hex, when) => (d, r) => { const c = parseColor(hex); for (let i = 0; i < d.length / 4; i++) if (when(i, r)) d.set(c, i * 4); };
assert.match(spoil(fill('#2a62ff', (i) => i % 300 < 60)), /stray/); assert.match(spoil(fill('#e6e6e6', (i, r) => r.mask[i] < 0.5)), /pink.*empty|empty/); assert.match(spoil(fill('#ececec', (i, r) => r.mask[i] > 0.5)), /recognise/); assert.match(spoil(fill('#e6e6e6', () => true)), /too little pink.*too little black/); ok('checks: stray colour, empty sheet and lost subject are caught');

// sets and session
const session = createSession(), made = (o) => [...renderSet(icon, { count: 4, ...S, session, ...o })].filter((r) => !r.rejected), one = made(), two = made(), ids = [...one, ...two].map((r) => r.id);
assert.equal(one.length, 4); assert.equal(two.length, 4); assert.equal(new Set(ids).size, 8); const sigs = [...one, ...two].map((r) => signature(r.image)); for (let i = 0; i < 8; i++) for (let j = 0; j < i; j++) assert.ok(compare(sigs[i], sigs[j]).colour >= LIMITS.distance, `${ids[i]} ${ids[j]}`); ok('session: a second run adds new posters, all pairs differ');
const again = createSession(JSON.parse(JSON.stringify(session))); assert.deepEqual([...renderSet(icon, { ...S, session: again, templates: [ids[0]] })].map((r) => r.why), ['already made in this session']); ok('session: survives saving, refuses a repeat');
const twins = [...renderSet(icon, { ...S, templates: ['c10-p01', 'c10-p02'] })]; assert.match(twins[1].checks.problems.join(), /looks like/); ok('session: look-alikes under two names are reported');
assert.ok([...renderSet(icon, { count: 6, ...S, vary: ['texture'] })].filter((r) => !r.rejected).length >= 4); assert.equal(pictureId(icon), pictureId({ ...icon, data: Uint8ClampedArray.from(icon.data) })); assert.notEqual(pictureId(icon), pictureId(logo)); ok('texture family and picture ids');
for (const img of [ball, busy]) assert.equal([...renderSet(img, { count: 3, ...S })].filter((r) => !r.rejected).length, 3); ok('sets for a photograph and a busy picture');

// backward compatibility: the plain filter still prints exactly what it printed before it took parameters
const golden = path.join(path.dirname(fileURLToPath(import.meta.url)), 'constructivism.golden.json'), cases = { default: {}, level: { angle: 0, seed: 3 }, solid: { angle: 45, screen: 0.3 }, bare: { geometry: false }, geek: { red: '#FF4674', ink: '#141414', paper: '#e6e6e6', second: '#949494', seed: 9 } }, want = JSON.parse(fs.readFileSync(golden, 'utf8'));
for (const [img, k] of [[ball, 'ball'], [logo, 'logo']]) for (const [c, o] of Object.entries(cases)) assert.equal(pictureId(constructivism.apply(img, o)), want[`${k}/${c}`], `${k}/${c}`); ok('constructivism: earlier options give the earlier pixels');
console.log(`${n} template checks passed`);
