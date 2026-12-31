// Tests for the text renderer (text/): font reading, rasterising, layout, styles and the link to the filters.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { renderText, drawText, prepareFonts, parseFont, loadFont, loadBundledFont, bundledFonts, styles, listStyles, layout, cleanText } from '../text/index.js';
import { rasterizer, signedDistance } from '../text/raster.js';
import { applyFilter, filterLayer } from '../index.js';
import { solid } from '../compose.js';

const here = path.dirname(fileURLToPath(import.meta.url));
let n = 0;
const ok = (m) => { n++; console.log('ok  ', m); };
const same = (a, b) => a.width === b.width && a.height === b.height && Buffer.from(a.data.buffer).equals(Buffer.from(b.data.buffer));
const inked = (img) => { let k = 0; for (let j = 3; j < img.data.length; j += 4) if (img.data[j] > 0) k++; return k; };

// ---- a tiny CFF (.otf) font built here: one glyph, a box with a curved top, drawn through a subroutine ----

const u16 = (v) => [(v >> 8) & 255, v & 255], u32 = (v) => [...u16(v >>> 16), ...u16(v & 65535)];
function sfnt(signature, tables, start = 0) {
  const tags = Object.keys(tables), head = [...signature, ...u16(tags.length), 0, 0, 0, 0, 0, 0], body = [];
  let offset = start + 12 + tags.length * 16;
  for (const tag of tags) {
    head.push(...Buffer.from(tag), ...u32(0), ...u32(offset + body.length), ...u32(tables[tag].length));
    body.push(...tables[tag]); while (body.length % 4) body.push(0);
  }
  return [...head, ...body];
}
function tinyCff() {
  const index = (items) => (items.length ? [...u16(items.length), 1, ...items.reduce((o, it) => [...o, o[o.length - 1] + it.length], [1]), ...items.flat()] : [0, 0]);
  const num = (v) => [28, ...u16(v & 65535)];
  // subroutine: up 500, then a curve across the top
  const sub = [...num(0), ...num(500), 5, ...num(100), ...num(200), ...num(300), ...num(0), ...num(100), ...num(-200), 8, 11];
  const glyph = [...num(100), ...num(0), 21, ...num(-107), 10, ...num(0), ...num(-500), 5, 14];
  const header = [1, 0, 4, 1], name = index([[...Buffer.from('Tiny')]]), strings = index([]), globals = index([]);
  const chars = index([[14], glyph]), subrs = index([sub]), priv = [...num(4), 19];
  const topLength = index([[...num(0), 17, ...num(0), ...num(0), 18]]).length; // offsets are fixed width, so the size is known first
  const charsAt = header.length + name.length + topLength + strings.length + globals.length, privAt = charsAt + chars.length;
  const top = index([[...num(charsAt), 17, ...num(priv.length), ...num(privAt), 18]]);
  return [...header, ...name, ...top, ...strings, ...globals, ...chars, ...priv, ...subrs];
}
function tinyFont(start = 0) {
  const head = new Array(54).fill(0); head.splice(18, 2, ...u16(1000));
  const hhea = new Array(36).fill(0); hhea.splice(4, 4, ...u16(800), ...u16(-200 & 65535)); hhea.splice(34, 2, ...u16(2));
  const seg4 = [...u16(4), ...u16(32), ...u16(0), ...u16(4), ...u16(4), ...u16(1), ...u16(0), ...u16(65), ...u16(0xffff), ...u16(0), ...u16(65), ...u16(0xffff), ...u16((1 - 65) & 65535), ...u16(1), ...u16(0), ...u16(0)];
  return sfnt([...Buffer.from('OTTO')], { 'CFF ': tinyCff(), cmap: [...u16(0), ...u16(1), ...u16(3), ...u16(1), ...u32(12), ...seg4], head, hhea, hmtx: [...u16(600), ...u16(0), ...u16(700), ...u16(100)], maxp: [...u32(0x5000), ...u16(2)] }, start);
}

const tiny = parseFont(Uint8Array.from(tinyFont()));
assert.equal(tiny.outlines, 'cff'); assert.equal(tiny.glyphFor(65), 1); assert.equal(tiny.glyphFor(66), 0); assert.equal(tiny.advance(1), 700);
assert.deepEqual(tiny.path(1), [['M', 100, 0], ['L', 100, 500], ['C', 200, 700, 500, 700, 600, 500], ['L', 600, 0], ['Z']]); ok('CFF outlines: charstrings and subroutines');
const first = 20, ttc = [...Buffer.from('ttcf'), 0, 1, 0, 0, ...u32(2), ...u32(first), ...u32(first + tinyFont(first).length), ...tinyFont(first)];
ttc.push(...tinyFont(ttc.length));
assert.equal(parseFont(Uint8Array.from(ttc), { index: 1 }).glyphFor(65), 1); assert.throws(() => parseFont(Uint8Array.from(ttc), { index: 2 }), /out of range/); ok('font collections (.ttc)');
assert.throws(() => parseFont(Buffer.from('not a font at all')), /Not a TrueType/); assert.throws(() => parseFont(Buffer.from('wOF2aaaaaaaaaaaa')), /WOFF/); ok('unsupported files are refused with a reason');

