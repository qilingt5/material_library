# filters — image toolkit for the asset library

106 filters from cave painting to pixel sorting, plus layout, motion, presets, a WebGL2 renderer, a worker pool and a batch CLI for restyling and animating the library's images.

**[See every filter in the gallery](GALLERY.md).**

**Also here: [artistic typography](TEXT.md)** — render any UTF-8 string with custom typefaces and 18 styles,
alone or on a filtered picture ([text gallery](TEXT-GALLERY.md)).

ES modules with no build step and no packages to install (the text renderer includes one small vendored library). They run in the browser (canvas) and in Node 18+.
Each filter takes an image and returns a **new** image; the input is never modified. Output is deterministic
for a given `seed`, so a login-screen animation renders the same on every load.

An "image" is `{ width, height, data }` where `data` is a `Uint8ClampedArray` of RGBA bytes — the same shape as
the browser's `ImageData`, so canvas pixels can be passed straight in.

## What is here

| Area | Files | What it gives you |
|---|---|---|
| **Looks** (image → image) | 106 filters: 28 core modules here, 78 art-movement modules in `movements/`, `index.js` registry | 98 looks from prehistory to generative art, and 8 tools such as `sharpen`, `adjust` and `cutout` (tables below) |
| **Text** | `text/`, `fonts/`, `cli/text.mjs` | a UTF-8 string drawn with custom typefaces in 18 styles; vertical and shaped text; on its own or over pictures ([guide](TEXT.md)) |
| **Catalog** | `catalog.js` | group, movement, period and approximate year of every filter, for pickers and timelines |
| **Layout** | `layout.js`, `cutout.js`, `compose.js` | smart crop, subject cutout, text-safe zones with a contrast guarantee, one-call login layout, blend modes |
| **Motion** | `motion.js`, `timeline.js` | Ken Burns, single-photo parallax, looping effects, 11 transitions, a scene sequencer |
| **Presets** | `presets.js` | 25 named recipes tied to the catalog's culture values, plus `recommend()` per asset |
| **Speed** | `gpu.js`, `worker.js`, `workerClient.js` | WebGL2 renderer for real-time frames; worker pool for the heavy CPU looks |
| **Templates** | `templates/`, `shapes.js`, `cli/poster-set.mjs` | one poster style as a family of 34 parts on four axes: repeatable sets for any subject, with checks and repeat prevention ([guide](TEMPLATES.md), [gallery](TEMPLATES-GALLERY.md)) |
| **Batch** | `cli/render.mjs` | render assets by folder or catalog query, with an attribution file next to every output |

## Core filters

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

Every module exports `name`, `description`, `defaults`, `apply(img, options)` and a default object with the same fields,
so `import cyberpunk from './cyberpunk.js'` and `import { apply } from './cyberpunk.js'` both work.
All options are optional; every filter also accepts `seed` where it uses randomness.

**Tone normalisation.** `halftone`, `cyberpunk`, `parchment`, `posterize`, `comic`, `watercolor` and `mosaic` depend on tonal range, so they call
`autoTone()` (2nd–98th percentile stretch plus a mild gamma lift) first. Dark museum photos and paintings therefore
come out readable. Turn it off with `autoTone: false` (`autoLevels: false` for halftone). `autoTone` is exported from
`utils.js` if you want to apply it before the tone-preserving filters (`sepia`, `duotone`, `blackWhite`).

## Art-movement filters

These 78 filters live in `movements/`, one module each, and work exactly like the core ones: `applyFilter('cubism', img, { facets: 200 })`.
They share the drawing and painting tools in `artkit.js` (strokes, contours, flow fields, flat shapes, patterns, relief lighting).

- **Any source works.** They set their own tonal range, so dark museum photos and black-and-white sources do not need preparing. Transparent areas are placed on white and the result is always opaque.
- **Sizes follow the picture.** Stroke, tile and line widths scale with the short side, so a preview and a large render look alike. Below about 400 px fine patterns start to merge.
- **Backdrops.** Looks that replace the setting (gold ground, sunburst, bare wall, desert) find a plain or softly blurred backdrop by themselves. On busy scenes without one they keep the whole picture.
- **Amounts are strengths.** 0 switches a feature off and higher values exaggerate it. Unknown modes and materials throw an error that lists the valid ones.
- **They are interpretations.** Each look is inspired by a movement or technique and does not copy particular works. Motifs from living traditions (kente, batik, Andean weaving, girih and others) are simplified and carry none of their specific meanings, so describe results as "inspired by".

