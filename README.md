# material_library

An image asset library of openly licensed images: plants and insects from Wikimedia Commons, and a chronological ancient-Greek set from The Met Open Access (CC0).

**654 images, 161 MB.**

## Contents

| Group | Subject | Images |
|---|---|---|
| greek | 01_neolithic_early_bronze | 41 |
| greek | 02_minoan | 41 |
| greek | 03_mycenaean | 43 |
| greek | 04_geometric_dark_age | 37 |
| greek | 05_archaic | 72 |
| greek | 06_classical | 85 |
| greek | 07_hellenistic | 74 |
| greek | 08_roman_greece | 45 |
| greek | 09_reception | 7 |
| plants | flowers | 66 |
| plants | flowers_quality | 60 |
| plants | other_plants | 23 |
| plants | trees | 60 |

- `assets/plants/` — flowers (incl. roses), trees, forests, fruit, plus incidental insects
- `assets/greek/01_…` to `08_…` — **ancient Greece in chronological order**: Neolithic/Early Bronze, Minoan, Mycenaean, Geometric/Dark Age, Archaic, Classical, Hellenistic, Roman Greece (see `GREEK_TIMELINE.md`); `09_reception/` holds 7 later (modern) images related to Socrates
- Planned, not yet downloaded: `animals/` (mammals, birds, reptiles, amphibians), grasses (Poaceae), Greek architecture/site photography, Plato and Aristotle portraits

## Licences

- CC0 1.0: 438
- CC BY-SA 4.0: 123
- CC BY-SA 3.0: 50
- Public domain: 14
- CC BY 3.0: 6
- CC BY 4.0: 5
- CC BY 2.5: 5
- CC BY-SA 2.5: 4
- CC0: 3
- CC BY 2.0: 2
- No restrictions: 1
- CC BY-SA 2.0: 1
- CC BY-SA 3.0 de: 1
- CC BY-SA 3.0 ee: 1

## Status

This is still a partial library. **Greek set:** 438 ancient objects in eight chronological periods (about 40–85 images each) from The Met Open Access, chosen so each era is represented by pottery, sculpture, metalwork, jewellery, coins and seals; see `GREEK_TIMELINE.md` for the ordered list and known gaps (no site/architecture photography; no Plato or Aristotle portrait). **Plants/insects:** 209 Wikimedia Commons images. **Not yet collected:** dedicated mammals/birds/reptiles/amphibians and a grasses (Poaceae) set; Wikimedia rate-limited the earlier download session (HTTP 429, retry-after 600 s). Resume with `python3 tools/harvest.py tools/sources.json` (resumable, 6 s request gap, honours `retry-after`), then annotate new files with `tools/sheet.py` + `tools/ann.py` and rebuild with `tools/build_catalog.py`, `tools/build_timeline.py` and `tools/build_docs.py`.

## Quality scores and classes

Every image has a 1–10 visual score, a feature description, tags and a class path (`domain/category/class`, e.g. `plants/flowers/rose`, `animals/insects/butterfly`) in `CATALOG.md` and `assets/catalog.csv`. Files keep their original download folders; `class_path` is the authoritative classification, and `suggested_folder` marks images filed under a different theme than their true subject (e.g. bees found in flower categories).

## Metadata

- `assets/manifest.csv` / `assets/manifest.jsonl`: per-image title, author, licence, source page, original size, SHA-256.
- `assets/ATTRIBUTION.md`: ready-to-use credit lines.

Commons images were picked from Featured/Quality image categories and subject categories; Greek objects were selected from the Met's Greek and Roman Art department (public-domain, CC0, with images) by period and date; NC/ND and non-free licences were excluded. Licence data comes from Commons metadata and should be verified at the source page before commercial or redistributed use.
