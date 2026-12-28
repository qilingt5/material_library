# filters — image toolkit for the asset library

Filters, layout, motion, presets, a WebGL2 renderer, a worker pool and a batch CLI for restyling and animating the library's images.

Dependency-free ES modules (no build step, no packages). They run in the browser (canvas) and in Node 18+.
Each filter takes an image and returns a **new** image; the input is never modified. Output is deterministic
for a given `seed`, so a login-screen animation renders the same on every load.

An "image" is `{ width, height, data }` where `data` is a `Uint8ClampedArray` of RGBA bytes — the same shape as
the browser's `ImageData`, so canvas pixels can be passed straight in.

## What is here

| Area | Files | What it gives you |
|---|---|---|
| **Looks** (image → image) | 34 filter modules, `index.js` registry | sketch, black-and-white, cyberpunk, parchment, halftone, glitch, oil paint, watercolour, engraving, mosaic, stained glass, low-poly, blueprint, Greek vase painting, gold/bronze/marble, Gaussian blur, film colour grades, and more (table below) |
| **Layout** | `layout.js`, `cutout.js`, `compose.js` | smart crop, subject cutout, text-safe zones with a contrast guarantee, one-call login layout, blend modes |
| **Motion** | `motion.js`, `timeline.js` | Ken Burns, single-photo parallax, looping effects, 11 transitions, a scene sequencer |
| **Presets** | `presets.js` | 33 named recipes, most tied to the catalog's culture values, plus `recommend()` per asset |
| **Speed** | `gpu.js`, `worker.js`, `workerClient.js` | WebGL2 renderer for real-time frames; worker pool for the heavy CPU looks |
| **Batch** | `cli/render.mjs` | render assets by folder or catalog query, with an attribution file next to every output |

## Filters

