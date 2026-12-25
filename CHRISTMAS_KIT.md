# Christmas asset collection

Two parts: **84 original designs** in `assets/christmas_kit/` and **81 historical artworks** in `assets/christmas/`.

## Original designs

Drawn for this library by code (`tools/xmas_kit.py`). Each is an SVG, with a WebP export for tools that need a raster image. They contain no third-party artwork. Lettering is converted to outlines from the Great Vibes and Cormorant Garamond fonts (SIL Open Font License), so no font needs installing. Values and suggested use for each file are in `assets/christmas_kit/kit.json`.

| Type | Files | Size | Notes |
|---|---|---|---|
| Elements | 40 | 1000 × 1000 (WebP 900) | transparent layers: baubles, trees, wreaths, plants, gifts, objects, snowflakes |
| Login backgrounds | 26 | 1920 × 1080 and 1080 × 1920 | 13 scenes; desktop keeps the left side calm for a form, mobile the lower part |
| Greeting cards | 8 | 1500 × 2100 (WebP 1200 × 1680) | with greetings |
| Wrapping patterns | 6 | 800 × 800 | seamless tiles |
| Animated loops | 4 | 1920 × 1080 SVG, 960 × 540 WebP | the WebP is an 8-second loop at 10 frames a second |

Decorated trees, wreaths and botanicals are detailed vector files; use the WebP where rendering speed matters.

### Login backgrounds

| Scene | Desktop | Mobile |
|---|---|---|
| Moonlit village in snow | [desktop](assets/christmas_kit/scenes/midnight-village--desktop.webp) | [mobile](assets/christmas_kit/scenes/midnight-village--mobile.webp) |
| Layered paper-cut snow forest | [desktop](assets/christmas_kit/scenes/paper-forest--desktop.webp) | [mobile](assets/christmas_kit/scenes/paper-forest--mobile.webp) |
| Decorated tree under northern lights | [desktop](assets/christmas_kit/scenes/aurora-tree--desktop.webp) | [mobile](assets/christmas_kit/scenes/aurora-tree--mobile.webp) |
| Gold art-deco light tree on deep green | [desktop](assets/christmas_kit/scenes/gold-deco--desktop.webp) | [mobile](assets/christmas_kit/scenes/gold-deco--mobile.webp) |
| Glass baubles on crimson with bokeh | [desktop](assets/christmas_kit/scenes/hanging-baubles--desktop.webp) | [mobile](assets/christmas_kit/scenes/hanging-baubles--mobile.webp) |
| Botanical ivory frame with 'Joy to the World' | [desktop](assets/christmas_kit/scenes/botanical-joy--desktop.webp) | [mobile](assets/christmas_kit/scenes/botanical-joy--mobile.webp) |
| Firelit window looking onto a snowy night | [desktop](assets/christmas_kit/scenes/window-eve--desktop.webp) | [mobile](assets/christmas_kit/scenes/window-eve--mobile.webp) |
| Snow globe in blue lamplight | [desktop](assets/christmas_kit/scenes/snow-globe--desktop.webp) | [mobile](assets/christmas_kit/scenes/snow-globe--mobile.webp) |
| Fir wreath with 'Merry Christmas' | [desktop](assets/christmas_kit/scenes/wreath-merry--desktop.webp) | [mobile](assets/christmas_kit/scenes/wreath-merry--mobile.webp) |
| Nordic knitted-pattern tree | [desktop](assets/christmas_kit/scenes/nordic-knit--desktop.webp) | [mobile](assets/christmas_kit/scenes/nordic-knit--mobile.webp) |
| Silver and sapphire baubles | [desktop](assets/christmas_kit/scenes/sapphire-baubles--desktop.webp) | [mobile](assets/christmas_kit/scenes/sapphire-baubles--mobile.webp) |
| Frosted wreath in winter blue | [desktop](assets/christmas_kit/scenes/frost-wreath--desktop.webp) | [mobile](assets/christmas_kit/scenes/frost-wreath--mobile.webp) |
| Paper-cut forest at rose dusk | [desktop](assets/christmas_kit/scenes/dusk-papercut--desktop.webp) | [mobile](assets/christmas_kit/scenes/dusk-papercut--mobile.webp) |

