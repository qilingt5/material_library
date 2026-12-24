"""AI_GEOMETRY_KIT.md: guide to the AI and geometry assets. Run after build_catalog.py and aigeo_kit.py."""
import json, collections
ROOT="/home/user/material_library"; A=ROOT+"/assets"
rows=json.load(open(A+"/catalog.json")); K={k:json.load(open(f"{A}/{k}_kit/kit.json")) for k in ("ai","geometry")}
def img(p,w=280): return f'<img src="assets/{p}" width="{w}">'
L=["# Artificial intelligence and geometric mathematics","",
 "Two kinds of asset for each topic: **historical images** from keyless open collections, and **original SVG artwork** drawn by `tools/aigeo_kit.py`.","",
 "| Topic | Historical images | Original SVG files |","|---|---|---|"]
for k,n in (("ai","Artificial intelligence"),("geometry","Geometric mathematics")):
    L.append(f"| {n} | {sum(r['domain']==k for r in rows)} in `assets/{k}/` | {len(K[k])} in `assets/{k}_kit/` |")
L+=["","## Preview","",
 " ".join(img(p) for p in ("ai_kit/desktop/neural-network--ink.svg","geometry_kit/desktop/icosahedron--ink.svg")),"",
 " ".join(img(p) for p in ("ai_kit/loops/network-signals--ink.svg","geometry_kit/loops/spin-truncated-icosahedron--blueprint.svg")),"",
 "## Kit folders","","| Folder | What it holds |","|---|---|",
 "| `elements/` | Transparent 1000x1000 layers, each in a version for dark (`--ink`) and light (`--paper`) backgrounds |",
 "| `desktop/` | 1920x1080 login backgrounds: art on the right, left side free for a form |",
 "| `mobile/` | 1080x1920 backgrounds: art on top, form at the bottom |",
 "| `loops/` | Animated 1920x1080 SVG that plays in a browser with no script |","",
 "Four colour themes are used: `ink`, `paper`, `lime` and `blueprint`. `kit.json` and `kit.csv` in each kit list every file with its culture values and suggested use.","",
 "## Before you use them","",
 "- **AI artwork is illustrative.** The networks, attention pattern, clusters and curves are drawn to explain ideas. They are not output from a real model.",
 "- **Geometry** solids, constructions and fractals are computed from their definitions. Solids are shown in parallel projection.",
 "- **Historical AI images** show automata, calculating machines, computers and robots up to recent decades. There is no photography of present-day AI systems.",
 "- **Rights:** the SVG artwork is original to this project and includes no third-party material. Historical images keep their source licence, listed in `assets/catalog.csv`; Library of Congress items state *no known restrictions*, which is not a CC0 dedication.",
 "- **Using SVG:** for tools that need pixels, open the file in a browser or convert it at any size. The `filters/` modules work once it is drawn to a canvas.",""]
for k,n in (("ai","AI motifs"),("geometry","Geometry motifs")):
    L+=[f"## {n}","","| Name | Topic | Description | Culture values |","|---|---|---|---|"]
    seen=set()
    for r in K[k]:
        if r["type"] in("elements","loops") and r["name"] not in seen:
            seen.add(r["name"]); L.append(f"| `{r['name']}`{' (animated)' if r['type']=='loops' else ''} | {r['topic'] if r['type']=='elements' else 'loop'} | {r['description']} | {', '.join(r['culture_values'])} |")
    L.append("")
L.append("Historical images are listed by theme in `TOPICS_GALLERY.md`.")
open(ROOT+"/AI_GEOMETRY_KIT.md","w").write("\n".join(L)+"\n"); print("ok")
