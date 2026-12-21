import json, csv, os, collections
ROOT="/home/user/material_library"
A=ROOT+"/assets"
recs=[json.loads(l) for l in open(A+"/manifest.jsonl")]
recs.sort(key=lambda r:(r["group"],r["subject"],r["file"]))
cols=["file","group","subject","title","author","license","license_url","source_page","source_file","orig_width","orig_height","bytes","sha256","category","description"]
with open(A+"/manifest.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=cols,extrasaction="ignore"); w.writeheader(); w.writerows(recs)
cnt=collections.Counter((r["group"],r["subject"]) for r in recs)
lic=collections.Counter(r["license"] for r in recs)
size=sum(r["bytes"] for r in recs)
with open(A+"/ATTRIBUTION.md","w",encoding="utf-8") as f:
    f.write("# Attribution\n\nEvery image was downloaded from Wikimedia Commons and carries an open licence (CC0, public domain, CC BY or CC BY-SA). Files are resized to at most 1280 px wide; the originals are linked below. **If you reuse an image, credit the author and licence as listed here; CC BY-SA also requires sharing derivatives under the same licence.**\n\n")
    g=None
    for r in recs:
        if (r["group"],r["subject"])!=g:
            g=(r["group"],r["subject"]); f.write(f"\n## {g[0]} / {g[1]}\n\n")
        au=(r["author"] or r["credit"] or "unknown").replace("|","/")[:120]
        lk=f'[{r["license"]}]({r["license_url"]})' if r["license_url"] else r["license"]
        f.write(f'- `{r["file"]}` — {au} — {lk} — [source]({r["source_page"]})\n')
with open(ROOT+"/README.md","w",encoding="utf-8") as f:
    f.write("# material_library\n\nAn image asset library of openly licensed images from Wikimedia Commons.\n\n")
    f.write(f"**{len(recs)} images, {size/1e6:.0f} MB.**\n\n## Contents\n\n| Group | Subject | Images |\n|---|---|---|\n")
    for (gr,su),n in sorted(cnt.items()): f.write(f"| {gr} | {su} | {n} |\n")
    f.write("\n- `assets/plants/` — flowers (incl. roses), trees, forests, fruit (present)\n- `assets/greek/` — only a handful of Socrates-category items so far (see Status)\n- Planned, not yet downloaded: `animals/` (mammals, birds, reptiles, amphibians, insects), grasses (Poaceae), and the full ancient-Greek set (Socrates, Plato, Aristotle, Parthenon/Acropolis, sculpture, pottery, temples, theatres)\n\n")
    f.write("## Licences\n\n"+"\n".join(f"- {k}: {v}" for k,v in lic.most_common())+"\n\n")
    f.write("## Status\n\nThis is a partial first delivery. Wikimedia rate-limited the download session (HTTP 429, retry-after 600 s, repeatedly), so only the plant-themed part of the plan was collected: flowers, trees, forests/landscapes, fruit and incidental insects. **Not yet collected:** the ancient-Greek set (only 7 loosely related Socrates-category items, flagged `relevance:tangential`), dedicated mammals/birds/reptiles/amphibians, and a dedicated grasses (Poaceae) set. Resume with `python3 tools/harvest.py tools/sources.json` (resumable, polite 6 s request gap, honours `retry-after`), then annotate new files with `tools/sheet.py` + `tools/ann.py` and rebuild with `tools/build_catalog.py` and `tools/build_docs.py`.\n\n## Quality scores and classes\n\nEvery image has a 1–10 visual score, a feature description, tags and a class path (`domain/category/class`, e.g. `plants/flowers/rose`, `animals/insects/butterfly`) in `CATALOG.md` and `assets/catalog.csv`. Files keep their original download folders; `class_path` is the authoritative classification, and `suggested_folder` marks images filed under a different theme than their true subject (e.g. bees found in flower categories).\n\n")
    f.write("## Metadata\n\n- `assets/manifest.csv` / `assets/manifest.jsonl`: per-image title, author, licence, source page, original size, SHA-256.\n- `assets/ATTRIBUTION.md`: ready-to-use credit lines.\n\nImages were picked from Commons Featured/Quality image categories and subject categories; NC/ND and non-free licences were excluded. Licence data comes from Commons metadata and should be verified at the source page before commercial or redistributed use.\n")
print(len(recs),size/1e6,"MB")
