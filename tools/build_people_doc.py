"""PEOPLE_GALLERY.md: mathematicians, scientists, writers, musicians - per field, in chronological order of the person."""
import json, collections, os
import people_registry as R
ROOT="/home/user/material_library"; A=ROOT+"/assets"
rows=[r for r in json.load(open(A+"/catalog.json")) if r["domain"]=="people"]
by=collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows: by[r["person_field"]][r["person"]].append(r)
ERA={"antiquity":"Antiquity (to c. 400 CE)","medieval":"Medieval (400–1500)","renaissance-early-modern":"Renaissance and early modern (1500–1700)",
     "enlightenment-romantic":"Enlightenment and Romantic (1700–1850)","industrial-modern":"Industrial and modern (1850–1920)","twentieth-century":"Twentieth century"}
def L(r): return f"[`{os.path.basename(r['file'])[:40]}`](assets/{r['file']})"
n=len(rows); persons=sum(len(v) for v in by.values())
tier=collections.Counter(r["quality_tier"] for r in rows)
out=["# People: mathematicians, scientists, writers and musicians\n",
f"**{n} images of {persons} people**, tiers A/B/C = {tier['A']}/{tier['B']}/{tier['C']}. Portraits, busts, medals, prints and photographs of historical figures, intended as humanistic hero visuals for corporate-culture material (for example a login screen). Within each field people are listed in the order of their lifetimes, earliest first, so the lists read as a timeline from antiquity to the twentieth century.\n",
"Sources and licences: portraits from **The Metropolitan Museum of Art Open Access** (CC0), **Smithsonian Open Access** (CC0, harvested from its keyless bulk metadata), the **Library of Congress Prints & Photographs** catalog (keyless JSON; only items stated as 'No known restrictions on publication', which is a rights statement rather than a CC0 dedication) and lead portraits from **Wikimedia Commons** that are marked public domain (see `assets/ATTRIBUTION.md`). Only files whose own licence is public domain or CC0 were kept; images under CC BY or CC BY-SA were skipped.\n",
"Catalog columns: `person`, `person_field`, `person_years`, `person_role`, `era`, plus the usual score, culture and login-screen fields. `login_screen_fit=primary` marks a clear portrait scoring 7.5 or more.\n",
"## Overview\n","| Field | People | Images | Mean score | Login-screen primary |","|---|---|---|---|---|"]
for fld in ("mathematicians","scientists","writers","musicians"):
    rs=[r for v in by[fld].values() for r in v]
    if not rs: continue
    out.append(f"| {fld} | {len(by[fld])} | {len(rs)} | {sum(r['quality_score'] for r in rs)/len(rs):.1f} | {sum(1 for r in rs if r['login_screen_fit']=='primary')} |")
for fld in ("mathematicians","scientists","writers","musicians"):
    if not by[fld]: continue
    out.append(f"\n## {fld.capitalize()}\n")
    names=sorted(by[fld],key=lambda p:R.P[p][2])
    cur=None
    for p in names:
        e=R.era(R.P[p][2])
        if e!=cur: cur=e; out.append(f"\n### {ERA[e]}\n")
        rs=sorted(by[fld][p],key=lambda r:-r["quality_score"])
        best=rs[0]
        out.append(f"**{p}** ({R.P[p][1]}), {R.P[p][3]} — {len(rs)} image{'s' if len(rs)>1 else ''}, best {best['quality_score']:g}: {L(best)}\n")
    out+=["","| Person | Years | Score | Class | Subject | Login | File |","|---|---|---|---|---|---|---|"]
    for p in names:
        for r in sorted(by[fld][p],key=lambda r:-r["quality_score"]):
            out.append(f"| {p} | {R.P[p][1]} | {r['quality_score']:g} | {r['class']} | {r['subject'].replace('|','/')} | {r['login_screen_fit']} | {L(r)} |")
have={p for v in by.values() for p in v}
missing=[p for p in R.P if p not in have]
out.append("\n## Gaps\n\nNo public-domain or CC0 portrait was found for: "+", ".join(sorted(missing,key=lambda p:R.P[p][2]))+". Most of these exist only as CC BY or CC BY-SA photographs of busts or statues, or as in-copyright images, so they were left out to keep the library permissively licensed. The Met and the Smithsonian open-access sets hold almost no portraits of mathematicians or composers, which is why those two fields are thinner. The Smithsonian Libraries scientist portraits are not CC0 image records in the bulk data, so they were not usable.\n")
open(ROOT+"/PEOPLE_GALLERY.md","w",encoding="utf-8").write("\n".join(out)+"\n")
print("people doc",n,persons,len(missing))
