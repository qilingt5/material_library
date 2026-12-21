"""ART_GALLERY.md: paintings, prints and drawings by movement, with night-sky and storm highlights."""
import json, collections, os, re
ROOT="/home/user/material_library"; A=ROOT+"/assets"
rows=[r for r in json.load(open(A+"/catalog.json")) if r["domain"]=="art"]
ORDER=[("old-masters","Old masters (c. 1600–1790)"),("neoclassicism","Neoclassicism"),("romanticism","Romanticism"),
 ("realism","Realism"),("american-landscape-and-realism","American landscape and realism"),("ukiyo-e","Ukiyo-e and Japanese painting"),
 ("impressionism","Impressionism"),("post-impressionism","Post-impressionism"),("symbolism","Symbolism and fin de siècle"),("chinese-painting","Chinese painting")]
def L(r): return f"[`{os.path.basename(r['file'])[:44]}`](assets/{r['file']})"
def title(r): return r["subject"]
def yr(r):
    m=re.search(r"\d{4}",r.get("date_text","") or ""); return int(m.group()) if m else 9999
def genre(r): return r["class"].split("/")[-1] if r["class"] else ""
rows=[r for r in rows if r["category"] in dict(ORDER)]
n=len(rows); tier=collections.Counter(r["quality_tier"] for r in rows)
out=["# Art gallery: paintings, prints and drawings\n",
f"**{n} artworks**, tiers A/B/C = {tier['A']}/{tier['B']}/{tier['C']}. Public-domain paintings, prints and drawings, grouped by movement, for corporate-culture visuals (login backgrounds, section openers, animated sequences). Most come from **The Metropolitan Museum of Art Open Access** (CC0 1.0). **The Starry Night** and **Starry Night Over the Rhône** are public-domain Wikimedia Commons files (the artist died in 1890).\n",
"Each artwork has a 1–10 visual score, a feature description, a genre class (`art/<movement>/<genre>`, for example `art/post-impressionism/nocturne`) and the usual culture-use fields. `login_screen_fit = secondary` marks a wide, sharp, clean painting (score 8.5 or more) that works as a **login-screen or sequence backdrop**; these are not portraits. Works with nudity, scan colour bars or near-duplicate impressions are flagged in `culture_note` and excluded from that list.\n",
"## Overview\n","| Movement | Images | Mean score | Backdrop picks |","|---|---|---|---|"]
for k,lab in ORDER:
    rs=[r for r in rows if r["category"]==k]
    if rs: out.append(f"| {lab} | {len(rs)} | {sum(r['quality_score'] for r in rs)/len(rs):.1f} | {sum(1 for r in rs if r['login_screen_fit']=='secondary')} |")
def table(rs,limit=None,extra=None):
    out.append("\n| File | Work | Artist | Date | Score | Genre |\n|---|---|---|---|---|---|")
    for r in rs[:limit]: out.append(f"| {L(r)} | {title(r)} | {r['artist'] or r['author']} | {r['date_text']} | {r['quality_score']:g} | {genre(r)} |")
night=sorted([r for r in rows if genre(r)=="nocturne"],key=lambda r:(-r["quality_score"],r["file"]))
out.append("\n## Night skies and nocturnes\n\nStars, moonlight, dusk and lamp-lit scenes: useful for innovation, contemplation or end-of-day openers and dark-mode login backgrounds.\n")
table(night,16)
storm=sorted([r for r in rows if r["terrain_hazard"]],key=lambda r:(-r["quality_score"],r["file"]))
out.append("\n## Storm, sea and risk scenes\n\nWaves, rain, wind, eruptions and shipwrecks. Following the hazard rule for terrain such as mires and swamps, these also carry the `risk-management` and `market-conditions` scenarios and `terrain_hazard = storm-conditions` (an extension of the original rule; the original swamp and mire assets are under `plants/` and `animals/`).\n")
table(storm,16)
back=sorted([r for r in rows if r["login_screen_fit"]=="secondary"],key=lambda r:(-r["quality_score"],-r["megapixels"]))
out.append(f"\n## Login-screen and sequence backdrops ({len(back)})\n\nTop picks; filter `login_screen_fit=secondary` and `domain=art` in `assets/catalog.csv` for the full list.\n")
table(back,24)
greek=[r for r in rows if re.search(r"greek-myth|greek-theme|icarus|apollo|theseus|virgil|troy|pandora",r["tags"] if isinstance(r["tags"],str) else " ".join(r["tags"]),re.I)]
if greek:
    out.append("\n## Greek and classical subjects in later art\n")
    table(sorted(greek,key=lambda r:-r["quality_score"]))
for k,lab in ORDER:
    rs=[r for r in rows if r["category"]==k]
    if not rs: continue
    out.append(f"\n## {lab}\n")
    by=collections.defaultdict(list)
    for r in rs: by[r["artist"] or r["author"]].append(r)
    for artist in sorted(by,key=lambda a:min(yr(r) for r in by[a])):
        l=sorted(by[artist],key=lambda r:(yr(r),-r["quality_score"]))
        yrs=l[0]["artist_years"]
        out.append(f"\n### {artist}" + (f" ({yrs})" if yrs else "")+f" — {len(l)} images\n")
        table(l)
open(ROOT+"/ART_GALLERY.md","w",encoding="utf-8").write("\n".join(out)+"\n")
print(n)