| Module | Name | Look | Main options (defaults) |
|---|---|---|---|
| `sketch.js` | `sketch` | Hand-drawn pencil sketch: dodge-blended lines, outlines, hatching in shadows, wobble, paper grain | `detail`, `edgeStrength`, `wobble`, `hatching`, `grain`, `paper`, `graphite` |
| `blackWhite.js` | `blackWhite` | Black-and-white (`luma`, `highContrast`, `threshold` modes) | `mode`, `contrast`, `brightness`, `threshold`, `grain` |
| `cyberpunk.js` | `cyberpunk` | Neon magenta/cyan grade, bloom, edge glow, chromatic aberration, scanlines, glitch bands | `tint`, `contrast`, `bloom`, `aberration`, `scanlines`, `edgeGlow`, `glitch` |
| `parchment.js` | `parchment` | Ink on aged, fibrous parchment with stains, foxing and burnt edges | `ink`, `aging`, `burn`, `fibre`, `paperLight`, `paperDark`, `inkColor` |
| `halftone.js` | `halftone` | Newspaper halftone: rotated dot screen on newsprint; `mode: 'cmyk'` for a four-colour print | `mode`, `cellSize`, `angle`, `contrast`, `dotGain`, `ink`, `paper`, `grain`, `misregistration` |
| `sepia.js` | `sepia` | Warm sepia toning with fade and grain | `strength`, `fade`, `grain` |
| `duotone.js` | `duotone` | Two-colour gradient map — good for brand colours | `shadow`, `highlight`, `contrast` |
| `pixelate.js` | `pixelate` | Pixel-art mosaic, optional colour reduction | `blockSize`, `levels` |
| `posterize.js` | `posterize` | Flat luminance bands that keep hue (screen-print look) | `levels`, `saturation`, `contrast` |
| `comic.js` | `comic` | Flat colour bands with bold black ink outlines | `levels`, `saturation`, `outline`, `outlineThreshold` |
| `glitch.js` | `glitch` | Short-video digital glitch: RGB split, slice tearing, block corruption, VHS wobble, channel swaps, inverted bands, static, scanlines, flicker, tint. Frame-driven, seeded, bursty | see below |
| `vignette.js` | `vignette` | Darkened/tinted corners; useful behind login or title text | `strength`, `radius`, `softness`, `color` |
| `oilpaint.js` | `oilpaint` | Oil painting (Kuwahara smoothing) with bristle texture; exports `kuwahara()` | `radius`, `passes`, `saturation`, `texture`, `outline` |
| `watercolor.js` | `watercolor` | Soft washes, pigment pooling at edges, colour bleed, paper grain | `wash`, `pigment`, `bleed`, `edgeDark`, `grain`, `paper` |
| `engraving.js` | `engraving` | Copperplate engraving: line weight follows tone, cross-hatched shadows | `spacing`, `angle`, `crosshatch`, `thickness`, `contrast`, `ink`, `paper` |
| `mosaic.js` | `mosaic` | Tesserae tiles with grout; `palette: 'roman'` snaps to a Roman stone palette | `tile`, `angle`, `gap`, `jitter`, `variation`, `palette` |
| `stainedglass.js` | `stainedglass` | Voronoi panes with lead lines and glow | `cells`, `jitter`, `lead`, `saturation`, `glow` |
| `lowpoly.js` | `lowpoly` | Flat-coloured triangles on a jittered grid | `size`, `jitter`, `edge` |
| `blueprint.js` | `blueprint` | Technical drawing; `mode: 'neon'` for a glowing wireframe | `mode`, `edge`, `threshold`, `grid`, `glow`, `paper`, `line` |
| `vasepainting.js` | `vasepainting` | Greek red-figure / black-figure vase painting, optional meander border | `mode`, `subject`, `detail`, `border`, `clay`, `glaze` |
| `material.js` | `material` | Re-materials by tone: `gold`, `bronze`, `silver`, `marble`, `terracotta` (or your own ramp) | `material`, `shine`, `texture`, `relief` |
| `sharpen.js` | `sharpen` | Unsharp mask with noise threshold | `amount`, `radius`, `threshold` |
| `denoise.js` | `denoise` | Edge-preserving bilateral noise reduction | `radius`, `range`, `strength` |
| `adjust.js` | `adjust` | Levels, gamma, brightness, contrast, saturation, temperature/tint, curve, LUT; exports `curveLut()` | `blackPoint`, `whitePoint`, `gamma`, `contrast`, `saturation`, `temperature`, `curve`, `lut` |
| `finish.js` | `finish` | Rounded corners, border, soft drop shadow (keeps transparency, grows the canvas) | `radius`, `border`, `shadow`, `shadowBlur`, `shadowOffsetY` |
| `palette.js` | `recolor` | Maps tone through a brand palette; exports `dominantColors(img, k)` | `palette`, `blend`, `preserveLuma` |
| `colorMatch.js` | `colorMatch` | Colour transfer so a set of assets shares one colour family (needs `reference`) | `reference`, `strength`, `luminance` |
| `cutout.js` | `cutout` | Removes a plain/gradient backdrop, returns soft alpha; exports `matte()` | `tolerance`, `step`, `shrink`, `feather`, `keepLargest` |
| `gaussianBlur.js` | `gaussianBlur` | Gaussian blur; `radius` is the standard deviation in pixels, like CSS `blur()`. `strength` below 1 gives a soft-focus glow. Safe on transparent cutouts | `radius`, `strength` |
| `colorGrade.js` | `colorGrade` | Film grades with split toning: `tealOrange`, `goldenHour`, `moonlight`, `vintageFilm`, `bleachBypass`, `crossProcess`, `pastel`. Any setting of a style can be overridden | `style`, `strength`, `shadows`, `highlights`, `toning`, `contrast`, `saturation`, `gamma`, `fade` |
| `hueShift.js` | `hueShift` | Rotates all hues; saturation, vibrance and lightness | `hue`, `saturation`, `vibrance`, `lightness` |
| `colorPop.js` | `colorPop` | Keeps one colour, the rest goes black-and-white; guesses the subject's colour if `color` is not set | `color`, `tolerance`, `softness`, `minChroma`, `boost`, `background` |
| `solarize.js` | `solarize` | Flips tones above a threshold; `mode: 'negative'` flips all | `mode`, `threshold`, `strength` |
| `falseColor.js` | `falseColor` | Brightness as a colour scale: `thermal`, `nightVision`, `xray`, `spectrum`, or your own stops | `map`, `strength`, `autoTone` |

