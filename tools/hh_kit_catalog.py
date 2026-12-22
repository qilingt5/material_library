"""assets/hiphop_kit/kit.json + kit.csv and HIPHOP_KIT.md from the cutout and generator indexes."""
import json, csv, os, collections
from PIL import Image
ROOT="/home/user/material_library"; A=ROOT+"/assets"; K=A+"/hiphop_kit"
man={json.loads(l)["file"]:json.loads(l) for l in open(A+"/manifest.jsonl")}
rows=[]
for c in json.load(open(K+"/.cutouts.json")):
    for folder,label,feat,use in (("cutouts","cutout","Object photograph with transparent background","place on any backdrop; animate"),
                                  ("stickers","sticker","Die-cut sticker: white border and soft shadow","collage layouts, badges, slides")):
        f=f"{folder}/{c['stem']}.webp"; w,h=Image.open(f"{K}/{f}").size
        rows.append(dict(file=f,category=folder,subject=f"{c['subject']} ({label})",features=feat,tags=[folder[:-1],c["category"],"photo-real"],use=use,width=w,height=h,
            quality_score=c["score"],origin="photo-derived",license="CC0 1.0 (Smithsonian photograph)",source=c["source"],
            note="shows a real artist's or brand's item: check publicity and trademark rights before promotional use"))
for g in json.load(open(K+"/.generated.json")):
    note="uses an object photograph: check publicity and trademark rights before promotional use" if g["origin"]=="composite" else ""
    rows.append(dict(g,quality_score="",note=note))
for r in rows:
    r["culture_values"]={"cutouts":["creativity-and-arts","heritage-and-tradition"],"stickers":["creativity-and-arts","teamwork-and-community"],
        "compositions":["creativity-and-arts","freedom-and-ambition"],"backdrops":["creativity-and-arts"]}.get(r["category"],["creativity-and-arts","dialogue-and-collaboration"])
assert all(os.path.exists(f"{K}/{r['file']}") for r in rows)
json.dump(rows,open(K+"/kit.json","w"),indent=1)
with open(K+"/kit.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader()
    for r in rows: w.writerow({k:";".join(v) if isinstance(v,list) else v for k,v in r.items()})
cnt=collections.Counter(r["category"] for r in rows)
desc={"cutouts":"Real objects on transparent backgrounds (turntables, boomboxes, samplers, sneakers, hats, jackets)","stickers":"The same objects as die-cut stickers",
"splats":"Paint splats with dots and drips","drips":"Dripping paint bands for headers","strokes":"Spray underlines, loops, waves, zigzags and slashes","icons":"Crowns, stars, bolts, arrows, hearts, bubbles and more",
"tags":"Spray tags and block-letter pieces","labels":"Torn-paper labels and tape","props":"Vinyl records, spray cans and mixtape cassettes (drawn by code)","backdrops":"Brick, concrete, sprayed-wall and halftone backgrounds, 1920×1080",
"compositions":"Ready login and title layouts: 20 landscape, 10 mobile"}
out=[f"# Hip-hop element kit\n\n**{len(rows)} assets** in `assets/hiphop_kit/`, with one shared visual style. Metadata is in `kit.json` and `kit.csv`. The source photographs are catalogued separately in `assets/catalog.csv` (domain `hiphop`).\n",
"## Contents\n\n| Folder | Assets | What it holds |\n|---|---|---|"]
out+=[f"| `{k}/` | {cnt[k]} | {desc[k]} |" for k in desc]
out+=["\n## Style\n\n| Colour | Hex |\n|---|---|\n| Ink | `#101014` |\n| Paper | `#F2EFE6` |\n| Acid lime | `#C8F31D` |\n| Magenta | `#FF2E88` |\n| Cyan | `#12C8F5` |\n| Orange | `#FF6A13` |\n| Violet | `#7A3CF0` |\n",
"- **Look:** dark, textured grounds; one or two accent colours per layout; real objects as die-cut stickers over spray paint.",
"- **Fonts:** Sedgwick Ave Display, Bungee, Anton and Permanent Marker (Google Fonts, open licences). The images carry the rendered lettering; the font files are not in the repository.",
"- **Login screens:** landscape layouts keep the left side clear apart from the lettering and label; mobile layouts keep the lower third mostly clear. Move or omit the lettering by rebuilding from the separate elements.\n",
"## Rebuild\n\n```bash\npython3 tools/hh_cutout.py isnet-general-use.onnx   # model: github.com/danielgatis/rembg, release v0.0.0\npython3 tools/hh_kit.py /tmp/fontcache\npython3 tools/hh_kit_catalog.py\n```\n",
"## Before you use it\n\n- **Real items:** cutouts, stickers and layouts show objects owned or used by named artists, some with brand marks. CC0 covers the photograph, not publicity or trademark rights.\n- **Generated elements:** splats, lettering, props and backdrops were drawn by code for this library and contain no third-party image content.\n- **Props are illustrations:** the spray cans, records and cassettes are shaded drawings with invented labels, not photographs.\n"]
open(ROOT+"/HIPHOP_KIT.md","w").write("\n".join(out))
print(len(rows),dict(cnt))