### Ancient and prehistoric

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `cavePainting` | Palaeolithic cave painting, c. 36,000 to 10,000 BCE | Ochre and manganese pigment blown and rubbed onto an uneven limestone wall, with smudged charcoal contours. The wall stays bare around the subject. | `pigment` 1, `contour` 1, `relief` 1, `spray` 0.6 |
| `cuneiform` | Mesopotamian clay tablets, c. 3200 BCE to 100 CE | The picture written in rows of wedge marks pressed into damp clay. Darker areas get bigger, deeper wedges; wedges turn with the form. | `rows` 54, `depth` 1, `rules` true, `clay` '#b98d62' |
| `egyptianRelief` | Egyptian painted relief, c. 2600 to 30 BCE | Flat zones of Egyptian blue, malachite, ochre and gypsum white cut into sandstone with sunk contours, framed by the coloured block border of temple walls. Paint is worn. | `wear` 0.45, `relief` 1, `simplify` 1, `border` true |
| `basRelief` | Assyrian and Achaemenid low relief, 9th to 5th century BCE | Form becomes real depth under raking light. material: limestone, alabaster, basalt, or board-marked concrete for a Brutalist wall. | `material` 'limestone', `depth` 1, `angle` 225, `chips` 0.5 |
| `fresco` | Wall painting in fresco, Bronze Age to Renaissance | Earth and mineral pigments soaked into the wall, chalky highlights, hairline cracks and patches where the painted layer has fallen away. | `fade` 0.4, `damage` 0.4, `cracks` 0.6, `relief` 1, `plaster` '#e6dac2' |

Also in this group, from the table above: `vasepainting`, `material`, `mosaic`.

### Medieval

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `byzantineIcon` | Byzantine icon painting, 6th to 15th century | Burnished gold-leaf ground with a tooled halo around the subject, egg-tempera modelling built from dark olive up to light, fine dark contours, and gold striations (chrysography) on the highlights. | `halo` true, `striations` 0.6, `craquelure` 0.4, `frame` true |
| `celticInterlace` | Insular illumination, 7th to 9th century | The picture woven from over-and-under knotwork ribbons. Ribbon width and colour follow the image; broken crossings turn the plait into knots. | `cells` 34, `knots` 0.3, `ribbon` 1, `ground` '#1c1512' |
| `embroidery` | Romanesque embroidery, 11th century | Each shape filled with laid threads in its own direction, tied down by couching stitches, and edged with a dark stem stitch. The backdrop stays as bare linen. | `thread` 1, `simplify` 1, `couching` true, `bareLinen` true |
| `illuminatedManuscript` | Gothic illumination, 12th to 15th century | Lapis, vermilion and malachite body colour with pen outlines and white heightening on vellum, inside a gilded bar frame and a margin of scrolling vine. | `border` 0.115, `outline` 1, `gold` true |
| `tapestry` | Woven tapestry, 14th to 18th century | A limited range of plant-dyed yarns on visible warp ribs, with toothed hatching (hachures) where one colour passes into the next. | `ribs` 170, `hachure` 1, `fade` 0.2 |

Also in this group, from the table above: `parchment`, `stainedglass`.