Every module exports `name`, `description`, `defaults`, `apply(img, options)` and a default object with the same fields,
so `import cyberpunk from './cyberpunk.js'` and `import { apply } from './cyberpunk.js'` both work.
All options are optional; every filter also accepts `seed` where it uses randomness.

**Tone normalisation.** `halftone`, `cyberpunk`, `parchment`, `posterize`, `comic`, `watercolor`, `mosaic` and `falseColor` depend on tonal range, so they call
`autoTone()` (2nd–98th percentile stretch plus a mild gamma lift) first. Dark museum photos and paintings therefore
come out readable. Turn it off with `autoTone: false` (`autoLevels: false` for halftone). `autoTone` is exported from
`utils.js` if you want to apply it before the tone-preserving filters (`sepia`, `duotone`, `blackWhite`).

## Glitch (animation-ready)

`glitch` is built to be randomised and combined into animations. Each effect has its own 0..1 amount, so effects can be
mixed freely, and `intensity` scales all of them at once. **`frame`** drives time: the same `(seed, frame)` always produces
the same picture, so an animation is repeatable and can be re-rendered or scrubbed.

| Group | Parameters |
|---|---|
| Timing | `seed`, `frame`, `hold` (frames a pattern is held, for stutter), `burstChance` (0..1 chance a window is "on"), `burstLength` (frames per window), `idle` (intensity kept between bursts) |
| Master | `intensity` (0 = untouched, up to ~2) |
| Colour split | `rgbSplit`, `rgbSplitMax`, `rgbAngle`, `rgbJitter` |
| Tearing | `slices`, `sliceCount`, `sliceShift`; `blocks`, `blockCount`, `blockSize`; `wobble`, `wobbleFreq` |
| Colour tricks | `channelSwap`, `invert`, `posterBands`, `tint`, `tintColor` |
| Finish | `noise`, `scanlines`, `scanlineGap`, `flicker` |

```js
import { frames, applyFilter } from './filters/index.js';
import { randomize } from './filters/glitch.js';

// 1) a randomised look from a seed (different seed = different glitch recipe)
const look = randomize(42, { amount: 0.7 });                  // amount 0..1 = how wild
const look2 = randomize(42, { only: ['rgbSplit', 'slices'] }); // restrict to chosen effects

// 2) animate: one image per frame; bursts of glitch with clean frames in between
for (const img of frames('glitch', src, { ...look, burstChance: 0.5 }, 90)) draw(img);

// 3) fade a glitch in and out over an animation, by changing parameters per frame
for (const img of frames('glitch', src, { seed: 7 }, 60, { perFrame: (f) => ({ intensity: Math.sin((f / 60) * Math.PI) }) })) draw(img);

// 4) combine with other filters: restyle first, glitch last (or the reverse)
const styled = applyFilter('duotone', src, { shadow: '#10002b', highlight: '#00f5d4' });
const out = applyFilter('glitch', styled, { ...look, frame: 12 });
```

`burstLevel(options)` tells you whether a given frame falls in a glitch burst, which is useful for triggering a sound
effect in sync. Open `glitch-demo.html` for a live preview with a slider per parameter and a re-roll button for random seeds.
The glitch only moves and recolours existing pixels, so it works on any asset.

## Layout and login screens

```js
import { loginLayout, smartCrop, fitCover, saliency, textSafe, ensureContrast, contrastRatio } from './filters/layout.js';

const L = loginLayout(photo, { width: 1920, height: 1080, textColor: '#ffffff' });
// L.image     — ready-to-use background: subject placed opposite the text, text-safe gradient applied
// L.box       — where to put the text ({x,y,width,height} in pixels)
// L.side      — 'left' | 'right' (text side);  L.fit — 'cover' (cropped) or 'extend' (whole picture kept)
// L.contrast  — { ratio, passes }: worst-case WCAG contrast of your text colour on the result (>= 4.5 by default)
```

