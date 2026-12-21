# filters — image filters for the asset library

Dependency-free ES modules (no build step, no packages). They run in the browser (canvas) and in Node 18+.
Each filter takes an image and returns a **new** image; the input is never modified. Output is deterministic
for a given `seed`, so a login-screen animation renders the same on every load.

An "image" is `{ width, height, data }` where `data` is a `Uint8ClampedArray` of RGBA bytes — the same shape as
the browser's `ImageData`, so canvas pixels can be passed straight in.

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
| `vignette.js` | `vignette` | Darkened/tinted corners; useful behind login or title text | `strength`, `radius`, `softness`, `color` |

Every module exports `name`, `description`, `defaults`, `apply(img, options)` and a default object with the same fields,
so `import cyberpunk from './cyberpunk.js'` and `import { apply } from './cyberpunk.js'` both work.
All options are optional; every filter also accepts `seed` where it uses randomness.

**Tone normalisation.** `halftone`, `cyberpunk`, `parchment`, `posterize` and `comic` depend on tonal range, so they call
`autoTone()` (2nd–98th percentile stretch plus a mild gamma lift) first. Dark museum photos and paintings therefore
come out readable. Turn it off with `autoTone: false` (`autoLevels: false` for halftone). `autoTone` is exported from
`utils.js` if you want to apply it before the tone-preserving filters (`sepia`, `duotone`, `blackWhite`).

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

## Demo and tests

- `demo.html` renders every filter on one image. From the repository root run `python3 -m http.server 8765`, then open
  `http://localhost:8765/filters/demo.html?img=../assets/greek/09_reception/paintings/met_436105_The_Death_of_Socrates.jpg`.
- `npm test` (inside `filters/`) or `node filters/test/smoke.mjs` runs every filter on a synthetic image and checks
  output size, determinism, that the input is untouched, and that the output isn't flat.

## Suggested pairings with the culture metadata

These are suggestions, not rules; `CULTURE_USAGE.md` and `assets/culture_tags.jsonl` describe where each asset fits.

| Use | Filters worth trying |
|---|---|
| Login screen with a Greek portrait (`login_screen_fit = primary`) | `vignette`, `duotone` (brand colours), `parchment`, `sepia` |
| Heritage / history / "our story" slides | `parchment`, `sepia`, `halftone` |
| Innovation or future-facing slides | `cyberpunk`, `duotone`, `comic` |
| Learning and craft themes | `sketch`, `halftone` |
| Print-style handouts | `blackWhite`, `halftone` (`cmyk`) |

## Licence

The code in this folder is CC0-1.0. The images in `assets/` keep their own licences (see `assets/ATTRIBUTION.md`);
a filtered copy of a CC BY or CC BY-SA image is still a derivative and still needs attribution.
