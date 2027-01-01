#!/usr/bin/env node
// Builds GALLERY.md: one thumbnail per filter, grouped by movement, from CC0 images in this library.
//
//   node filters/cli/gallery.mjs                    rebuild everything (uses several processes)
//   node filters/cli/gallery.mjs --only cubism,dada re-render some thumbnails, then rewrite the page
//
// Needs jpeg-js (npm install inside filters/).
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { applyFilter, listFilters, groups } from '../index.js';
import { crop as cropImage, limitSize, scale } from '../layout.js';

const self = fileURLToPath(import.meta.url), root = path.resolve(path.dirname(self), '..'), assets = path.resolve(root, '..', 'assets'), outDir = path.join(root, 'gallery'), RENDER = 640, THUMB = 320;

/** Source images, all CC0. x, y = centre of the square crop and side = its size as a share of the short side (scans have frames and colour bars at the edges). */
const SOURCES = {
  bust: ['greek/08_roman_greece/sculpture/met_248475_Marble_head_of_Epikouros.jpg', 'Marble head of Epikouros, Roman copy, The Met', 'https://www.metmuseum.org/art/collection/search/248475', { x: 0.5, y: 0.4, side: 1 }],
  pitcher: ['art/old-masters/met_437881_Young_Woman_with_a_Water_Pitcher.jpg', 'Johannes Vermeer, Young Woman with a Water Pitcher, The Met', 'https://www.metmuseum.org/art/collection/search/437881', { x: 0.47, y: 0.47, side: 0.86 }],
  girl: ['art/old-masters/met_437879_Study_of_a_Young_Woman.jpg', 'Johannes Vermeer, Study of a Young Woman, The Met', 'https://www.metmuseum.org/art/collection/search/437879', { x: 0.5, y: 0.45, side: 0.82 }],
  river: ['art/american-landscape-and-realism/met_10150_Merced_River_Yosemite_Valley.jpg', 'Albert Bierstadt, Merced River, Yosemite Valley, The Met', 'https://www.metmuseum.org/art/collection/search/10150', { x: 0.42, y: 0.5, side: 0.9 }],
  venice: ['art/old-masters/met_438100_The_Grand_Canal_Venice_Looking_South_toward_the_Rialto_Bridge.jpg', 'Canaletto, The Grand Canal, Venice, The Met', 'https://www.metmuseum.org/art/collection/search/438100', { x: 0.36, y: 0.52, side: 0.84 }],
  hummingbird: ['animals/birds/cc0_Eugenes_spectabilis_in_Costa_Rica_01.jpg', 'Bernard Gagnon, Eugenes spectabilis in Costa Rica', 'https://commons.wikimedia.org/wiki/File:Eugenes_spectabilis_in_Costa_Rica_01.jpg', { x: 0.52, y: 0.5, side: 1 }],
  coronet: ['animals/birds/cc0_Velvet_purple_coronet_Boissonneaua_jardini.jpg', 'E bailey, Velvet-purple coronet', 'https://commons.wikimedia.org/wiki/File:Velvet-purple_coronet-Boissonneaua_jardini.jpg', { x: 0.52, y: 0.5, side: 1 }],
  owl: ['animals/birds/cc0_Eurasian_eagle_owl_Almaty_01.jpg', 'Bgag, Eurasian eagle-owl, Almaty', 'https://commons.wikimedia.org/wiki/File:Eurasian_eagle-owl,_Almaty_01.jpg', { x: 0.47, y: 0.45, side: 0.8 }],
  horse: ['greek/04_geometric_dark_age/terracotta/met_252377_Terracotta_head_of_a_horse.jpg', 'Terracotta head of a horse, Greek, The Met', 'https://www.metmuseum.org/art/collection/search/252377', { x: 0.5, y: 0.5, side: 1 }],
};
const USE = {
  bust: 'emberGlow cuneiform basRelief material vasepainting engraving silverpoint daguerreotype solarization cubism constructivism artDeco popArt psychedelic streetStencil vaporwave asciiArt lowpoly makie blackWhite duotone cutout papercut wallDrawing surrealism',
  pitcher: 'blueHour phonkSleeve deepGrain fresco illuminatedManuscript stainedglass tapestry mannerism tenebrism pastel autochrome deStijl dada risograph dither girih viennaSecession halftone glitch colorField suprematism',
  girl: 'mosaic byzantineIcon embroidery sfumato woodcut etching sketch oilpaint postImpressionism fauvism expressionism orphism artBrut opArt comic plotter stippling artNouveau azulejo kente bauhaus',
  river: 'parchment inkWash ukiyoe watercolor romanticism videoArt sepia posterize celticInterlace',
  venice: 'seaGlass impressionism pointillism paletteKnife pixelSort blueprint cyberpunk duskFlare',
  hummingbird: 'persianMiniature actionPainting memphis andeanTextile cyanotype vignette aerochrome futurism',
  coronet: 'batik artsAndCrafts linocut kintsugi adjust sharpen denoise recolor finish gouacheCutout',
  owl: 'pixelate egyptianRelief',
  horse: 'cavePainting',
};
const sourceOf = Object.fromEntries(Object.entries(USE).flatMap(([s, list]) => list.split(' ').map((n) => [n, s])));
const OPTIONS = { finish: { radius: 0.08, border: 6, shadow: 1 }, adjust: { temperature: 0.45, contrast: 1.15, saturation: 1.2 }, glitch: { seed: 7, frame: 3 } };

