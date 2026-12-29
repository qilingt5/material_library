// Tests for the non-filter modules: compose, layout, cutout, motion, palette, timeline.
import assert from 'node:assert/strict';
import { createImage, parseColor } from '../utils.js';
import { solid, gradient, blend, fillBackground, BLEND_MODES } from '../compose.js';
import { scale, crop, saliency, smartCrop, fitCover, fitContain, fitExtend, textSafe, ensureContrast, contrastRatio, loginLayout } from '../layout.js';
import { matte, apply as cutout } from '../cutout.js';
import { ease, kenBurns, createParallax, lightSweep, breathe, sparkle, dust, transition, transitions } from '../motion.js';
import { dominantColors } from '../palette.js';
import { createTimeline } from '../timeline.js';

// subject (bright disc) on a dark gradient backdrop
function scene(w = 160, h = 120) {
  const img = createImage(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const j = (y * w + x) * 4, d = Math.hypot(x - w * 0.7, y - h * 0.5), v = 20 + y * 0.2;
    const inside = d < h * 0.28;
    img.data[j] = inside ? 220 - d : v; img.data[j + 1] = inside ? 190 - d : v; img.data[j + 2] = inside ? 140 : v + 6; img.data[j + 3] = 255;
  }
  return img;
}
const src = scene(), before = Uint8ClampedArray.from(src.data);
const same = (a, b) => a.width === b.width && a.data.every((v, i) => v === b.data[i]);
let n = 0; const ok = (m) => { n++; console.log('ok  ', m); };

// compose
const bg = solid(20, 20, '#102030'), fg = solid(10, 10, '#ff0000', 128);
const o1 = blend(bg, fg, { x: 5, y: 5 });
assert.ok(o1.data[(10 * 20 + 10) * 4] > 100 && o1.data[(2 * 20 + 2) * 4] === 0x10); ok('blend normal + alpha');
for (const m of Object.keys(BLEND_MODES)) blend(bg, fg, { mode: m });
assert.throws(() => blend(bg, fg, { mode: 'nope' })); ok('blend modes');
assert.equal(gradient(10, 10, [[0, '#000000'], [1, '#ffffff']], 0).data[0], 0); ok('gradient');
assert.equal(fillBackground(solid(4, 4, '#ff0000', 0), '#00ff00').data[1], 255); ok('fillBackground');

// layout
assert.deepEqual([scale(src, 40, 30).width, scale(src, 40, 30).height], [40, 30]);
assert.equal(crop(src, { x: 10, y: 10, width: 20, height: 10 }).height, 10);
const sal = saliency(src); assert.ok(sal.x > 0.55 && sal.x < 0.85, `saliency x ${sal.x}`); ok('scale/crop/saliency finds the subject');
const sc = smartCrop(src, { aspect: 1 }); assert.equal(Math.round(sc.rect.width), Math.round(sc.rect.height)); ok('smartCrop');
assert.equal(fitCover(src, 90, 160).height, 160); assert.equal(fitContain(src, 90, 160).width, 90); assert.equal(fitExtend(src, 320, 120).image.width, 320); ok('fit modes');
assert.ok(contrastRatio('#000000', '#ffffff') > 20.9);
const ts = textSafe(src, { side: 'left' }); const ec = ensureContrast(ts.image, ts.box, '#ffffff', 4.5); assert.ok(ec.ratio >= 4.5 || !ec.passes); ok('textSafe + ensureContrast');
const L = loginLayout(src, { width: 320, height: 180 }); assert.equal(L.side, 'left'); assert.ok(L.contrast.ratio >= 4.5 && L.contrast.passes); ok('loginLayout puts text opposite the subject');
assert.deepEqual(src.data, before, 'layout must not mutate input');

// cutout
const m = matte(src); const mid = m.alpha[60 * 160 + 112], corner = m.alpha[5 * 160 + 5];
assert.ok(mid > 0.9 && corner < 0.1, `matte ${mid} ${corner}`); assert.ok(cutout(src).data[3] < 20); ok('cutout isolates the subject');

