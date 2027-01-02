# Scientific charts

Draws publication-style figures from your own data: 31 chart types, based on the 100 published figures reviewed in
[SCIENCE_FIGURES.md](../SCIENCE_FIGURES.md). The result is either editable SVG or a normal toolkit image, so any filter or preset works on top.
No packages are needed. The same data always gives the same picture, in the browser and in Node.

![21 of the charts, drawn with simulated data](charts/gallery.png)

All data in the picture is simulated.

## Three ways to draw

**In the browser.** Serve the repository root (`python3 -m http.server 8765`) and open `/filters/chart-demo.html`. Pick a chart, paste JSON or CSV,
change the options, and save SVG or a 300 dpi PNG. Hovering over a mark shows its value.

**From the command line.**

```bash
node filters/cli/render.mjs --list-charts
node filters/cli/render.mjs --chart raincloud --sample --format svg --out out/charts
node filters/cli/render.mjs --chart raincloud --data results.csv --encode '{"group":"arm","value":"score"}' --opts '{"yLabel":"Score"}' --format svg
node filters/cli/render.mjs --chart figure.json --dpi 600
node filters/cli/render.mjs --chart volcano --sample --filter blueprint
```

SVG needs nothing installed. PNG and JPEG need `npm install` in `filters/` once.

**From code.**

```js
import { drawChart, drawPanels, fromTable, parseCSV } from './filters/charts/index.js';

const chart = drawChart('raincloud', {
  groups: [{ name: 'Control', values: control }, { name: 'Treated', values: treated }],
}, { title: 'Treated plants grew taller', yLabel: 'Height (cm)', size: 'single' });

chart.toSVG();                // editable vector file
chart.toImage({ dpi: 300 });  // { width, height, data } for any filter
chart.warnings;               // design problems found while drawing
```

`samples` in the same module holds a working data set for every chart. Copy its structure for your own data:
`JSON.stringify(samples.sankey.data, null, 1)`.

## Choose a chart