- `fit: 'auto'` keeps the **whole** subject for tall photos (`extend`: the photo's own edge colours continue outward and fade
  darker) and crops wide photos (`cover`), always centred on what `saliency()` finds.
- `smartCrop(img, { aspect | width,height, subjectAt })`, `fitCover`, `fitContain`, `fitExtend`, `scale` (area-averaged downscale), `crop`.
- `textSafe(img, { side, coverage, strength, blur })` adds the gradient/blur panel; `ensureContrast(img, box, textColor, ratio)` darkens or
  lightens the panel until the target ratio is met; `contrastRatio(a, b)` is the WCAG formula.
- **Cutout:** `cutout.apply(img)` returns the subject with soft alpha (flood-fills the backdrop from the frame border, so light-to-dark
  studio gradients work). `matte(img)` returns just the alpha plane. Works best on museum/studio shots with a plain backdrop.
- **Compositing:** `compose.js` has `blend(dst, src, { x, y, mode, opacity })` (normal, multiply, screen, overlay, softlight, hardlight, add,
  darken, lighten, difference), `solid`, `gradient`, `fillBackground`, `over`, `checker`.

## Motion and timelines

All motion functions are pure: give a time `t` (0..1), get a frame. Frames can be rendered in any order and always match.

```js
import { kenBurns, createParallax, lightSweep, sparkle, dust, breathe, transition, transitions } from './filters/motion.js';
import { createTimeline } from './filters/timeline.js';

kenBurns(img, { t, width: 1280, height: 720, from: { x: .5, y: .5, zoom: 1 }, to: { x: .6, y: .4, zoom: 1.2 } });
const par = createParallax(photo, { width: 1280, height: 720, shift: 0.04 });   // subject cut out, backdrop rebuilt without it
par.render(t);                                                                  // orbit mode loops seamlessly (t 0..1)
transition(a, b, 0.5, { type: 'glitch', seed: 3, frame: 12 });                // dissolve wipe slide push iris blinds pixelate zoom displace glitch pixelsort
```

- **Loop effects** (`lightSweep`, `sparkle`, `dust`, `breathe`) return to the start frame at `t = 1`, so a sequence can repeat without a seam.
- **Timeline:** scenes with `duration`, a camera `motion` (`kenBurns` | `parallax` | `none`), `bake` filters (applied once — fast),
  per-frame `fx` (filters such as `glitch`, or loop effects), and a `transition` into the next scene (the two scenes overlap for its duration).

```js
const tl = createTimeline({ width: 1280, height: 720, fps: 30, scenes: [
  { image: bust, duration: 4, motion: { type: 'kenBurns', to: { zoom: 1.25 } }, bake: ['sepia', { name: 'vignette', options: { strength: .6 } }],
    fx: [{ type: 'lightSweep', period: 2 }], transition: { type: 'glitch', duration: 0.7 } },
  { image: vase, duration: 4, motion: { type: 'parallax' }, fx: [{ name: 'glitch', options: { seed: 9, burstChance: .4 } }] },
] });
for (const frame of tl.frames()) draw(frame);       // or tl.renderFrame(n), tl.frameCount, tl.duration
```

## Presets and recommendations

`presets.js` holds 33 named recipes (`heritage-parchment`, `premium-gold`, `craft-red-figure`, `innovation-neon`, `risk-signal`,
`brand-duotone`, ...). Run `node cli/render.mjs --list` for the full list with descriptions.

```js
import { applyPreset, recommend, listPresets } from './filters/presets.js';
applyPreset('heritage-parchment', img);
applyPreset('brand-duotone', img, { brand: { shadow: '#14213d', highlight: '#fca311' } });
applyPreset('innovation-glitch', img, { frame: 12, seed: 7 });         // animated preset
recommend(catalogRow, { limit: 3 });                                    // [{ id, score, why: [...] }] from the asset's metadata
```

