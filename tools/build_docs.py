import json, csv, os, collections
ROOT="/home/user/material_library"
A=ROOT+"/assets"
recs=[json.loads(l) for l in open(A+"/manifest.jsonl")]
for r in recs:
    if r["file"].startswith("greek/"): r["subject"]=r["file"].split("/")[1]
    if r["file"].startswith("people/"): r["subject"]=r["file"].split("/")[1]
recs.sort(key=lambda r:(r["group"],r["subject"],r["file"]))
cols=["file","group","subject","title","author","license","license_url","source_page","source_file","orig_width","orig_height","bytes","sha256","category","description","person","person_field","person_years","era"]
with open(A+"/manifest.csv","w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f,fieldnames=cols,extrasaction="ignore"); w.writeheader(); w.writerows(recs)
cnt=collections.Counter((r["group"],r["subject"]) for r in recs)
lic=collections.Counter(r["license"] for r in recs)
size=sum(r["bytes"] for r in recs)
with open(A+"/ATTRIBUTION.md","w",encoding="utf-8") as f:
    f.write("# Attribution\n\nImages come from five sources. **People portraits** (`assets/people/`): The Met Open Access (CC0) and lead portraits from Wikimedia Commons whose file is marked public domain or CC0 (the individual licence is listed per image). **Wikimedia Commons CC0** (higher-quality animal, bird and swamp/wetland photos from Quality-image categories whose files are CC0, flagged `commons_cc0`). **GBIF / iNaturalist** (animals and grasses; each photo's own licence is CC0 and was checked per image; resized to at most 1600 px; observer name and observation page listed). **Wikimedia Commons** (plants, incidental insects and 7 Greek-reception items; CC0, public domain, CC BY or CC BY-SA; resized to at most 1280 px wide). **The Metropolitan Museum of Art Open Access** (Greek objects, photographs and artworks; CC0 1.0, resized to at most 1600 px; credit line and object page listed below). **If you reuse a Commons image, credit the author and licence as listed; CC BY-SA also requires sharing derivatives under the same licence. CC0 Met images need no attribution, though the credit line is given.**\n\n")
    g=None
    for r in recs:
        if (r["group"],r["subject"])!=g:
            g=(r["group"],r["subject"]); f.write(f"\n## {g[0]} / {g[1]}\n\n")
        au=(r["author"] or r["credit"] or "unknown").replace("|","/")[:120]
        lk=f'[{r["license"]}]({r["license_url"]})' if r["license_url"] else r["license"]
        if r.get("object_id"): au=(au+" — "+(r.get("credit") or "")).strip(" —").replace("|","/")[:160]
        f.write(f'- `{r["file"]}` — {au} — {lk} — [source]({r["source_page"]})\n')
with open(ROOT+"/README.md","w",encoding="utf-8") as f:
    f.write("# material_library\n\nAn image asset library of openly licensed images: plants and insects from Wikimedia Commons, and a chronological ancient-Greek set from The Met Open Access (CC0).\n\n")
    f.write(f"**{len(recs)} images, {size/1e6:.0f} MB.**\n\n## Contents\n\n| Group | Subject | Images |\n|---|---|---|\n")
    for (gr,su),n in sorted(cnt.items()): f.write(f"| {gr} | {su} | {n} |\n")
    f.write("\n- `assets/plants/` — flowers (incl. roses), trees, forests, fruit, plus incidental insects; `assets/plants/grasses/` — grasses (Poaceae)\n- `assets/animals/` — `mammals/`, `birds/`, `reptiles/`, `amphibians/` (CC0 iNaturalist photos via GBIF)\n- `assets/greek/01_…` to `08_…` — **ancient Greece in chronological order**: Neolithic/Early Bronze, Minoan, Mycenaean, Geometric/Dark Age, Archaic, Classical, Hellenistic, Roman Greece (see `GREEK_TIMELINE.md`); `09_reception/` holds later works about Socrates, Plato and Aristotle (paintings, prints, photographs)\n- `assets/people/` — **mathematicians, scientists, writers and musicians**, one folder per person (`assets/people/<field>/<person>/`): portraits, busts, medals, prints and photographs, in `PEOPLE_GALLERY.md` ordered by lifetime from antiquity to the twentieth century\n- Not yet covered: a dedicated high-quality animal and grass set (current ones are citizen-science photos; see Status), Greek sites outside Athens, ancient Plato/Aristotle portraits\n\n")
    np_=sum(1 for r in recs if r["group"]=="people"); npp=len({r["person"] for r in recs if r["group"]=="people"})
    f.write(f"**People set:** {np_} portraits of {npp} historical mathematicians, scientists, writers and musicians (Met CC0 plus public-domain Commons lead images; see `PEOPLE_GALLERY.md` for the list and the gaps).\n\n")
    f.write("## Licences\n\n"+"\n".join(f"- {k}: {v}" for k,v in lic.most_common())+"\n\n")
    ng=sum(1 for r in recs if r["file"].startswith("greek/") and r.get("object_id")); nb=sum(1 for r in recs if r.get("gbif_key")); npeo=sum(1 for r in recs if r["group"]=="people"); nc=len(recs)-ng-nb-npeo
    f.write(f"## Status\n\nStill a partial library. **Greek set:** {ng} CC0 objects, photographs, drawings and paintings from The Met Open Access in nine chronological groups (ancient periods 01–08, later reception 09), plus 7 older Commons items; see `GREEK_TIMELINE.md` for the ordered list and gaps (Athens-only site coverage; no ancient Plato/Aristotle portrait). **Animals and grasses:** {nb} CC0 iNaturalist photos via GBIF (birds, mammals, reptiles, amphibians, grasses). The GBIF/iNaturalist photos are citizen-science snapshots with uneven quality (animals below score 6 were discarded). The better animal and bird shots are Commons Quality-image photos released as CC0 (files prefixed `cc0_`). **Plants/insects and Commons CC0 animals:** {nc-7} Wikimedia Commons images. **Not yet done:** more CC0 mammals, reptiles, amphibians and grasses (the Commons harvest was stopped early because of rate limiting), and Greek sites beyond Athens. Wikimedia throttles this session's IP, so `python3 tools/harvest.py tools/sources.json` is slow but resumable. New images are annotated with `tools/sheet.py` + `tools/ann.py`, then rebuilt with `tools/build_catalog.py`, `tools/build_timeline.py` and `tools/build_docs.py`.\n\n")
    f.write("## Quality scores and classes\n\nEvery image has a 1–10 visual score, a feature description, tags and a class path (`domain/category/class`, e.g. `plants/flowers/rose`, `animals/insects/butterfly`) in `CATALOG.md` and `assets/catalog.csv`. Files keep their original download folders; `class_path` is the authoritative classification, and `suggested_folder` marks images filed under a different theme than their true subject (e.g. bees found in flower categories).\n\n")
    f.write("## Corporate-culture usage\n\nAll assets carry application metadata (`culture_values`, `applications`, `scenarios`, `login_screen_fit`, `terrain_hazard`, ...) in `assets/catalog.csv`; see `CULTURE_USAGE.md` for login-screen portraits, the company-history arc and the risk-management / market-condition (hazardous terrain such as swamps) set.\n\n## Metadata\n\n- `assets/manifest.csv` / `assets/manifest.jsonl`: per-image title, author, licence, source page, original size, SHA-256.\n- `assets/ATTRIBUTION.md`: ready-to-use credit lines.\n\nCommons images were picked from Featured/Quality image categories and subject categories; Greek objects were selected from the Met's Greek and Roman Art department (public-domain, CC0, with images) by period and date; NC/ND and non-free licences were excluded. Licence data comes from Commons metadata and should be verified at the source page before commercial or redistributed use.\n")
print(len(recs),size/1e6,"MB")