### World traditions

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `andeanTextile` | Andean tapestry weave, c. 500 BCE to 1532 CE | The picture resolved into stepped blocks of cochineal red, ochre, indigo and natural camelid fibre, every colour change outlined in dark yarn, between bands of stepped-fret motifs. | `columns` 74, `outline` 1, `bands` true |
| `inkWash` | East Asian ink painting, from the Tang dynasty | Graded ink washes that bleed into absorbent paper, dry-brush streaks in the darks, few decisive contours, open paper instead of a background, and a red seal. | `bleed` 1, `dry` 0.6, `contour` 1, `emptiness` 0.85, `tint` 0, `seal` true |
| `makie` | Japanese maki-e lacquer, from the Heian period | Gold and silver powder sprinkled onto deep black urushi, denser where the picture is lighter, with raised gold lines and mother-of-pearl (raden) inlay in the brightest passages. | `density` 1, `inlay` 0.35, `lines` 1, `gloss` 1, `lacquer` '#0d0908' |
| `girih` | Islamic geometric tilework, 11th to 17th century | Eight-pointed stars and crosses in turquoise, cobalt, saffron and white glaze, locked together by pale strapwork. Each star has its own inner rosette. | `tiles` 19, `strap` 1, `gloss` 0.6, `strapColor` '#f3ead2' |
| `papercut` | Folk papercut, China and Poland, from about the 6th century | The subject cut from one sheet of coloured paper, with sawtooth edges and crescent, dot and leaf openings snipped into the solid areas, lifted slightly off a pale mount. | `paper` '#c3202a', `mount` '#f6efe0', `openings` 1, `teeth` 1, `frame` true, `shadow` 1 |
| `persianMiniature` | Persian and Mughal miniature, 14th to 17th century | Jewel-bright opaque colour without cast shadows, hair-fine contours, a gold or lilac ground strewn with flowering plants, ruled coloured borders and a gold-flecked margin. | `ground` 'gold', `margin` 0.1, `flowers` 1, `outline` 1 |
| `kintsugi` | Japanese kintsugi repair, from about the 15th century | The picture fired into glazed ceramic, broken into shards that no longer line up perfectly, and mended with raised seams of gold lacquer. glaze: celadon, white, tenmoku, cobalt, or none to keep the colours. | `shards` 14, `shift` 1, `seam` 1, `glaze` 'celadon', `keepColour` 0.35, `crazing` 0.5 |
| `azulejo` | Tin-glazed tile and blue-and-white ware, 16th to 18th century | Cobalt brushed in watery layers over white glaze, set tile by tile with small shade differences and an ornamental border. mode "porcelain" drops the tile grid for a Ming-style glazed vessel surface. | `mode` 'tiles', `tiles` 9, `border` true, `warmth` 0, `cobalt` '#1d3f94' |
| `kente` | Inspired by Asante and Ewe strip weaving, from about the 17th century | Narrow strips sewn edge to edge, alternating blocks of stepped, chequered, zigzag and barred weave in gold, green, crimson, blue and black silk. The motifs themselves dither the picture. | `strips` 9, `picks` 20, `mix` 1 |
| `batik` | Javanese wax-resist batik, documented from the 17th century | Indigo and soga-brown dye baths on cream cotton, outlines drawn in wax (left pale), rows of wax dots, kawung and parang filling motifs, and fine dye veins where the wax cracked. | `motif` 1, `crackle` 0.6, `outline` 1, `dyes` list of colours |
| `ukiyoe` | Ukiyo-e woodblock print, 17th to 19th century | Flat Prussian blue, indigo, ochre, rose and grey-green blocks, a dark key-block outline, bokashi shading wiped across the top, and wood grain printing through. | `outline` 1, `bokashi` 0.85, `grain` 0.5, `registration` 0.4, `simplify` 1 |

### Renaissance to Rococo

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `silverpoint` | Renaissance silverpoint drawing, 15th to 16th century | Fine even hatching for the shadows, white heightening for the lights, and the toned ground left to do the middle values. ground: blue, rose, buff, green or a colour. | `ground` 'blue', `hatch` 1, `heightening` 1, `contour` 1 |
| `sfumato` | High Renaissance sfumato, c. 1480 to 1520 | Edges melt into smoke, umber shadows flow together, light falls softly on the subject, distance turns blue-green, all under aged amber varnish with fine craquelure. | `smoke` 1, `varnish` 0.6, `distance` 0.6, `craquelure` 0.5 |
| `woodcut` | Northern Renaissance woodcut, c. 1490 to 1550 | Black relief lines that swell and taper as they wrap around form, open whites, solid blacks and a firm outline. tones: 1 adds the coloured block of a chiaroscuro woodcut, with highlights cut out of it. | `spacing` 1, `tones` 0, `block` '#b99a5e', `outline` 1, `contrast` 1.15, `ink` '#1a1613', `paper` '#efe4cb' |
| `mannerism` | Mannerism, c. 1520 to 1610 | Figures drawn out upwards and twisted into a serpentine line, cold acid colours, flickering flame-like strokes and storm-dark surroundings. | `stretch` 1, `twist` 1, `acid` 0.7, `flicker` 1 |
| `tenebrism` | Baroque tenebrism, c. 1600 to 1650 | One hard shaft of warm light on the subject, everything else swallowed by brown-black shadow. | `angle` 215, `reach` 1, `darkness` 1, `warmth` 0.7, `texture` 0.5 |
| `etching` | Painterly etching, 17th to 19th century | Thousands of free needle strokes building up shadow in crossing layers, a film of plate tone, and the bevelled plate mark pressed into the sheet. aquatint > 0 adds Goya-like grained tone. | `density` 1, `freedom` 1, `plateTone` 0.5, `aquatint` 0, `plateMark` true, `ink` '#231a14', `paper` '#ece0c6' |
| `pastel` | Pastel painting, 18th to 19th century | Chalk dragged over the tooth of tinted paper in hatched, broken strokes, with powdery lights, rubbed-in darks and the sheet showing through. | `sheet` '#8d8478', `pressure` 1, `strokes` 1, `brightness` 1 |