| Question | Chart | Studied example |
|---|---|---|
| Do a few groups differ, and what does every value look like? | `raincloud` | [Adhesion grades](../SCIENCE_FIGURES.md#pmc11198761) |
| How does a distribution shift across ordered groups? | `ridgeline` | [Mismatch counts](../SCIENCE_FIGURES.md#pmc10924453) |
| What share of values lies below a point? | `ecdf` | [Change points under noise](../SCIENCE_FIGURES.md#pmc10795988) |
| How does one measure change with another? | `scatter` (fits, margins, bubbles, embeddings) | [Scatter with margins](../SCIENCE_FIGURES.md#pmc6456226) |
| What changed over time or dose? | `line`, `stackedArea` | [Labels at the line ends](../SCIENCE_FIGURES.md#pmc6981147) |
| Does one pattern repeat in many cases? | `smallMultiples` | [25 eruptions](../SCIENCE_FIGURES.md#pmc10550830) |
| When did events happen in each trial? | `eventRaster` | [Raster with rate](../SCIENCE_FIGURES.md#pmc7029944) |
| How do amounts compare across categories? | `bars` | [Composite bars](../SCIENCE_FIGURES.md#pmc10937930) |
| How large is each effect, and how certain? | `forest` | [Three outcomes](../SCIENCE_FIGURES.md#pmc10550956) |
| Are small studies missing? | `funnel` | [Filled-in studies](../SCIENCE_FIGURES.md#pmc7029938) |
| How long until an event? | `survival` (`incidence: true` for rare events) | [Survival curves](../SCIENCE_FIGURES.md#pmc5935683) |
| How did each individual respond? | `waterfall`, `swimmer` | [Tumour size](../SCIENCE_FIGURES.md#pmc10924203), [time on treatment](../SCIENCE_FIGURES.md#pmc10762051) |
| Where along a protein or gene do changes fall? | `lollipop` | [Two-sided lollipop](../SCIENCE_FIGURES.md#pmc9762605) |
| Which pairs stand out in a grid? | `heatmap`, `dotMatrix` | [Clustered heatmap](../SCIENCE_FIGURES.md#pmc9307755), [dot matrix](../SCIENCE_FIGURES.md#pmc8691832) |
| How do more than three sets overlap? | `upset` | [Gene overlaps](../SCIENCE_FIGURES.md#pmc10166500) |
| Where does everything go? | `sankey`, `chord` | [Lost reads](../SCIENCE_FIGURES.md#pmc6196402), [links between places](../SCIENCE_FIGURES.md#pmc10547704) |
| What is a whole made of, level by level? | `sunburst` | [Sunburst](../SCIENCE_FIGURES.md#pmc8870572) |
| What is descended from, or connected to, what? | `tree` (`layout: 'circular'`), `network` | [Tree with table](../SCIENCE_FIGURES.md#pmc10588774), [circular tree](../SCIENCE_FIGURES.md#pmc8612932) |
| Which directions dominate? | `rose` | [Wind rose](../SCIENCE_FIGURES.md#pmc6170549) |
| What is the profile of each item? | `radar` | [Radar grid](../SCIENCE_FIGURES.md#pmc9762576) |
| Which few of a million tests matter? | `manhattan`, `volcano` | [Genome scan](../SCIENCE_FIGURES.md#pmc10570309), [volcano](../SCIENCE_FIGURES.md#pmc6639074) |
| How does a quantity vary over a plane? | `field` (contours, spectrogram) | [Field with contours](../SCIENCE_FIGURES.md#pmc11166980) |
| Which state holds under which conditions? | `phase` | [Phase diagram](../SCIENCE_FIGURES.md#pmc6889157) |
| Where does it happen? | `map` (values, points, flows) | [Choropleth with points](../SCIENCE_FIGURES.md#pmc7648009) |
| What was done, and how many cases remained? | `flowchart` | [Inclusion flowchart](../SCIENCE_FIGURES.md#pmc10030018) |

The comment above each function in `charts/*.js` lists its data format and its own options.

## Options every chart takes

| Option | Values |
|---|---|
| `title`, `subtitle`, `note` | Text. Long lines wrap |
| `xLabel`, `yLabel` | Text with simple markup: `m s^{-1}`, `log_{2}`, `*P*` for italics, `\*` for a plain star |
| `size` | `double` (183 mm, default), `single` (89 mm), `slide`; or set `width`, `height` and `font` |
| `theme` | `light`, `dark`, `grey` |
| `palette` | Your own list of up to eight colours. The default set is checked for colour-blind readers; check yours before you publish |

`toSVG({ outlines: true })` turns text into shapes, so the file looks the same without the font. `toSVG({ physical: true })` sets the size in millimetres.

## Your own table

CSV needs a header row and one observation per line. If the columns are already called `group`, `value`, `x`, `y` and so on, nothing else is needed.
Otherwise name them with `--encode`. Rows with missing values are left out, and the command line says how many.

| Chart | Columns (optional in brackets) |
|---|---|
| `raincloud`, `ridgeline`, `ecdf` | value (group) |
| `scatter`, `line` | x, y (group; scatter: size, label; line: lo, hi) |
| `survival` | time, event (group) |
| `forest` | label, est, lo, hi (group, p, weight) |
| `waterfall` | value (id, group) |
| `heatmap` | row, col, value |
| `bars` | category, value (group, error) |
| `volcano`, `manhattan` | x, p (name); chr, pos, p (label) |
| `map` | place, value. Use the country name or ISO numeric code |

The other charts take JSON.

## Several panels

`figure.json` for the command line, or the same content passed to `drawPanels(panels, options)`:

```json
{
  "panels": [
    { "type": "line", "data": "growth.csv", "options": { "yLabel": "Height (cm)" } },
    { "type": "raincloud", "data": "yield.csv", "encode": { "group": "plot", "value": "kg" } },
    { "type": "forest", "data": "effects.json", "span": 2 }
  ],
  "options": { "cols": 2, "height": 760 }
}
```

Panels are lettered a, b, c. Paths are relative to the JSON file.

## What the studied figures changed

These defaults come from the strengths and weaknesses found in the review:

- **Density curves stop at the data.** They do not show values that nobody observed, and fewer than 15 values gives a warning.
- **Ratios use a log axis**, so halving and doubling look equally large. `forest` refuses ratios at or below zero.
- **Two-direction colour scales need a midpoint.** Without one, you get a one-direction scale or a warning.
- **Names sit on the lines, regions and clusters** where there is room, instead of in a distant key.
- **Background points are grey.** Colour goes to what the reader should see.
- **Numbers sit beside the marks** in forest plots, and the people still at risk under survival curves.
- **Missing cells are hatched**, never coloured like a zero.
- **Small multiples share one scale.** Radar profiles each get their own panel, because overlaid outlines hide each other.
- **No second y-axis.** Use two panels.

Read `warnings` before you publish. The checks cover design, not statistics: the toolkit draws the P values and pooled effects you give it and does not test
anything. It does calculate medians, quartiles, density curves, straight-line fits with 95% bands, Kaplan-Meier curves, clustering and, in `funnel`, a fixed-effect mean if you give none.

## The same look on a photo

The `figure` filter redraws any picture as ridgelines, filled contours, heatmap cells or a dot matrix:
`applyFilter('figure', img, { mode: 'contour', scale: 'magma' })`. It is a visual style, so do not present the result as data.

## Limits

- **20 of the 100 figures are not covered.** They depend on photographs, species drawings, 3D surfaces, treemaps or gene-order ribbons.
- **Letters:** Latin, Greek and common symbols. Chinese, Japanese, Korean, Arabic and other scripts are blank in PNG and JPEG. They do show in SVG, using a font on the reader's computer, so check the layout there.
- **Maps** use Natural Earth outlines at 1:110 million. Small countries and islands are missing, and disputed borders follow Natural Earth. Pass your own GeoJSON as `features` for regions.
- **Large data:** SVG keeps one shape per point. Above roughly 20,000 points, use PNG.

## Licences

The code is CC0-1.0. Letter shapes come from the Inter typeface (SIL Open Font License 1.1, `charts/FONT_LICENSE.txt`). Country outlines come from Natural Earth (public domain).
`tools/charts_assets.py` rebuilds both files. Charts that you draw are yours; if you copy a published figure's data or artwork, that article's licence still applies.
