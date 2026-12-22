# Meme stickers and reaction pack

**863 items** in `assets/memes/`. Metadata (caption, mood, culture values, suggested use, licence, author, source) is in `memes.json` and `memes.csv`.

| Folder | Items | What it holds |
|---|---|---|
| `reactions/` | 59 | Captioned animal photos, 900×900 JPEG |
| `classic-art/` | 42 | Captioned paintings and sculpture, 900×900 JPEG |
| `stickers/` | 49 | Die-cut animal stickers with a short line, transparent 512 px WebP |
| `dancing/` | 35 | Looping animal cut-outs (bounce, wiggle, flip, zoom punch), 320 px animated WebP |
| `word-stickers/` | 24 | Animated slang lettering, transparent 360 px WebP |
| `animated-emoji/` | 282 | Animated faces, hands and animals, transparent 224 px WebP |
| `3d-stickers/` | 372 | 3D emoji with a sticker border, transparent WebP |

## Sources (none needs an API key or login)

| Source | Used for | Licence | What you must do |
|---|---|---|---|
| Noto Emoji Animation (`fonts.gstatic.com`) | animated emoji | CC BY 4.0 | credit Google where shown or in your credits page |
| Fluent Emoji (npm `@lobehub/fluent-emoji-3d`) | 3D stickers | MIT | keep `3d-stickers/LICENSE.txt` with the files |
| iNaturalist photos through the GBIF API | animal reactions, stickers, loops | CC0 (each photo checked) | nothing |
| The Met Open Access (already in the library) | classic-art reactions | CC0 | nothing |

Also keyless but not used: Twemoji (CC BY 4.0) and OpenMoji (CC BY-SA 4.0, share-alike).

## What is and is not here

- Captions and formats follow common 2026 short-video habits (office-life gulls, side eye, "it's giving", "6 7"). They are this library's own wording, not a ranked trend list.
- There are **no TV or film stills, creators' clips, brand characters or photos of real people** from viral memes. Those belong to their owners or show identifiable people.
- Slang dates quickly. Edit the caption lists in `tools/meme_make.py` and rebuild.
- Files are WebP and JPEG. Convert to GIF or MP4 for a platform that needs it.

## Moods

| Mood | Items |
|---|---|
| happy | 439 |
| celebrate | 121 |
| tired | 70 |
| concerned | 69 |
| skeptical | 53 |
| confident | 42 |
| surprised | 38 |
| thinking | 27 |
| resilient | 4 |

## Rebuild

```bash
python3 tools/meme_fetch.py work emoji.json   # emoji.json from npm emoji-datasource
python3 tools/meme_make.py work fontcache isnet-general-use.onnx emoji.json fluent_assets_dir
python3 tools/meme_docs.py
```
The photo reactions are picked by number from a review sheet of that download, and the art reactions from a review sheet of the library, so a rebuild needs the same working files (`ph.json`, `art/sel.json`).
