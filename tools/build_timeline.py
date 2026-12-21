"""Build GREEK_TIMELINE.md: Greek material in chronological order (period -> date)."""
import json, collections, os
ROOT="/home/user/material_library"; A=ROOT+"/assets"
man={}
for l in open(A+"/manifest.jsonl"):
    r=json.loads(l); man[r["file"]]=r
ann={}
for l in open(A+"/annotations.jsonl"):
    a=json.loads(l); ann[a["file"]]=a
PER=[
 ("01_neolithic_early_bronze","Neolithic & Early Bronze Age (Cycladic, Early Helladic)","c. 6800 – 2000 BCE","First farming communities; Cycladic marble figurines and bowls; Early Helladic pottery and metal-working on the mainland."),
 ("02_minoan","Minoan Crete","c. 2700 – 1100 BCE","Palatial civilisation of Crete (Knossos, Phaistos): fine painted pottery, seals, bronze tools, gold jewellery."),
 ("03_mycenaean","Mycenaean Greece","c. 1600 – 1100 BCE","Warrior-aristocracy of the mainland (Mycenae, Pylos, Tiryns): Linear B, terracotta figurines (phi/psi), glass, bronze."),
 ("04_geometric_dark_age","Dark Age & Geometric period","c. 1100 – 700 BCE","Post-palatial collapse and recovery: Protogeometric and Geometric pottery, bronze figurines, early sanctuaries (Olympia, Delphi)."),
 ("05_archaic","Archaic period","c. 700 – 480 BCE","Rise of the polis, colonisation, alphabet; kouroi/korai, black-figure pottery, coinage, early temples; the first philosophers."),
 ("06_classical","Classical period","c. 480 – 323 BCE","Persian Wars to Alexander: Athenian democracy, Periclean Acropolis, red-figure vase painting, Socrates, Plato, Aristotle, the great sculptors."),
 ("07_hellenistic","Hellenistic period","323 – 31 BCE","Alexander's successor kingdoms (Ptolemies, Seleucids, Antigonids): portrait coinage, Tanagra terracottas, glass, jewellery, Epicurus and Stoicism."),
 ("08_roman_greece","Roman Greece","31 BCE – 4th c. CE","Greece under Rome: Roman copies of Greek masterpieces, Greek-style portraiture, continued Greek language and culture."),
 ("09_reception","Later reception of Greek thought","post-antique","Modern engravings, prints and photographs recalling Socrates and the classical thinkers (not ancient originals)."),
]
rows=collections.defaultdict(list)
for f,r in man.items():
    if not f.startswith("greek/"): continue
    a=ann[f]; p=a["class"].split("/")[1]
    isimg=any(t.startswith("image-date:") for t in a.get("tags",[]))
    rows[p].append(((10**6 if isimg else 0)+(r.get("begin_year") if r.get("begin_year") is not None else 0), f, r, a))
n=sum(len(v) for v in rows.values())
out=["# Ancient Greece — chronological image library\n",
 f"**{n} images**, ordered from the earliest period to the latest. Within each period images are sorted by date (earliest first); 19th-century photographs and drawings *of* ancient sites are listed at the end of the period of the monument, marked `image:`. Most are **CC0** objects from The Metropolitan Museum of Art Open Access collection (no attribution legally required; source pages kept in `assets/manifest.jsonl`); the 7 older items in period 09 come from Wikimedia Commons and are licensed as listed in `assets/ATTRIBUTION.md`.\n",
 "Scores are visual quality scores (1–10, tiers A ≥ 8, B 6–7.5, C < 6). The *period* is assigned by the object's date. Portrait heads of philosophers and rulers (e.g. Epicurus) are filed by the era in which the **copy** was made but named for the person depicted; see their `class_path` and notes.\n",
 "## Overview\n","| # | Period | Dates | Images | Mean score | Folder |","|---|---|---|---|---|---|"]
for k,name,dates,desc in PER:
    v=rows.get(k,[]); 
    if not v: continue
    ms=sum(ann[x[1]]["score"] for x in v)/len(v)
    out.append(f"| {k[:2]} | {name} | {dates} | {len(v)} | {ms:.1f} | `assets/greek/{k}/` |")
out.append("")
for k,name,dates,desc in PER:
    v=sorted(rows.get(k,[]),key=lambda x:(x[0],x[1]))
    if not v: continue
    out.append(f"\n## {k[:2]}. {name} ({dates})\n\n{desc}\n")
    top=[x for x in v if ann[x[1]]["score"]>=9]
    if top: out.append("**Highlights (score ≥ 9):** "+"; ".join(f"[{ann[x[1]]['subject'].split(' (')[0]}](assets/{x[1]})" for x in top[:8])+"\n")
    out+=["| Date | Score | Subject | Class | Features | File |","|---|---|---|---|---|---|"]
    for by,f,r,a in v:
        d=(r.get("date_text") or "").replace("|","/")
        if any(t.startswith("image-date:") for t in a.get("tags",[])): d="image: "+d
        out.append(f"| {d} | {a['score']:.0f} | {a['subject'].replace('|','/')} | {a['class'].split('/')[2]} | {a['features'].replace('|','/')} | [`{os.path.basename(f)[:40]}`](assets/{f}) |")
out.append("\n## Gaps\n\n- No on-site architecture photography (Parthenon, Delphi, Knossos): museum collections hold objects, not buildings; only a few architectural fragments (e.g. the Ionic column from the Temple of Artemis at Sardis) are included.\n- No ancient Plato or Aristotle portrait is in the set (none among the Met's CC0 images). Period 09 instead holds reception works: David's *Death of Socrates*, Rembrandt's *Aristotle with a Bust of Homer*, an etched bust of Plato, and prints after Raphael's *School of Athens*. Ancient thinker portraits present: Epicurus (marble head), a carnelian gem of Socrates and two unnamed philosopher heads.\n- Period boundaries are approximate; objects spanning a boundary are filed by midpoint date.\n- Byzantine and later Greece are out of scope.\n")
open(ROOT+"/GREEK_TIMELINE.md","w",encoding="utf-8").write("\n".join(out)+"\n")
print("timeline",n)