// ---- bundled fonts ----

for (const id of Object.keys(bundledFonts)) {
  const font = await loadBundledFont(id), cjk = ['ma-shan', 'yuji-boku', 'iansui', 'kuaile', 'noto-tc-black'].includes(id), ch = cjk ? '春' : 'A';
  assert.ok(font.has(ch.codePointAt(0)), `${id} lacks ${ch}`); assert.ok(font.path(font.glyphFor(ch.codePointAt(0))).length > 4, `${id} has no outline`);
  const licence = fs.readFileSync(path.join(here, '..', 'fonts', path.dirname(bundledFonts[id].file), 'OFL.txt'), 'utf8');
  assert.ok(/SIL Open Font License/i.test(licence) && /copyright/i.test(licence), `${id} licence`);
}
ok(`${Object.keys(bundledFonts).length} bundled fonts parse and carry their licence`);
const play = await loadBundledFont('playfair-black'), g = (c) => play.glyphFor(c.codePointAt(0));
assert.ok(play.kern(g('A'), g('V')) < 0); ok('kerning');
assert.ok(play.substitute([...'office'].map(g), ['liga']).length < 6); assert.equal(play.substitute([...'office'].map(g), []).length, 6); ok('ligatures (GSUB)');

// ---- rasteriser ----

const r = rasterizer(20, 20), square = [[2.5, 3], [12.5, 3], [12.5, 9.5], [2.5, 9.5]];
square.forEach((p, i) => { const q = square[(i + 1) % 4]; r.line(p[0], p[1], q[0], q[1]); });
const cov = r.finish();
assert.ok(Math.abs(cov.reduce((a, b) => a + b, 0) - 65) < 0.01); assert.equal(cov[5 * 20 + 2], 0.5); ok('coverage is the exact area');
const sd = signedDistance(cov, 20, 20);
assert.ok(sd[6 * 20 + 7] < -2 && Math.abs(sd[6 * 20 + 17] - 4.5) < 0.6); ok('signed distance');

// ---- text input and layout ----

assert.equal(cleanText(Buffer.from('café 春\r\n\tx')), 'café 春\n    x'); assert.equal(cleanText('e\u0301'), 'é'); ok('UTF-8 bytes and strings, normalised');
assert.throws(() => cleanText(Buffer.from([0xff, 0xfe, 0x41])), /UTF-8/); assert.throws(() => cleanText('\ud800'), /surrogate/); assert.throws(() => cleanText('مرحبا'), /shaping/); assert.throws(() => cleanText(42)); ok('invalid and unsupported input is refused');
const noto = await loadBundledFont('noto-tc-black'), at = (text, o = {}) => layout(text, { fonts: [noto], size: 100, ...o });
const lines = (b) => Array.from({ length: b.lines }, (_, i) => b.glyphs.filter((q) => q.line === i).map((q) => q.c).join(''));
assert.deepEqual(lines(at('春风又绿江南岸', { maxLength: 320 })), ['春风又', '绿江', '南岸']); ok('even wrapping');
for (const max of [220, 310, 420, 530]) for (const l of lines(at('你好，世界。「引號」也要正確！', { maxLength: max }))) assert.ok(!/^[，。」！]/.test(l) && !/「$/.test(l), `${max}: ${l}`);
ok('Chinese punctuation never starts a line, opening brackets never end one');
const column = at('春天\n秋天', { writing: 'vertical' });
assert.ok(column.glyphs[0].x > column.glyphs[2].x && column.glyphs[1].y > column.glyphs[0].y && column.width < column.height + 100); ok('vertical writing runs top to bottom, right to left');
const turned = at('春AB', { writing: 'vertical' });
assert.equal(turned.glyphs[0].rotate, 0); assert.equal(turned.glyphs[1].rotate, Math.PI / 2); ok('Latin runs turn sideways in columns');
assert.deepEqual(layout('a 🎉 b', { fonts: [play] }).missing, ['🎉']); ok('missing characters are reported');

// ---- rendering ----

