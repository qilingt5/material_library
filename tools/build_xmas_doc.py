"""CHRISTMAS_KIT.md: guide to the original Christmas designs and the historical Christmas images."""
import json, collections, os
ROOT="/home/user/material_library"; A=ROOT+"/assets"
K=json.load(open(A+"/christmas_kit/kit.json")); rows=[r for r in json.load(open(A+"/catalog.json")) if r["domain"]=="christmas"]
def L(p,t=None): return f"[{t or os.path.basename(p)}](assets/christmas_kit/{p})"
T=lambda t:[r for r in K if r["type"]==t]
o=["# Christmas asset collection\n",
f"Two parts: **{len(K)} original designs** in `assets/christmas_kit/` and **{len(rows)} historical artworks** in `assets/christmas/`.\n",
"## Original designs\n",
"Drawn for this library by code (`tools/xmas_kit.py`). Each is an SVG, with a WebP export for tools that need a raster image. They contain no third-party artwork. Lettering is converted to outlines from the Great Vibes and Cormorant Garamond fonts (SIL Open Font License), so no font needs installing. Values and suggested use for each file are in `assets/christmas_kit/kit.json`.\n",
"| Type | Files | Size | Notes |\n|---|---|---|---|",
f"| Elements | {len(T('elements'))} | 1000 × 1000 (WebP 900) | transparent layers: baubles, trees, wreaths, plants, gifts, objects, snowflakes |",
f"| Login backgrounds | {len(T('scenes'))} | 1920 × 1080 and 1080 × 1920 | {len(T('scenes'))//2} scenes; desktop keeps the left side calm for a form, mobile the lower part |",
f"| Greeting cards | {len(T('cards'))} | 1500 × 2100 (WebP 1200 × 1680) | with greetings |",
f"| Wrapping patterns | {len(T('patterns'))} | 800 × 800 | seamless tiles |",
f"| Animated loops | {len(T('loops'))} | 1920 × 1080 SVG, 960 × 540 WebP | the WebP is an 8-second loop at 10 frames a second |\n",
"Decorated trees, wreaths and botanicals are detailed vector files; use the WebP where rendering speed matters.\n","### Login backgrounds\n","| Scene | Desktop | Mobile |\n|---|---|---|"]
for r in T("scenes"):
    if r["form"]=="desktop": o.append(f"| {r['description']} | {L(r['webp'],'desktop')} | {L(r['webp'].replace('--desktop','--mobile'),'mobile')} |")
o+=["\n### Cards\n"]+[f"- {L(r['webp'],r['name'])}: {r['description'].split(': ',1)[-1]}" for r in T("cards")]
o+=["\n### Loops\n"]+[f"- {L(r['webp'],r['name'])}: {r['description']} ({L(r['file'],'SVG')})" for r in T("loops")]
cnt=collections.Counter(r["category"] for r in rows)
o+=["\n## Historical artworks\n",
"From The Met, the Cleveland Museum of Art and Smithsonian Open Access (CC0), Wellcome Collection (public domain) and the Library of Congress (*no known restrictions on publication*, which is not a CC0 dedication). None needs an API key. Each image has a score, description and culture tags in `assets/catalog.csv`.\n",
"| Theme | Images | Best image |\n|---|---|---|"]
for k,n in cnt.most_common():
    b=max((r for r in rows if r["category"]==k),key=lambda r:(r["quality_score"],r["file"]))
    o.append(f"| {k} | {n} | [{os.path.basename(b['file'])[:44]}](assets/{b['file']}) ({b['quality_score']}) |")
o+=["\n## Before you use them\n",
"- **Audience:** nativity and Saint Nicholas images are religious. For a mixed audience, the winter scenes and most original designs are neutral.",
"- **Size:** some Smithsonian, Library of Congress and Wellcome images are small or have mounts, frames or colour bars. The catalog notes flag the ones to crop.",
"- **Left out:** modern characters and films, mid-century designer cards that may still be in copyright, and period items with racist caricature."]
open(ROOT+"/CHRISTMAS_KIT.md","w").write("\n".join(o)+"\n"); print(len(K),len(rows),dict(cnt))
