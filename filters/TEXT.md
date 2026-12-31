# text — artistic typography

Give it a UTF-8 string; it draws it with a typeface and a style, and returns the same
`{ width, height, data }` RGBA image the filters work on. So lettering can be filtered, and put on top of
filtered pictures.

**[See every style in the gallery](TEXT-GALLERY.md).** Try it live: serve the repository root and open
`/filters/text-demo.html`.

```bash
cd filters && npm install      # jpeg-js and pngjs, for the command line only
node cli/text.mjs "Golden Hour" --style neon --out ../out/neon.png
node cli/text.mjs "山高水長" --style ink --vertical --on ../assets/art/chinese-painting/<file>.jpg --position top-right --out ../out/poem.jpg
node cli/text.mjs --list-styles
```

## In code

```js
import { renderText, drawText, prepareFonts } from './filters/text/index.js';

const font = await prepareFonts('Open Late', { style: 'neon' });          // loads what the text needs
const sign = renderText('Open Late', { style: 'neon', font });            // canvas sized to the text
const card = renderText('Open Late', { style: 'neon', font, width: 1200, height: 630 });   // type sized to the canvas
const photoWithTitle = drawText(photo, 'Open Late', { style: 'neon', font, position: 'top' });
```

Fonts load asynchronously (`prepareFonts`, `loadBundledFont`, `loadFont`); drawing is synchronous.
Input may be a string or UTF-8 bytes. Invalid UTF-8 and lone surrogates are errors, not silently replaced.

### Together with the image filters

```js
applyFilter(['duskFlare', { text: 'Golden Hour', options: { style: 'neon', position: 'top' } }], photo);  // filter, then letter
applyFilter([{ text: 'DRAFT' }, 'halftone'], photo);                                                      // the filter affects the letters too
filterLayer(renderText('PRINT', { size: 200, background: 'transparent' }), 'sketch');                     // filter the lettering, keep it transparent
```

`applyFilter`, `filterLayer`, `renderText` and `drawText` are all exported from `filters/index.js`.
The batch CLI letters its outputs with `--text`, `--text-style`, `--text-font`, `--text-position` and
`--text-under` (letter before filtering).

## Styles

| Style | Look |
|---|---|
| `plain` | Flat single-colour lettering, the clean base for overlays. |
| `gradient` | A smooth colour gradient running down the letters. |
| `outline` | Filled letters ringed by two concentric outlines. |
| `shadow` | Flat long shadow cast at 45 degrees, in the manner of modern poster icons. |
| `extrude` | Solid three-dimensional block letters with shaded sides, from shop signs and circus bills. |
| `neon` | Glowing neon tubing around each letter, on a night-time wall. |
| `gold` | Bevelled gold leaf lettering with glints and a soft cast shadow. |
| `chrome` | Eighties chrome: a mirrored horizon across the letters, a neon rim and star glints. |
| `letterpress` | Ink pressed into thick cotton paper, with uneven coverage and a shallow debossed edge. |
| `ink` | Chinese brush and ink: ragged edges, dry-brush streaks, bleed into the paper and a few spatters. |
| `seal` | A carved seal stamp in cinnabar red, the characters cut out of the block and the impression worn. |
| `chalk` | Chalk on a blackboard: grainy strokes, a sketched outline and drifting dust. |
| `spray` | Street spray paint through a stencil: soft edges, overspray speckle and running drips. |
| `riso` | Two-ink risograph print: pink and blue plates out of register, with a speckled soy-ink texture. |
| `glitch` | Broken video signal: split colour channels, torn horizontal slices and scan lines. |
| `pop` | Comic-book sound-effect lettering: halftone dots, a heavy black keyline and a solid offset. |
| `papercut` | Layered red paper-cut lettering on cream card, each layer casting a small shadow. |
| `window` | Letters as windows onto a picture, with a white keyline and a soft shadow. |

`color` sets the main colour and `colors` replaces the style's colours in order. `window` needs `picture`.

## Typefaces

Any TrueType, OpenType (CFF) or `.ttc` file works: `loadFont(bytes)` then `font: thatFont`, or `--font path.ttf`.
WOFF and WOFF2 are compressed and not read. These are bundled:

| Id | Typeface |
|---|---|
| `playfair-black` | high-contrast editorial serif, black |
| `playfair-bold` | high-contrast editorial serif, bold |
| `playfair-italic` | editorial serif italic |
| `abril` | heavy nineteenth-century poster serif |
| `bebas` | tall condensed capitals |
| `cinzel` | Roman inscriptional capitals |
| `cinzel-black` | Roman inscriptional capitals, black |
| `blackletter` | German blackletter |
| `pacifico` | 1950s brush script |
| `monoton` | multi-line neon display capitals |
| `pixel` | arcade pixel font |
| `ma-shan` | Chinese brush calligraphy (mainly simplified characters) |
| `yuji-boku` | heavy Japanese brush; kana and most traditional characters |
| `iansui` | Chinese handwriting with full traditional coverage |
| `kuaile` | playful rounded Chinese display (simplified characters) |
| `noto-tc-black` | heavy Chinese Ming serif, traditional and simplified |

Characters the chosen face lacks come from a fallback face. A style with a Chinese brush switches to another
brush for the whole text rather than mixing two. A character no font has is drawn as a box and listed in
`info.missing` (`missing: 'skip'` or `'error'` to change that).

## Layout

| Option | Effect |
|---|---|
| `width`, `height` | the canvas; the type is sized to fit unless `size` is given |
| `maxWidth`, `wrap` | where lines break; wrapped lines are evened out (`balance: false` to fill greedily) |
| `writing: 'vertical'` | columns, top to bottom and right to left, with turned brackets and sideways Latin |
| `shape` | `'circle'`, `'diamond'`, `'triangle'`, the opaque part of a picture, or `(u0, u1) => [left, right]` |
| `curve` | degrees of arc (negative bends the other way) |
| `wave`, `jitter` | numbers, about 0 to 1 |
| `align`, `valign`, `lineAlign`, `padding`, `letterSpacing` (em), `lineHeight` (× size) | placement and spacing |
| `ligatures`, `features` | OpenType substitutions, e.g. `features: ['smcp']` if the font has them |

`drawText` adds `position` (`center`, `top`, `bottom-left`, ...), `box`, `boxWidth`, `boxHeight`, `margin`,
`mode` (blend), `opacity`, and `color: 'auto'` (black or white to suit what is underneath).

`info` on the result reports the type size, line count, ink bounds, missing characters and whether the text
overflowed its shape.

## How it works, and where Pretext comes in

- **Line breaking** is done by [Pretext](https://github.com/chenglou/pretext) (MIT, vendored in
  `vendor/pretext/`): language-aware break points, Chinese and Japanese punctuation rules, soft hyphens, and the
  line-by-line widths that shaped text needs.
- Pretext measures through a canvas and does not draw. `text/breaking.js` answers its measuring calls with widths
  from our own font reader, so lines are broken on exactly the widths that get drawn, in Node too. Pretext would
  also follow the quirks of whichever browser it runs in and the page's language; both are pinned (to Chromium's
  rules and no language), so a string wraps the same everywhere. The page's `OffscreenCanvas` and `navigator` are
  swapped for the duration of the call and put back.
- **Everything else is this library's code:** reading fonts, kerning and ligatures, vertical writing, turning
  outlines into pixels, and the styles. No canvas is used to draw. Node and Chromium give identical pixels;
  Firefox and Safari have not been run.

## Limits

- **Scripts that need shaping are refused** with an error: Arabic, Hebrew, the Indic scripts, Thai and others.
  Pretext can break their lines, but drawing them letter by letter would give wrong text.
- No colour emoji or colour fonts, and no variable-font axes (the default instance is drawn).
- Each call to `renderText` works on the CPU; large canvases with blurred styles take seconds.

## Licences

The code is CC0-1.0. **The bundled fonts are not:** each is under the SIL Open Font License 1.1, with its
`OFL.txt` beside it in `fonts/`. Images of text made with them are free to use; if you redistribute the font
files, keep the licence with them. Pretext is MIT (`vendor/pretext/LICENSE`).