const picture = applyFilter('adjust', solid(64, 48, '#3a7bd5'));
assert.equal(listStyles().length, Object.keys(styles).length); assert.ok(listStyles().length >= 18);
for (const { name, description, background } of listStyles()) {
  const words = styles[name].vertical ? '山水' : 'Ag', o = { style: name, size: 48, picture, font: await prepareFonts(words, { style: name }) };
  const a = renderText(words, o), b = renderText(words, o);
  assert.ok(description.length > 20, name); assert.ok(inked(a) > 200, `${name} draws nothing`); assert.ok(same(a, b), `${name} is not repeatable`);
  if (background) { assert.equal(inked(a), a.width * a.height, `${name} has a ground`); assert.ok(inked(renderText(words, { ...o, background: 'transparent' })) < a.width * a.height); }
  else assert.equal(a.data[3], 0, `${name} corner should be clear`);
}
ok(`${listStyles().length} styles render, repeatably`);
const plainFont = { font: 'playfair-black', size: 60 };
assert.ok(!same(renderText('Ag', { ...plainFont, style: 'ink', seed: 1 }), renderText('Ag', { ...plainFont, style: 'ink', seed: 2 }))); ok('seed changes the texture');
const red = renderText('I', { ...plainFont, color: '#ff0000' });
assert.ok(red.data.some((v, i) => i % 4 === 0 && v === 255 && red.data[i + 3] === 255 && red.data[i + 1] === 0)); ok('colour override');
const fixed = renderText('A long heading that has to wrap onto lines', { font: 'playfair-black', width: 300, height: 200 });
assert.deepEqual([fixed.width, fixed.height], [300, 200]); assert.ok(fixed.info.lines > 1 && fixed.info.bounds.x0 >= 0 && fixed.info.bounds.x1 <= 300 && fixed.info.bounds.y1 <= 200); ok('type is fitted to the canvas');
const flat = renderText('ARCH', { font: 'playfair-black', size: 80 }), arch = renderText('ARCH', { font: 'playfair-black', size: 80, curve: 120 });
assert.ok(arch.height > flat.height * 1.2); assert.ok(!same(flat, renderText('ARCH', { font: 'playfair-black', size: 80, jitter: 1 }))); ok('curve and jitter move the letters');
for (const empty of ['', '   ', '\n\n']) assert.equal(inked(renderText(empty, plainFont)), 0); ok('empty text is a blank picture');
assert.throws(() => renderText('x', { style: 'nope' }), /Unknown text style/); assert.throws(() => renderText('x', { font: 'nope' }), /Unknown font/); assert.throws(() => renderText('x'.repeat(200), { font: 'playfair-black', size: 4000, wrap: false }), /too large/);
assert.throws(() => renderText('x', { style: 'window', font: 'abril' }), /picture/); ok('clear errors');
loadFont(fs.readFileSync(path.join(here, '..', 'fonts', bundledFonts.pacifico.file)), 'mine');
assert.ok(inked(renderText('own font', { font: 'mine', size: 40 })) > 100); ok('your own font by name');
const seal = renderText('山高水長', { style: 'seal', size: 60, font: 'noto-tc-black' });
assert.ok(Math.abs(seal.width - seal.height) < 30 && seal.info.lines === 2); ok('a four-character seal is a square block');
assert.deepEqual((await prepareFonts('龍飛', { style: 'ink' })).map((f) => f.family), ['Yuji Boku']); assert.equal((await prepareFonts('春风', { style: 'ink' }))[0].family, 'Ma Shan Zheng'); ok('one brush face for the whole line');
assert.equal((await prepareFonts('Hi 春', { font: 'pacifico' })).length, 2); ok('fallback font for missing characters');

// ---- shaped text (Pretext's line-by-line widths) ----

const prose = 'Good typography is invisible; artistic typography wants to be seen. Words become shapes, and shapes become pictures that can be read.';
const round = renderText(prose, { font: 'playfair-black', shape: 'circle', width: 600, height: 600 });
assert.ok(!round.info.overflow && round.info.lines > 4);
let outside = 0;
for (let y = 0; y < 600; y++) for (let x = 0; x < 600; x++) if (round.data[(y * 600 + x) * 4 + 3] > 128 && Math.hypot(x - 300, y - 300) > 302) outside++;
assert.equal(outside, 0); ok('text fills a circle and stays inside it');
const stencil = solid(200, 200, '#000000', 0);
for (let y = 0; y < 200; y++) for (let x = 0; x < 100; x++) stencil.data[(y * 200 + x) * 4 + 3] = 255;
assert.ok(renderText(prose, { font: 'playfair-black', shape: stencil, width: 500, height: 500 }).info.bounds.x1 <= 252); ok('the opaque part of a picture as the shape');
assert.ok(renderText(prose, { font: 'playfair-black', shape: 'triangle', size: 90, width: 500, height: 500 }).info.overflow); assert.throws(() => renderText('x', { font: 'abril', shape: 'star' }), /Unknown shape/); ok('text that does not fit its shape is reported');

// ---- the line breaker leaves the page alone ----