`recommend()` reads the catalog columns: `culture_values`, `history_phase`, `login_screen_fit`, `scenarios`/`terrain_hazard` and the class path.
Hazard-terrain assets (swamp, mire, desert) are steered to the `risk-*` and `tech-*` presets, matching their `risk-management` /
`market-conditions` designation. Presets are suggestions, not approved brand guidance.
The colour and blur presets (`blurred-backdrop`, `soft-focus`, `cinematic`, `golden-hour`, `moonlit-night`, `vintage-film`, `color-pop`,
`thermal-camera`) carry no culture metadata, so `recommend()` never suggests them; apply them by name.

## GPU rendering (WebGL2)

`gpu.js` renders per-frame effects on the GPU so animation can run in real time: the Ken Burns window, tone (saturation, contrast,
brightness, sepia, black-and-white, duotone, vignette), light sweep, **glitch** (same options as `glitch.js`) and 10 transitions.

```js
import { createGpu, viewAt, gpuAvailable } from './filters/gpu.js';
import { randomize } from './filters/glitch.js';

const gpu = createGpu(canvas);                                    // canvas.width/height = output size
const a = gpu.createTexture(photoA), b = gpu.createTexture(photoB);
function frame(n, t) {
  gpu.render({ image: a, view: viewAt(t, { zoom: 1 }, { x: .6, zoom: 1.2 }), tone: { vignette: { strength: .5 } },
               sweep: { t: (t * 2) % 1 }, glitch: { ...randomize(7), frame: n } });
}
gpu.transition(a, b, 0.5, { type: 'glitch' });                    // also dissolve, wipe, slide, push, iris, blinds, pixelate, zoom, displace
const pixels = gpu.readPixels();                                  // {width,height,data} for export or comparison
```

Static looks (parchment, halftone, engraving, oil paint, ...) are slow per frame but fixed — **bake them once on the CPU**
(or in the worker pool) and upload with `createTexture()`. Pixel-sort transitions are CPU only. The GPU glitch uses the same seeded recipe,
so a seed gives the same look family, but it is not pixel-identical to the CPU version. Tone, Ken Burns, sweep and most transitions
match the CPU modules to within a few levels (checked by `npm run test:browser`).

## Worker pool

```js
import { createFilterPool } from './filters/workerClient.js';
const pool = createFilterPool({ size: 3 });
const out = await pool.apply('parchment', imageData, { burn: .7 });
const out2 = await pool.preset('heritage-parchment', imageData);
const lay = await pool.loginLayout(imageData, { width: 1920, height: 1080 });
pool.close();
```

Runs any CPU filter, preset, transition or login layout in module workers so the page stays responsive. Results are identical to the
main-thread output. Pass `{ transfer: true }` to move rather than copy the pixel buffer.

## Batch CLI

```bash
cd filters && npm install                     # jpeg-js and pngjs (pure JavaScript, optional)
node cli/render.mjs --list
node cli/render.mjs --where login_screen_fit=primary --recommend --login 1920x1080 --out ../out/login
node cli/render.mjs ../assets/greek/05_archaic/vases --preset craft-black-figure --format jpg --out ../out/vases
node cli/render.mjs some.jpg --preset innovation-glitch --frames 48 --seed 7 --out ../out/glitch
```

Inputs are files, folders, or catalog rows selected with `--where key=value` (repeatable). Every output gets a `.credit.txt` with the source,
author, licence and whether attribution or share-alike is required, plus a line in `manifest.jsonl` (preset, size, layout box, contrast).
`--help` lists all options.

## Use in the browser

```html
<canvas id="c"></canvas>
<script type="module">
  import { loadImageData, applyFilter, drawToCanvas } from './filters/index.js';

  const img = await loadImageData('assets/greek/08_roman_greece/sculpture/met_248475_Marble_head_of_Epikouros.jpg', 1280);
  drawToCanvas(document.getElementById('c'), applyFilter('parchment', img, { burn: 0.7 }));
</script>
```

