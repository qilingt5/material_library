# material_library

An image asset library of openly licensed images from Wikimedia Commons.

**216 images, 75 MB.**

## Contents

| Group | Subject | Images |
|---|---|---|
| greek | socrates | 7 |
| plants | flowers | 66 |
| plants | flowers_quality | 60 |
| plants | other_plants | 23 |
| plants | trees | 60 |

- `assets/plants/` — flowers (incl. roses), trees, forests, fruit (present)
- `assets/greek/` — only a handful of Socrates-category items so far (see Status)
- Planned, not yet downloaded: `animals/` (mammals, birds, reptiles, amphibians, insects), grasses (Poaceae), and the full ancient-Greek set (Socrates, Plato, Aristotle, Parthenon/Acropolis, sculpture, pottery, temples, theatres)

## Licences

- CC BY-SA 4.0: 123
- CC BY-SA 3.0: 50
- Public domain: 14
- CC BY 3.0: 6
- CC BY 4.0: 5
- CC BY 2.5: 5
- CC BY-SA 2.5: 4
- CC0: 3
- CC BY 2.0: 2
- CC BY-SA 2.0: 1
- No restrictions: 1
- CC BY-SA 3.0 de: 1
- CC BY-SA 3.0 ee: 1

## Status

This is a partial first delivery. Wikimedia rate-limited the download session (HTTP 429, retry-after 600 s, repeatedly), so only the plant-themed part of the plan was collected: flowers, trees, forests/landscapes, fruit and incidental insects. **Not yet collected:** the ancient-Greek set (only 7 loosely related Socrates-category items, flagged `relevance:tangential`), dedicated mammals/birds/reptiles/amphibians, and a dedicated grasses (Poaceae) set. Resume with `python3 tools/harvest.py tools/sources.json` (resumable, polite 6 s request gap, honours `retry-after`), then annotate new files with `tools/sheet.py` + `tools/ann.py` and rebuild with `tools/build_catalog.py` and `tools/build_docs.py`.

## Quality scores and classes

Every image has a 1–10 visual score, a feature description, tags and a class path (`domain/category/class`, e.g. `plants/flowers/rose`, `animals/insects/butterfly`) in `CATALOG.md` and `assets/catalog.csv`. Files keep their original download folders; `class_path` is the authoritative classification, and `suggested_folder` marks images filed under a different theme than their true subject (e.g. bees found in flower categories).

## Metadata

- `assets/manifest.csv` / `assets/manifest.jsonl`: per-image title, author, licence, source page, original size, SHA-256.
- `assets/ATTRIBUTION.md`: ready-to-use credit lines.

Images were picked from Commons Featured/Quality image categories and subject categories; NC/ND and non-free licences were excluded. Licence data comes from Commons metadata and should be verified at the source page before commercial or redistributed use.