Also in this group, from the table above: `engraving`, `oilpaint`, `sketch`.

### Nineteenth century

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `romanticism` | Romanticism, c. 1800 to 1850 | Light bursts from the brightest part of the scene and turns the air into a golden vortex; forms dissolve into mist, spray and violet-brown shadow. | `vortex` 1, `glow` 1, `mist` 0.6, `scumble` 1 |
| `artsAndCrafts` | Arts and Crafts, c. 1860 to 1910 | Scrolling acanthus, stems and blooms fill the backdrop and creep into the shadows, printed in indigo, madder, weld and sage with a drawn outline. | `pattern` 1, `scale` 1, `spread` 0.6, `outline` 1 |
| `impressionism` | Impressionism, c. 1867 to 1886 | Short, separate dabs of clean colour laid side by side, sunlit and high in key, with shadows in blue and violet instead of black and the primed canvas glinting between strokes. | `stroke` 1, `broken` 1, `light` 1, `relief` 1 |
| `pointillism` | Neo-Impressionism, c. 1884 to 1910 | Small dots of pure pigment on white ground that mix in the eye. Each dot is one of a fixed set of unmixed colours, and complementary dots are scattered through to make the surface vibrate. | `dot` 1, `layers` 3, `complement` 0.12, `vivid` 1 |
| `postImpressionism` | Post-Impressionism, c. 1886 to 1905 | Long ropes of thick paint that follow every form and coil through empty skies, heightened yellow against blue, dark drawn contours and raking light on the impasto. | `stroke` 1, `swirl` 1, `colour` 1, `impasto` 1, `contour` 0.8 |
| `artNouveau` | Art Nouveau, c. 1890 to 1910 | Muted lithographic flats, fine inner lines inside one heavy whiplash outline, a mosaic halo disc behind the subject and an arched ornamental frame. | `outline` 1, `halo` true, `frame` true, `simplify` 1, `gold` 0.6 |
| `viennaSecession` | Vienna Secession, 1897 to c. 1914 | The setting and dark clothing turn into gold and silver leaf packed with spirals, eyes, triangles, chequers and mosaic discs, while the lit parts of the subject stay softly painted. | `ornament` 1, `gold` 1, `scale` 1 |

Also in this group, from the table above: `watercolor`.