`loadImageData(urlOrElement, maxSide)` downsizes large photos before filtering (the filters are CPU-bound; around
100–150 ms for a 640 px image, and cost grows with pixel count). Serve over http — browsers block module imports from `file://`.

Chain filters by passing an array: `applyFilter(['sepia', { name: 'vignette', options: { strength: 0.8 } }], img)`.

`applyToCanvas(canvas, name, options)` filters a canvas in place. `listFilters()` returns
`[{ name, description, defaults }]`, handy for building a picker UI.

## Use in Node

Node has no image decoder built in, so decode to raw RGBA first (for example with `sharp` or `@napi-rs/canvas`):

```js
import sharp from 'sharp';
import { applyFilter } from './filters/index.js';

const { data, info } = await sharp('in.jpg').ensureAlpha().raw().toBuffer({ resolveWithObject: true });
const out = applyFilter('halftone', { width: info.width, height: info.height, data: new Uint8ClampedArray(data) }, { mode: 'cmyk' });
await sharp(Buffer.from(out.data), { raw: { width: out.width, height: out.height, channels: 4 } }).png().toFile('out.png');
```

## Demos and tests

Serve the repository root (`python3 -m http.server 8765`) and open, under `/filters/`:

| Page | Shows |
|---|---|
| `demo.html?img=../assets/...jpg[&only=a,b]` | every filter on one image |
| `glitch-demo.html` | live glitch with a slider per parameter and random seeds |
| `layout-demo.html?img=a.jpg\|b.jpg` | cutout, login layouts with sample text and contrast result, crops |
| `motion-demo.html?img=a.jpg\|b.jpg\|c.jpg` | Ken Burns, parallax, loop effects, every transition, a 3-scene timeline |
| `gpu-demo.html?img=a.jpg\|b.jpg` | GPU vs CPU side by side, timings, worker pool |

Tests: `npm test` (Node: every filter, then layout/cutout/motion/timeline/presets) and `npm run test:browser` (headless Chromium via Playwright:
GPU-vs-CPU parity, GPU glitch determinism, worker-vs-main-thread equality). The browser test needs WebGL2; in headless Linux it runs on a
software renderer, so its timings only show relative cost — a real GPU is far faster.

## Suggested pairings with the culture metadata

These are suggestions, not rules; `CULTURE_USAGE.md` and `assets/culture_tags.jsonl` describe where each asset fits, and
`recommend()` automates the lookup.

| Use | Presets worth trying |
|---|---|
| Login screen with a Greek portrait (`login_screen_fit = primary`) | `login-hero`, `heritage-parchment`, `premium-gold`, `classic-marble`, `brand-duotone` — then `loginLayout()` for the text zone |
| Heritage / history / "our story" slides | `heritage-parchment`, `founding-sepia`, `legacy-mosaic`, `bronze-heritage` |
| Learning, ethics and dialogue | `wisdom-engraving`, `sketch-notebook`, `classic-marble` |
| Craftsmanship and quality (vases) | `craft-red-figure`, `craft-black-figure`, `premium-gold` |
| Innovation, transformation | `innovation-neon`, `innovation-glitch` (animated), `low-poly-future`, `pop-comic` |
| Nature, sustainability, growth | `watercolor-soft`, `oil-classic`, `values-stained-glass` |
| Risk-management and market-condition scenes (hazard terrain) | `risk-signal`, `tech-blueprint`, `tech-neon-wireframe` |
| Print-style handouts | `print-newsprint`, `print-cmyk` |

## Licence

The code in this folder is CC0-1.0 (`jpeg-js` and `pngjs`, used only by the optional CLI, have their own licences). The images in `assets/` keep their own licences (see `assets/ATTRIBUTION.md`);
a filtered copy of a CC BY or CC BY-SA image is still a derivative and still needs attribution.