const args = process.argv.slice(2), arg = (k) => { const i = args.indexOf(k); return i < 0 ? null : args[i + 1]; };
const list = listFilters({ sort: 'year' }), only = arg('--only')?.split(','), wanted = list.filter((f) => !only || only.includes(f.name));

if (arg('--shard')) {
  let jpeg; try { jpeg = (await import('jpeg-js')).default; } catch { console.error('Missing package. Run: cd filters && npm install'); process.exit(1); }
  const [part, parts] = arg('--shard').split('/').map(Number), cache = {};
  const load = (id) => (cache[id] ??= (() => { const [file, , , crop] = SOURCES[id], j = jpeg.decode(fs.readFileSync(path.join(assets, file)), { useTArray: true, formatAsRGBA: true, maxMemoryUsageInMB: 1024 }); const img = limitSize({ width: j.width, height: j.height, data: new Uint8ClampedArray(j.data) }, 1800), side = Math.round(crop.side * Math.min(img.width, img.height)), at = (c, max) => Math.round(Math.max(0, Math.min(max - side, c * max - side / 2))); return scale(cropImage(img, { x: at(crop.x, img.width), y: at(crop.y, img.height), width: side, height: side }), RENDER, RENDER); })());
  // sorting by source lets each process decode as few photographs as possible
  const jobs = [...wanted].sort((a, b) => (sourceOf[a.name] || '').localeCompare(sourceOf[b.name] || '')).filter((_, i, all) => Math.floor(i * parts / all.length) === part);
  for (const f of jobs) {
    const src = load(sourceOf[f.name] || 'bust'), opts = f.name === 'colorMatch' ? { reference: load('river') } : OPTIONS[f.name] || {}; let img = applyFilter(f.name, src, opts); img = scale(img, THUMB, Math.round(THUMB * img.height / img.width));
    const flat = Buffer.alloc(img.width * img.height * 4, 255); for (let i = 0; i < flat.length; i += 4) { const a = img.data[i + 3] / 255; for (let c = 0; c < 3; c++) flat[i + c] = img.data[i + c] * a + 255 * (1 - a); }
    fs.writeFileSync(path.join(outDir, `${f.name}.jpg`), jpeg.encode({ data: flat, width: img.width, height: img.height }, 84).data);
  }
  process.exit(0);
}

fs.mkdirSync(outDir, { recursive: true });
const N = Math.max(1, Math.min(4, os.cpus().length, wanted.length));
const codes = await Promise.all(Array.from({ length: N }, (_, i) => new Promise((done) => spawn(process.execPath, [self, '--shard', `${i}/${N}`, ...(only ? ['--only', only.join(',')] : [])], { stdio: 'inherit' }).on('exit', done))));
if (codes.some((c) => c)) { console.error('A render process failed.'); process.exit(1); }

const COLS = 4, slug = (s) => s.toLowerCase().replace(/[^a-z0-9 -]/g, '').replace(/ /g, '-');
let md = `# Filter gallery\n\n<!-- Generated by filters/cli/gallery.mjs. Edit that script or catalog.js, not this page. -->\n\nEvery filter in the catalog, ${list.length} in total, with default options (\`adjust\`, \`colorMatch\`, \`finish\` and \`glitch\` are shown with a few settings, because their defaults are neutral, need a reference image or vary per frame). Within each group the order is roughly chronological. See [README.md](README.md) for options and usage.\n\nThe looks are inspired by the movements and techniques named here. They are algorithmic interpretations, not reproductions of particular works, and motifs from living craft traditions such as kente, batik and Andean weaving are simplified and carry none of their specific meanings.\n\n${Object.entries(groups).map(([g, label]) => `[${label}](#${slug(label)}) (${list.filter((f) => f.group === g).length})`).join(' · ')}\n`;
for (const [g, label] of Object.entries(groups)) {
  const items = list.filter((f) => f.group === g); md += `\n## ${label}\n\n|${' |'.repeat(COLS)}\n|${'---|'.repeat(COLS)}\n`;
  for (let i = 0; i < items.length; i += COLS) md += `| ${Array.from({ length: COLS }, (_, k) => { const f = items[i + k]; return f ? `![${f.name}](gallery/${f.name}.jpg)<br>**\`${f.name}\`**<br>${f.movement}${f.period ? `<br>${f.period}` : ''}` : ' '; }).join(' | ')} |\n`;
}
md += `\n## Source images\n\nAll CC0 1.0, from the asset library in this repository.\n\n${Object.values(SOURCES).map(([file, credit, url]) => `- [${credit}](${url}): \`assets/${file}\``).join('\n')}\n`;
fs.writeFileSync(path.join(root, 'GALLERY.md'), md);
console.log(`${wanted.length} thumbnail(s) rendered, GALLERY.md lists ${list.length} filters`);