### Photography and print

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `daguerreotype` | Daguerreotype, 1839 to c. 1860 | A cool image on polished silver with soft mirror sheen, blue solarised highlights, wipe scratches, rainbow tarnish creeping in from the edges and an oval brass mat. | `tarnish` 0.7, `scratches` 0.6, `mat` true, `sheen` 1 |
| `cyanotype` | Cyanotype, from 1842 | A continuous-tone Prussian-blue print on brushed-on emulsion, with ragged coating edges and watercolour-paper texture. photogram: true inverts it to a white shadow on blue. | `photogram` false, `brushEdge` true, `contrast` 1.1, `texture` 1 |
| `autochrome` | Autochrome colour plate, 1907 to the 1930s | A mosaic of orange, green and violet starch grains lit from behind, soft focus, deep glowing colour and a darkened plate edge. | `grain` 1, `softness` 1, `saturation` 1.15, `plate` true |
| `solarization` | Surrealist darkroom solarisation, from 1929 | The print is re-exposed during development, so light tones fold back into dark, a pale Mackie line runs along every contour and the surface turns metallic. | `fold` 0.62, `line` 1, `depth` 0.8, `toning` 'silver', `grain` 0.4 |
| `aerochrome` | False-colour infrared film, from the 1940s | Living green turns crimson and candy pink, skies go deep teal, reds shift to yellow-green. Black-and-white sources get the palette by tone. | `strength` 1, `hue` 0.94, `glow` 0.5, `grain` 0.35 |
| `duskFlare` | Faded-film sunset photography, from the 2010s | Blacks lifted to plum, rose-brown mid-tones and peach highlights, light blooming from the brightest area, thin amber flare streaks and fine dust. | `fade` 1, `tint` 1, `colour` 0.22, `bloom` 1, `streaks` 1, `angle` -20, `dust` 1, `grain` 1 |
| `deepGrain` | Cinematic grain grade, from the 2010s | Heavy colourless grain, a deep uneven vignette, crunchy local contrast and pale sage highlights, with colour muted except teal and amber. | `grain` 1, `size` 1, `vignette` 1, `clarity` 1, `saturation` 0.72, `accent` 1, `split` 1 |
| `emberGlow` | Firelight night photography, from the 2010s | The brightest area burns white and throws orange light that dies away fast; half-tones break into glowing rose and violet coals with round sparks and a little smoke; the rest sinks into black. | `fire` 1, `reach` 1, `coals` 1, `violet` 1, `grit` 1, `sparks` 1, `smoke` 1, `dark` 1, `grain` 1 |

Also in this group, from the table above: `blueprint`, `sepia`, `halftone`, `blackWhite`, `duotone`.

### Modernism, 1900 to 1945

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `fauvism` | Fauvism, c. 1905 to 1908 | Colour cut loose from nature. Greens and blues for shadow, orange, rose and lemon for light, slapped on in broad patches with bare canvas showing and blue or red drawing on top. | `wildness` 1, `stroke` 1, `contour` 1, `bare` 0.5 |
| `expressionism` | Expressionism, c. 1893 to 1930 | The scene sways in long waves, colours turn feverish (blood orange, sulphur, bottle green, midnight blue) and thick dark contours tremble around everything. | `sway` 1, `fever` 1, `contour` 1, `stroke` 1 |
| `cubism` | Cubism, c. 1907 to 1920 | The picture shattered into tilted planes, each showing the subject from a slightly shifted viewpoint, shaded from one edge, in umber, ochre and grey. palette "synthetic" keeps strong colour. | `facets` 130, `shift` 1, `palette` 'analytic', `edges` 1, `shading` 1 |
| `futurism` | Futurism, 1909 to c. 1920 | The subject repeats along its path of motion with trailing outlines, while straight lines of force slice the air into bright divided wedges. angle sets the direction of travel. | `angle` 8, `speed` 1, `echoes` 6, `force` 1, `colour` 1 |
| `linocut` | Linocut, from the 1900s | Two or three bold inks overprinted from one block, angular gouge marks fanning through the half-tones and stray ridges left standing in the cleared areas. | `inks` list of colours, `paper` '#f3ead6', `gouge` 1, `chatter` 0.6, `registration` 0.5 |
| `orphism` | Orphism, c. 1912 to 1914 | Overlapping colour discs, their rings broken into quarter arcs of contrasting spectrum hues that carry the light and dark of the picture. | `discs` 9, `rings` 1, `legibility` 0.55, `vivid` 1 |
| `suprematism` | Suprematism, 1915 to c. 1925 | The image reduced to a limited number of floating bars, tilted squares, discs and wedges on white, in black, red, yellow, blue and a few greys, all leaning along two shared diagonals. | `shapes` 130, `tilt` -24, `ground` 'auto' |
| `dada` | Dada, 1916 to c. 1924 | The picture cut up with scissors, pieces turned, enlarged and pasted back slightly wrong as press photographs, over newsprint, coloured paper and loose letters. Every seed gives a new collage. | `pieces` 15, `chaos` 1, `letters` 1, `colour` 0.35, `word` 'DADA' |
| `deStijl` | De Stijl, 1917 to 1931 | The picture divided by black horizontals and verticals where its content changes most, and filled with red, yellow, blue, white, grey and black. Set diagonal: true for van Doesburg's tilted Elementarism. | `cells` 150, `line` 1, `diagonal` false, `white` 0.3 |
| `bauhaus` | Bauhaus, 1919 to 1933 | The picture rebuilt on a strict grid from circles, quarter-circles, half-squares and triangles, choosing for each cell the shape and two colours that fit best. | `cells` 24, `gap` 0, `colours` list of colours |
| `constructivism` | Constructivism, c. 1915 to 1935 | A hard black line-screen photograph on raw stock, driven by a red disc, diagonal beams and bars behind and across the subject. | `red` '#c9281c', `ink` '#17130f', `paper` '#ecdfc3', `second` '#8f8a7c', `angle` -32, `geometry` true, `screen` 1, `shapes` list of shapes, `backing` '#f6ecd4', `line` null, `pitch` 105, `dots` false, `screenTurn` 0, `grain` 1, `wear` 1, `detail` 1, `contour` 1, `outline` 0, `outlineColor` null, `keyline` 0, `cuts` [], `clean` false. Ready-made settings: [TEMPLATES.md](TEMPLATES.md) |
| `surrealism` | Surrealism, from 1924 | The subject softens and drips like warm wax onto an endless plain under a glassy gradient sky, throwing a long evening shadow. | `melt` 1, `dream` 1, `shadow` 1, `horizon` 0.66 |
| `artDeco` | Art Deco, c. 1920 to 1940 | The subject simplified into airbrushed metallic planes, each shaded from dark to light, before a stepped sunburst, inside fine gold double rules with fanned corners. | `planes` 6, `rays` 26, `frame` true, `scheme` 'midnight', `gold` 1 |

