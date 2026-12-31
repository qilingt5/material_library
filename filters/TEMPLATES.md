# Constructivist poster templates

A reusable form of one poster look: raw paper, black, bright pink and silver grey, geometric cuts, a sticker outline, and grain with line or dot screens. Give it any picture and it returns posters that clearly belong together and are clearly not the same poster.

**[See every template and four sample sets in the gallery](TEMPLATES-GALLERY.md).**

## Make a set

```bash
cd filters && npm install
```

```bash
node cli/poster-set.mjs logo.png --count 8 --sheet --out ../out/posters
```

| You want | Add |
|---|---|
| Another set for the same subject | run it again (it continues where it stopped), or `--seed 2` |
| The same posters for many subjects | a folder as input and `--template g02-c05-t01-p04,g08-c03` |
| One family only | `--family geometry` (or `composition`, `texture`, `palette`) |
| One thing held, the rest varied | `--fix p01` |
| Another format | `--size 1200x1500` |
| The same files again, verified | `--replay ../out/posters/session.json` |

Inputs are jpg and png. A png with a transparent background gives the cleanest outline. `--list` shows all templates, `--help` all options.

## How a recipe works

Four independent axes, one value from each. `g01-c01-t01-p01` is the baseline: the layout of the `constructivism` filter in the site colours, with a sticker outline.

| Axis | Values | Changes |
|---|---|---|
| **Geometry** `g01` to `g12` | classic, wedge, target, rays, half-sheet, ladder, chevrons, twin-discs, dot-field, cross, arcs, corner-blocks | discs, beams, stripes and other shapes around the subject |
| **Composition** `c01` to `c10` | diagonal, counter, steep, level, close-up, small-high, off-left, sliced, double-slice, bare | angle (-60 to +50 degrees), placing, size, slices, geometry on or off |
| **Texture** `t01` to `t06` | line, bold-line, dots, dry-press, cross-line, stencil | screen type, spacing and direction, ink wear, grain |
| **Palette** `p01` to `p06` | paper, black-lead, pink-ground, black-ground, silver-ground, pink-subject | which of the four site colours does which job |

That makes 3,924 different recipes. Names work as well as ids, and anything left out keeps the baseline value: `wedge-black-ground` means `g02-c01-t01-p04`.

**About seeds.** A new seed only moves paper grain and ink wear. Measured on three subjects, it changes a poster by 0.6 to 2.3 (mean colour difference), while another layout or palette changes it by 14 to 39. So a seed gives a second print of the same poster, not a second poster, and sets are built from recipes instead.

## The palette rule

Every template from `p01` to `p06` uses only `#FF4674`, `#141414`, `#949494` and silver-grey paper between `#e5e5e5` and `#ececec`. Variety comes from swapping their jobs. Paper grain and worn ink make small mixes of these colours, nothing else.

Three palettes are outside that rule: `x01` revolution-red, `x02` cobalt, `x03` signal-yellow. They are refused, and never picked for a set, unless you pass `--allow-off-palette` (`allowOffPalette: true` in code).

## Subject types

The picture's kind is detected and sets how it is prepared. Force it with `--as`.

| Type | For | What happens |
|---|---|---|
| `flat` | logos, icons, two-colour drawings | close colours pulled apart; one-colour marks print solid |
| `illustration` | drawings and paintings with a clear outline | full line drawing, slight smoothing |
| `photo` | one subject on a plain backdrop | cut out, exposure normalised on the subject alone |
| `scene` | busy pictures with no separable subject | cut into a slab, disc or block; finer screen; lighter away from the focus |

Pictures are never mirrored, so lettering stays readable. Slicing templates (`c08`, `c09`, `c10`) do cut through the subject: for a logo that must stay whole, use `--fix c01` or name the recipes.

## Checks

Each poster of an automatic set must pass all of these. One that fails is replaced by the next recipe, and the reason is printed. Recipes you name yourself are always made, and marked `CHECK` if something is wrong.

| Check | Limit |
|---|---|
| Stray colours (not a mix of the palette) | at most 0.4 % of the picture |
| Pink, black and grey all present | at least 3 %, 4 %, 5 % |
| Largest empty area of bare paper | at most 40 % |
| Subject size | at least 6 % of the sheet |
| Subject still recognisable (its light and dark follow the source) | correlation 0.6 or more |
| Different from every earlier poster of this subject | colour difference 9 or more; 3 with surface included when only texture varies |

The checks measure pixels. They cannot tell whether a slice through a face is a good idea, so look at the sheet before publishing.

## Names and repeats

```
typewriter-339b56__g02-c05-t01-p04-s52__1200x1500.png
subject    picture  recipe               size
```

The picture id comes from the pixels, so the same picture under two names is recognised. `session.json` in the output folder lists every poster with its recipe, measurements and a small signature. With it, a later run never repeats a recipe for a subject and refuses look-alikes. Each output also gets a `.credit.txt`.

## In code

```js
import { analyzeSubject, renderTemplate, planSet } from './templates/constructivist.js';
import { renderSet, createSession, inspect } from './templates/check.js';

const session = createSession(saved);                                  // saved = earlier session JSON, or nothing
for (const r of renderSet(img, { count: 8, seed: 1, session, width: 1200, height: 1500 })) {
  if (r.rejected) continue;                                            // r.why
  use(r.image, r.id);
}
renderTemplate(img, 'g02-c05', { options: { angle: 25, outline: 0.02 }, place: { scale: 0.7 } });   // fine control
```

The modules run in browsers and Node without packages. Measured with the command line tool: about 4.5 seconds per 1200 x 1500 poster, checks and png included. In a page, run it in a worker.

## Add a template

Templates are data in [`templates/constructivist.js`](templates/constructivist.js). A geometry is a list of shapes (types and units are explained in [`shapes.js`](shapes.js)):

```js
g13: { name: 'my-layout', label: 'What it shows', shapes: [
  { type: 'disc', x: 0.2, y: -0.1, r: 0.35, ink: 'red' },
  { type: 'beam', at: 0.4, width: 0.06, ink: 'ink', layer: 'front' } ] },
```

`ink` is a job, not a colour (`red` lead, `second`, `ink`, `paper`), so a new layout works in every palette. Then run `npm test`, which puts each template through the checks, and `npm run templates` to rebuild the gallery. If a change alters existing pictures, raise `VERSION`.

The plain [`constructivism`](movements/constructivism.js) filter takes the same settings as options. Its defaults are unchanged and give the same pixels as before.