### Cards

- [card-merry-tree](assets/christmas_kit/cards/card-merry-tree.webp): decorated tree
- [card-noel-wreath](assets/christmas_kit/cards/card-noel-wreath.webp): crimson wreath
- [card-silent-village](assets/christmas_kit/cards/card-silent-village.webp): village night
- [card-poinsettia](assets/christmas_kit/cards/card-poinsettia.webp): poinsettia botanical
- [card-golden-bauble](assets/christmas_kit/cards/card-golden-bauble.webp): golden baubles
- [card-snow-globe](assets/christmas_kit/cards/card-snow-globe.webp): snow globe
- [card-paper-forest](assets/christmas_kit/cards/card-paper-forest.webp): paper forest
- [card-gifts](assets/christmas_kit/cards/card-gifts.webp): gifts and garland

### Loops

- [snowfall-village](assets/christmas_kit/loops/snowfall-village.webp): Snow falling over a moonlit village ([SVG](assets/christmas_kit/loops/snowfall-village.svg))
- [twinkling-tree](assets/christmas_kit/loops/twinkling-tree.webp): Tree lights twinkling under an aurora ([SVG](assets/christmas_kit/loops/twinkling-tree.svg))
- [candlelit-window](assets/christmas_kit/loops/candlelit-window.webp): Flickering candles and snow at a window ([SVG](assets/christmas_kit/loops/candlelit-window.svg))
- [swaying-baubles](assets/christmas_kit/loops/swaying-baubles.webp): Baubles swaying with glints of light ([SVG](assets/christmas_kit/loops/swaying-baubles.svg))

## Historical artworks

From The Met, the Cleveland Museum of Art and Smithsonian Open Access (CC0), Wellcome Collection (public domain) and the Library of Congress (*no known restrictions on publication*, which is not a CC0 dedication). None needs an API key. Each image has a score, description and culture tags in `assets/catalog.csv`.

| Theme | Images | Best image |
|---|---|---|
| nativity-art | 19 | [si_81040022_1643381061907_0_La_Natividad.jpg](assets/christmas/nativity-art/si_81040022_1643381061907_0_La_Natividad.jpg) (9.0) |
| winter-scenes | 18 | [met_339890_Central_Park_Winter_The_Skating_P](assets/christmas/winter-scenes/met_339890_Central_Park_Winter_The_Skating_Pond.jpg) (9.5) |
| cards-and-posters | 14 | [si_98853934_1643398865689_0_A_Merry_Christma](assets/christmas/cards-and-posters/si_98853934_1643398865689_0_A_Merry_Christmas_A_Happy_New_Year.jpg) (9.0) |
| family-and-celebration | 13 | [si_98853934_1643398865521_1_Christmas_Tree.j](assets/christmas/family-and-celebration/si_98853934_1643398865521_1_Christmas_Tree.jpg) (9.0) |
| ornaments-and-objects | 7 | [si_99887910_1643399927259_0_Ornament_Christm](assets/christmas/ornaments-and-objects/si_99887910_1643399927259_0_Ornament_Christmas_tree.jpg) (8.0) |
| santa-and-folklore | 7 | [si_81040022_1643381057468_0_St_Nicholas.jpg](assets/christmas/santa-and-folklore/si_81040022_1643381057468_0_St_Nicholas.jpg) (9.0) |
| botanicals | 3 | [wc_gq4kd7se_Mistletoe_Viscum_album_fruiting_](assets/christmas/botanicals/wc_gq4kd7se_Mistletoe_Viscum_album_fruiting_stem_Coloure.jpg) (8.5) |

## Before you use them

- **Audience:** nativity and Saint Nicholas images are religious. For a mixed audience, the winter scenes and most original designs are neutral.
- **Size:** some Smithsonian, Library of Congress and Wellcome images are small or have mounts, frames or colour bars. The catalog notes flag the ones to crop.
- **Left out:** modern characters and films, mid-century designer cards that may still be in copyright, and period items with racist caricature.