### Post-war, 1945 to 1975

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `actionPainting` | Abstract Expressionism: action painting, c. 1947 to 1956 | Thin enamel flung over raw canvas in looping skeins, pools and splashes. Black, cream, silver and a few source colours build up exactly where the picture needs them. | `density` 1, `splatter` 1, `colour` 1, `canvas` '#c9b48c' |
| `paletteKnife` | Tachisme and heavy impasto, c. 1945 to 1960 | Thick slabs of paint pressed on with a blade, flat and smeared in the middle with sharp ridges where the knife lifted, larger in calm areas and small around detail. | `size` 1, `thickness` 1, `colour` 1.35, `mix` 0.6 |
| `gouacheCutout` | Matisse's cut-outs, c. 1943 to 1954 | Scissors-smooth shapes in hand-painted paper, pinned over bright blocks of colour, with visible brush marks, thin paper shadows and drifting seaweed leaves around the subject. | `smooth` 1, `leaves` 1, `colours` list of colours |
| `colorField` | Colour field painting, c. 1949 to 1970 | The picture distilled into a few hovering, feather-edged blocks of its own colour, glazed in thin breathing layers. trace leaves a faint memory of the source. | `blocks` 3, `glow` 1, `saturation` 1.35, `trace` 0.16 |
| `popArt` | Pop Art, c. 1955 to 1970 | The picture repeated in a grid, each panel in its own acid colourway of flat, slightly misregistered fields under a grainy black photographic screen. panels sets the grid, e.g. 1, 2 or 3. | `panels` 2, `register` 1, `screen` 1 |
| `artBrut` | Art Brut, from 1945 | The image dissolves into an endless jigsaw of wobbling cells outlined in black, left white, filled solid or scribbled with red and blue ballpoint hatching. | `cell` 1, `line` 1, `colours` list of colours |
| `opArt` | Op Art, c. 1960 to 1970 | Hard-edged black and white bands whose bending and thickness alone model the subject, so it swells out of a flat field and hums. mode: waves, rings or discs. | `mode` 'waves', `bands` 62, `bulge` 1, `angle` 90, `ink` '#0f0f12', `paper` '#f6f4ee' |
| `psychedelic` | Psychedelic poster, c. 1965 to 1971 | Melting contour bands ripple out from the subject in vibrating complementary colours, with the image itself held in a few swimming flat inks. | `bands` 1, `ripple` 1, `scheme` 'fillmore' |
| `wallDrawing` | Minimal and Conceptual art, from 1968 | The picture carried out by instruction. Straight lines in four directions, one colour each, are added module by module as the tone gets darker, on a white plaster wall. | `modules` 40, `colours` list of colours, `line` 1 |

