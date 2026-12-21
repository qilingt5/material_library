# material_library

An image asset library of openly licensed images: plants and insects from Wikimedia Commons, and a chronological ancient-Greek set from The Met Open Access (CC0).

**864 images, 243 MB.**

## Contents

| Group | Subject | Images |
|---|---|---|
| animals | amphibians | 15 |
| animals | birds | 51 |
| animals | mammals | 33 |
| animals | reptiles | 20 |
| greek | 01_neolithic_early_bronze | 41 |
| greek | 02_minoan | 41 |
| greek | 03_mycenaean | 43 |
| greek | 04_geometric_dark_age | 37 |
| greek | 05_archaic | 72 |
| greek | 06_classical | 123 |
| greek | 07_hellenistic | 74 |
| greek | 08_roman_greece | 49 |
| greek | 09_reception | 22 |
| plants | flowers | 66 |
| plants | flowers_quality | 60 |
| plants | grasses | 34 |
| plants | other_plants | 23 |
| plants | trees | 60 |

- `assets/plants/` — flowers (incl. roses), trees, forests, fruit, plus incidental insects; `assets/plants/grasses/` — grasses (Poaceae)
- `assets/animals/` — `mammals/`, `birds/`, `reptiles/`, `amphibians/` (CC0 iNaturalist photos via GBIF)
- `assets/greek/01_…` to `08_…` — **ancient Greece in chronological order**: Neolithic/Early Bronze, Minoan, Mycenaean, Geometric/Dark Age, Archaic, Classical, Hellenistic, Roman Greece (see `GREEK_TIMELINE.md`); `09_reception/` holds later works about Socrates, Plato and Aristotle (paintings, prints, photographs)
- Not yet covered: a dedicated high-quality animal and grass set (current ones are citizen-science photos; see Status), Greek sites outside Athens, ancient Plato/Aristotle portraits

## Licences

- CC0 1.0: 648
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

Still a partial library. **Greek set:** 495 CC0 objects, photographs, drawings and paintings from The Met Open Access in nine chronological groups (ancient periods 01–08, later reception 09), plus 7 older Commons items; see `GREEK_TIMELINE.md` for the ordered list and gaps (Athens-only site coverage; no ancient Plato/Aristotle portrait). **Animals and grasses:** 153 CC0 iNaturalist photos via GBIF (birds, mammals, reptiles, amphibians, grasses). These are citizen-science snapshots, so quality is uneven: images scoring below 5 were discarded, but many remaining ones score 5–6 (tier C/B); filter by `quality_score` in `assets/catalog.csv` for the best. **Plants/insects:** 209 Wikimedia Commons images. **Not yet done:** a curated high-quality set of mammals and birds (e.g. from museum/zoo photo collections or Wikimedia Featured pictures, which are mostly CC BY-SA, not CC0), and Greek sites beyond Athens. Wikimedia throttles this session's IP, so `python3 tools/harvest.py tools/sources.json` is slow but resumable. New images are annotated with `tools/sheet.py` + `tools/ann.py`, then rebuilt with `tools/build_catalog.py`, `tools/build_timeline.py` and `tools/build_docs.py`.

## Quality scores and classes

Every image has a 1–10 visual score, a feature description, tags and a class path (`domain/category/class`, e.g. `plants/flowers/rose`, `animals/insects/butterfly`) in `CATALOG.md` and `assets/catalog.csv`. Files keep their original download folders; `class_path` is the authoritative classification, and `suggested_folder` marks images filed under a different theme than their true subject (e.g. bees found in flower categories).

## Metadata

- `assets/manifest.csv` / `assets/manifest.jsonl`: per-image title, author, licence, source page, original size, SHA-256.
- `assets/ATTRIBUTION.md`: ready-to-use credit lines.

Commons images were picked from Featured/Quality image categories and subject categories; Greek objects were selected from the Met's Greek and Roman Art department (public-domain, CC0, with images) by period and date; NC/ND and non-free licences were excluded. Licence data comes from Commons metadata and should be verified at the source page before commercial or redistributed use.
