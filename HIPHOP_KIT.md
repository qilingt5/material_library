# Hip-hop element kit

**289 assets** in `assets/hiphop_kit/`, with one shared visual style. Metadata is in `kit.json` and `kit.csv`. The source photographs are catalogued separately in `assets/catalog.csv` (domain `hiphop`).

## Contents

| Folder | Assets | What it holds |
|---|---|---|
| `cutouts/` | 40 | Real objects on transparent backgrounds (turntables, boomboxes, samplers, sneakers, hats, jackets) |
| `stickers/` | 40 | The same objects as die-cut stickers |
| `splats/` | 30 | Paint splats with dots and drips |
| `drips/` | 20 | Dripping paint bands for headers |
| `strokes/` | 25 | Spray underlines, loops, waves, zigzags and slashes |
| `icons/` | 36 | Crowns, stars, bolts, arrows, hearts, bubbles and more |
| `tags/` | 24 | Spray tags and block-letter pieces |
| `labels/` | 12 | Torn-paper labels and tape |
| `props/` | 16 | Vinyl records, spray cans and mixtape cassettes (drawn by code) |
| `backdrops/` | 16 | Brick, concrete, sprayed-wall and halftone backgrounds, 1920×1080 |
| `compositions/` | 30 | Ready login and title layouts: 20 landscape, 10 mobile |

## Style

| Colour | Hex |
|---|---|
| Ink | `#101014` |
| Paper | `#F2EFE6` |
| Acid lime | `#C8F31D` |
| Magenta | `#FF2E88` |
| Cyan | `#12C8F5` |
| Orange | `#FF6A13` |
| Violet | `#7A3CF0` |

- **Look:** dark, textured grounds; one or two accent colours per layout; real objects as die-cut stickers over spray paint.
- **Fonts:** Sedgwick Ave Display, Bungee, Anton and Permanent Marker (Google Fonts, open licences). The images carry the rendered lettering; the font files are not in the repository.
- **Login screens:** landscape layouts keep the left side clear apart from the lettering and label; mobile layouts keep the lower third mostly clear. Move or omit the lettering by rebuilding from the separate elements.

## Rebuild

```bash
python3 tools/hh_cutout.py isnet-general-use.onnx   # model: github.com/danielgatis/rembg, release v0.0.0
python3 tools/hh_kit.py /tmp/fontcache
python3 tools/hh_kit_catalog.py
```

## Before you use it

- **Real items:** cutouts, stickers and layouts show objects owned or used by named artists, some with brand marks. CC0 covers the photograph, not publicity or trademark rights.
- **Generated elements:** splats, lettering, props and backdrops were drawn by code for this library and contain no third-party image content.
- **Props are illustrations:** the spray cans, records and cassettes are shaded drawings with invented labels, not photographs.