Also in this group, from the table above: `comic`, `posterize`.

### Contemporary

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `videoArt` | Video art, from the 1960s | The image spread over a stack of cathode-ray monitors with bulging glass, phosphor stripes and rolling sync, each set drifting off in its own hue. | `screens` 3, `drift` 1, `bulge` 1, `phosphor` 0.7 |
| `memphis` | Memphis Group design, 1981 to 1987 | Flat candy colours and black outlines, areas filled with squiggle, terrazzo, stripe and dot laminates, hard offset shadows and floating confetti geometry. | `patterns` true, `confetti` 1, `outline` 1, `colours` list of colours |
| `streetStencil` | Street art stencil, from the 1980s | Two or three spray layers through cut card onto a weathered concrete or brick wall, with soft overspray, drips from the heaviest areas and one red accent. | `wall` 'concrete', `accent` '#c8231c', `layers` 3, `drips` 1, `wear` 0.5 |
| `risograph` | Risograph print, from 1986 | The image separated into two or three translucent spot inks (fluorescent pink, blue, yellow or your own), each a grainy screen on uncoated stock, slightly out of register with roller streaks. | `inks` list of colours, `paper` '#f6f1e4', `register` 1, `grain` 1, `texture` 'grain' |
| `vaporwave` | Vaporwave, from about 2010 | The subject cast in pink-to-cyan plastic light before a sliced sunset and a neon perspective grid, with RGB split, tracking glitches and scan lines. | `sun` true, `grid` true, `split` 1, `scanlines` 0.6, `glitch` 1 |
| `seaGlass` | Airy anime background painting, from the 2010s | A high key with no true black, teal to mint to white, smooth painted washes, fine teal line, soft glow, dappled sunlight and a few glints. | `lift` 1, `tint` 1, `colour` 0.12, `wash` 1, `lines` 1, `bloom` 1, `dapple` 1, `sparkle` 1 |
| `blueHour` | Blue-hour silhouette illustration, from the 2010s | Deep navy shapes against a luminous cyan field, a saturated halo and thin rim light along their edges, canvas weave and torn scan lines. | `tint` 1, `colour` 0.08, `contrast` 1, `soft` 1, `halo` 1, `rim` 1, `weave` 1, `tear` 1 |
| `phonkSleeve` | Phonk cover art, from about 2019 | Hard black-to-magenta duotone on a worn record sleeve, with glow, a light leak, grain, scratches, fold creases and a frayed pale edge. | `ink` #c608b9, `contrast` 1, `glow` 1, `leak` 1, `grain` 1, `scratches` 1, `creases` 1, `border` 1 |

Also in this group, from the table above: `cyberpunk`.

### Digital and generative

| Name | Refers to | Look | Options (defaults) |
|---|---|---|---|
| `plotter` | Early computer art, from the 1960s | One continuous pen line per row whose wobble grows with darkness. mode: waves, spiral (a single line from the centre) or zigzag. | `mode` 'waves', `rows` 74, `ink` '#14213a', `paper` '#f7f5ee', `amplitude` 1 |
| `asciiArt` | Text-mode art, from the 1960s | Every cell of the picture is typed as the character whose shape and weight fit it best. mode: terminal (glowing phosphor), ansi (coloured) or typewriter (inked ribbon with overstrikes on paper). | `mode` 'terminal', `columns` 96, `tint` '#7dffa0', `glow` 1 |
| `dither` | Early computer graphics, 1980s | The picture at the resolution and palette of an old machine. palette: mac, gameboy, cga, c64, ega or a list of colours; pattern: bayer, atkinson or floyd error diffusion. | `palette` 'c64', `pattern` 'bayer', `width` 240 |
| `stippling` | Algorithmic stippling, from 2002, after 18th-century stipple | Thousands of evenly spread ink dots packed tighter and drawn larger as tone deepens, from 18th-century stipple plates and scientific illustration to today's algorithmic prints. | `dot` 1, `density` 1, `ink` '#191716', `paper` '#f5f0e2', `outline` 0.5 |
| `pixelSort` | Pixel sorting, from 2010 | Runs of pixels between two tone thresholds are sorted by brightness, so parts of the image melt into streaks. angle 0 sorts rows, 90 sorts columns. | `angle` 90, `low` 0.34, `high` 0.86, `length` 0.55, `spread` 1 |