// motion
assert.ok(ease.inOut(0) === 0 && Math.abs(ease.inOut(1) - 1) < 1e-9);
const kb = kenBurns(src, { t: 0.5, width: 80, height: 60 }); assert.equal(kb.width, 80);
assert.ok(!same(kenBurns(src, { t: 0, width: 80, height: 60 }), kenBurns(src, { t: 1, width: 80, height: 60 }))); ok('kenBurns moves');
const par = createParallax(src, { width: 80, height: 60 }); assert.ok(!same(par.render(0), par.render(0.25))); assert.ok(same(par.render(0), par.render(1)), 'orbit loops'); ok('parallax orbit loops');
for (const f of [lightSweep, breathe, sparkle, dust]) { assert.ok(same(f(src, { t: 0 }), f(src, { t: 1 })), `${f.name} loops`); assert.ok(!same(f(src, { t: 0 }), f(src, { t: 0.4 })) || f === breathe, `${f.name} animates`); }
ok('loop effects are seamless');
const other = createImage(160, 120); for (let i = 0; i < other.data.length; i += 4) { other.data[i] = 30; other.data[i + 1] = 90; other.data[i + 2] = 200; other.data[i + 3] = 255; }
for (const type of transitions) {
  assert.ok(same(transition(src, other, 0, { type }), src), `${type} t=0 is a`);
  assert.ok(type === 'glitch' || type === 'pixelsort' || same(transition(src, other, 1, { type }), other), `${type} t=1 is b`);
  const mid = transition(src, other, 0.5, { type, seed: 3 }); assert.equal(mid.width, 160); assert.ok(!same(mid, src) || type === 'pixelate');
}
ok(`${transitions.length} transitions`);

// palette
const dc = dominantColors(src, 3); assert.ok(dc.length === 3 && Math.abs(dc.reduce((a, c) => a + c.share, 0) - 1) < 1e-6); ok('dominantColors');

// timeline
const tl = createTimeline({ width: 64, height: 36, fps: 10, scenes: [
  { image: src, duration: 1.5, motion: { type: 'kenBurns' }, bake: ['sepia'], transition: { type: 'dissolve', duration: 0.5 } },
  { image: other, duration: 1.5, motion: { type: 'none' }, fx: [{ name: 'glitch', options: { seed: 2, burstChance: 1 } }, { type: 'lightSweep', period: 1 }] },
] });
assert.equal(tl.frameCount, 25); assert.equal(tl.renderFrame(0).width, 64);
assert.ok(!same(tl.renderFrame(0), tl.renderFrame(24)) && same(tl.renderFrame(7), tl.renderFrame(7)));
assert.equal([...tl.frames(0, 25, 5)].length, 5);
const a = tl.renderFrame(9), b = tl.renderFrame(11); assert.ok(!same(a, b)); ok('timeline renders, overlaps and is deterministic');
// presets
const { presets, applyPreset, recommend, listPresets } = await import('../presets.js');
for (const id of Object.keys(presets)) { const r = applyPreset(id, src, { frame: 3, seed: 2, brand: { shadow: '#102040', highlight: '#ffcc00', palette: ['#000000', '#336699', '#ffffff'] } }); assert.equal(r.width > 0, true, id); }
assert.equal(listPresets().length, Object.keys(presets).length);
const gl = Array.from({ length: 30 }, (_, f) => applyPreset('innovation-glitch', src, { frame: f, seed: 5 }));   // bursty: some frames are clean by design
assert.ok(gl.some((g) => !same(g, src)), 'glitch preset glitches in some frames');
assert.ok(gl.some((g, i) => i && !same(g, gl[i - 1])), 'animated preset changes with frame');
assert.equal(recommend({ scenarios: 'risk-management;market-conditions', terrain_hazard: 'swamp' })[0].id.startsWith('tech') || recommend({ scenarios: 'risk-management' })[0].id.startsWith('risk'), true);
assert.ok(recommend({ culture_values: 'heritage-and-tradition', login_screen_fit: 'primary', domain: 'greek' }, { limit: 3 }).length === 3);
assert.throws(() => applyPreset('nope', src));
for (const cls of ['greek/05_archaic/attic-black-figure', 'greek/06_classical/attic-red-figure', 'greek/07_hellenistic/vases']) {
  const best = recommend({ class_path: cls, domain: 'greek' })[0];
  assert.ok(best.id.startsWith('craft-') && best.why.includes('Greek vase'), `${cls} -> ${best.id}`);
}
assert.equal(recommend({})[0].id, 'login-hero', 'neutral default when nothing is known about the image');
ok('presets (all run, animated, recommend)');
console.log(`${n} module checks passed`);