const had = Object.getOwnPropertyDescriptor(globalThis, 'OffscreenCanvas');
class PageCanvas {}
globalThis.OffscreenCanvas = PageCanvas;
renderText('one two three four five six', { font: 'abril', size: 30, maxWidth: 120 });
assert.equal(globalThis.OffscreenCanvas, PageCanvas); if (had) Object.defineProperty(globalThis, 'OffscreenCanvas', had); else delete globalThis.OffscreenCanvas; assert.equal(typeof globalThis.OffscreenCanvas, had ? 'function' : 'undefined'); ok('OffscreenCanvas is restored after breaking lines');
assert.ok(lines(at('soft\u00adware engi\u00adneering', { maxLength: 320, fonts: [play] })).some((l) => l.endsWith('-'))); ok('soft hyphens show only where a line breaks');

const breaksAs = (userAgent) => execFileSync(process.execPath, ['--input-type=module', '-e', `
  Object.defineProperty(globalThis, 'navigator', { value: { userAgent: '${userAgent}', vendor: '', platform: 'MacIntel', language: 'en' }, configurable: true });
  const { breakParagraph } = await import('${new URL('../text/breaking.js', import.meta.url).href}');
  const width = (t) => [...t].length * 50;
  const out = [];
  for (let max = 150; max <= 900; max += 75) for (const t of ['Hello, world (again) at 3.14 https://a.b/c-d?x=1', 'ひらがなとカタカナ、ゃゅょっーの禁則。『本』です。']) out.push(breakParagraph(t, width, max, false).lines);
  console.log(JSON.stringify(out) + (navigator.platform === 'MacIntel' ? '' : ' navigator changed'));
`], { encoding: 'utf8' });
const chromeBreaks = breaksAs('Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36');
assert.equal(breaksAs('Mozilla/5.0 (X11; rv:140.0) Gecko/20100101 Firefox/140.0'), chromeBreaks);
assert.equal(breaksAs('Mozilla/5.0 (Macintosh) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15'), chromeBreaks); ok('lines break the same under every browser identity');

// ---- no font given: the same faces prepareFonts picks ----

await prepareFonts('山高水長', { style: 'ink' });
assert.deepEqual(renderText('山高水長', { style: 'ink', size: 40 }).info.missing, []); ok('renderText without a font uses the loaded alternates');
assert.throws(() => renderText('x', { wave: { amplitude: 1 } }), /wave must be a number/); ok('a wrongly shaped option is refused');

// ---- with pictures and filters ----

const photo = solid(400, 300, '#203040'), before = Uint8ClampedArray.from(photo.data);
const lettered = drawText(photo, 'Title', { font: 'playfair-black', position: 'bottom', color: 'auto' });
assert.deepEqual([lettered.width, lettered.height], [400, 300]); assert.deepEqual(photo.data, before); assert.ok(!same(lettered, photo)); ok('drawText leaves the source alone');
const rows = (img) => Array.from({ length: 300 }, (_, y) => y).filter((y) => img.data.slice(y * 1600, (y + 1) * 1600).some((v, i) => v !== photo.data[y * 1600 + i]));
assert.ok(rows(lettered)[0] > 150 && rows(drawText(photo, 'Title', { font: 'playfair-black', position: 'top', color: '#ffffff' }))[0] < 60); assert.ok(lettered.data.some((v, i) => i % 4 === 0 && v === 255)); ok('position, and automatic light ink on a dark picture');
assert.throws(() => drawText(photo, 'x', { position: 'middle', font: 'abril' }), /Unknown position/);
const chain = applyFilter([{ name: 'sepia' }, { text: 'Chain', options: { font: 'abril', style: 'neon' } }, 'vignette'], photo);
assert.deepEqual([chain.width, chain.height], [400, 300]); ok('a text step in a filter chain');
const layer = renderText('Layer', { style: 'gradient', font: 'abril', size: 60 }), filtered = filterLayer(layer, 'phonkSleeve');
assert.ok(filtered.data.every((v, i) => i % 4 !== 3 || v === layer.data[i])); assert.ok(!same(filtered, layer)); ok('filterLayer keeps the transparency');

// ---- command line ----

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'text-test-'));
try {
  const out = path.join(tmp, 'a.png'), file = path.join(tmp, 't.txt');
  fs.writeFileSync(file, '藝術字體\nart type\n');
  execFileSync(process.execPath, [path.join(here, '..', 'cli', 'text.mjs'), '--text-file', file, '--style', 'outline', '--size', '40', '--out', out]);
  assert.ok(fs.statSync(out).size > 1000);
  fs.writeFileSync(file, Buffer.from([0xc3, 0x28]));
  assert.throws(() => execFileSync(process.execPath, [path.join(here, '..', 'cli', 'text.mjs'), '--text-file', file, '--out', out], { stdio: 'pipe' }));
  ok('command line reads UTF-8 files and refuses bad bytes');
} finally { fs.rmSync(tmp, { recursive: true, force: true }); }

console.log(`${n} text checks passed`);