Also in this group, from the table above: `pixelate`, `lowpoly`, `glitch`.

### Finding filters by movement or period

```js
import { listFilters, groups } from './filters/index.js';

listFilters({ group: 'modern' });       // [{ name, description, defaults, group, movement, period, year }, ...]
listFilters({ sort: 'year' });          // the whole catalog in rough chronological order, tools last
Object.entries(groups);                 // [['ancient', 'Ancient and prehistoric'], ...] for section headings
```

`year` is an approximate start, meant for sorting only. To add a filter, put a module in `movements/`, export it from `movements/index.js`,
add a row to `catalog.js`, describe it here and run `npm test`, which checks all of that, then `npm run gallery -- --only yourFilter`.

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

`presets.js` holds 25 named recipes (`heritage-parchment`, `premium-gold`, `craft-red-figure`, `innovation-neon`, `risk-signal`,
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

## Poster templates

```js
import { renderTemplate, planSet, analyzeSubject } from './templates/constructivist.js';
const subject = analyzeSubject(img);                                   // once per picture
const posters = planSet({ count: 8 }).map((r) => renderTemplate(subject, r, { width: 1200, height: 1500 }).image);
```

Same style, different posters, the same result every time. See [TEMPLATES.md](TEMPLATES.md).

## Batch CLI

```bash
cd filters && npm install                     # jpeg-js and pngjs (pure JavaScript, optional)
node cli/render.mjs --list                    # presets
node cli/render.mjs --list-filters modern     # single filters, by movement
node cli/render.mjs some.jpg --filter ukiyoe --opts '{"bokashi":0.5}' --out ../out/prints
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

`loadImageData(urlOrElement, maxSide)` downsizes large photos before filtering (the filters are CPU-bound: around
100–150 ms for most core filters on a 640 px image, 0.1–2.5 s for the art-movement ones and up to about 10 s for the painterly ones at 1600 px).
`index.js` loads all 106 modules. A page that needs one or two looks can import them directly, for example `import { apply } from './filters/movements/ukiyoe.js'`. Serve over http — browsers block module imports from `file://`.

Chain filters by passing an array: `applyFilter(['sepia', { name: 'vignette', options: { strength: 0.8 } }], img)`.

`applyToCanvas(canvas, name, options)` filters a canvas in place. `listFilters()` returns name, description, defaults and
catalog data for every filter, handy for building a picker UI.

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
| `text-demo.html` | type text, pick style, typeface and shape, put it on a filtered picture, download it |
| `demo.html?img=../assets/...jpg[&group=modern][&only=a,b]` | every filter, or one group, on one image |
| `glitch-demo.html` | live glitch with a slider per parameter and random seeds |
| `layout-demo.html?img=a.jpg\|b.jpg` | cutout, login layouts with sample text and contrast result, crops |
| `motion-demo.html?img=a.jpg\|b.jpg\|c.jpg` | Ken Burns, parallax, loop effects, every transition, a 3-scene timeline |
| `gpu-demo.html?img=a.jpg\|b.jpg` | GPU vs CPU side by side, timings, worker pool |

Tests: `npm test` (Node, run side by side: every filter, layout/cutout/motion/timeline/presets, the poster templates, and the catalog checks: metadata, documentation,
every numeric or on/off option of the art-movement filters, tiny, flat, transparent and black-and-white inputs, and the text renderer) and `npm run test:browser` (headless Chromium via Playwright:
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

The code in this folder is CC0-1.0, except `vendor/pretext/` (MIT). The fonts in `fonts/` are under the SIL Open Font
License 1.1 ([details](TEXT.md#licences)). (`jpeg-js` and `pngjs`, used only by the optional CLI, have their own licences). The images in `assets/` keep their own licences (see `assets/ATTRIBUTION.md`);
a filtered copy of a CC BY or CC BY-SA image is still a derivative and still needs attribution.
