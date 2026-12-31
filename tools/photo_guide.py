"""Write PHOTOGRAPHY_KIT.md from the manifest, the annotations and kit.json.
usage: python tools/photo_guide.py      (run after photo_import.py, photo_boards.py and photo_kit.py)"""
import collections, json, os, re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=ROOT+"/assets"; K="assets/photo_kit/"
CATS=[("landscapes","Landscapes","Mountains, desert, coast, swamp, fields"),("skies-and-weather","Skies and weather","Storm, fog, snow, sunset"),("cities","Cities","Skylines, light trails, small towns"),("architecture","Architecture","Towers, lighthouses, bridges, barns"),("interiors","Interiors","Kitchens, stairs, libraries, lobbies"),("food-and-drink","Food and drink","Markets, baking, wine, cheese"),
("objects","Objects","Tools, leather, clocks, close details"),("materials","Materials","Stone, tile, metal, ice"),("people-at-work","People at work","Craft, harvest, workshops"),("transport","Transport","Boats, trucks, trains, open road"),("industry-and-energy","Industry and energy","Wind, oil, dams, factories"),("science-and-technology","Science and technology","Telescopes, spacecraft, laboratories")]
NEED=[("A login or title background","a picture tagged `text-space`: one part stays calm for words ([list](#with-room-for-words))"),("A background for a product or a screenshot","a [stage](#stages)"),("Light and shade on a flat background","a [shadow layer](#shadows), mode `multiply`"),("To make a clean picture feel like film","`grain-fine`, `leak-amber` or `film-dust` from the [overlays](#overlays)"),("To brief a photographer","the [lighting set-ups](#lighting): each has a picture and a plan"),("To explain aperture or focal length","the [lens comparison](#lens)"),("A colour palette from real light","the [mood boards](#mood-boards)"),("One picture in the style of an art movement","any photograph with the [filters](filters/README.md)")]
def main():
    ann={a["file"]:a for a in map(json.loads,open(A+"/annotations.jsonl"))}; R=[r for r in map(json.loads,open(A+"/manifest.jsonl")) if r["group"]=="photo"]; by=collections.defaultdict(list); kit=json.load(open(A+"/photo_kit/kit.json")); pal=json.load(open(A+"/photo_kit/boards/palettes.json"))
    for r in sorted(R,key=lambda r:-ann[r["file"]]["score"]): by[r["subject"]].append(r)
    name=lambda r: ann[r["file"]]["subject"]; link=lambda r,w=0: f"[{name(r)}](assets/{r['file']})"; pic=lambda f,alt: f"![{alt}]({f})"
    o=["# Realistic photography","",f"{len(R)} real photographs in {len(by)} subjects, and an original kit for working with photographs: {len(kit['lighting'])} lighting set-ups with plans, {len(kit['lens'])} lens comparisons, {len(kit['stages'])} stages, {len(kit['shadows'])} shadow layers, {len(kit['overlays'])} overlays and {len(pal)} mood boards.","",
    pic(K+"boards/storm-light.jpg","Mood board: storm light"),"",
    "**Two kinds of picture, kept apart.** Everything in [`assets/photo/`](assets/photo/) is a photograph of a real place or thing. Everything in [`assets/photo_kit/`](assets/photo_kit/) was made with a computer: the lighting, lens, stage and shadow pictures are 3D renders. Do not present a render as a photograph.","",
    "## Pick by need","","| You need | Start with |","|---|---|"]+[f"| {a} | {b} |" for a,b in NEED]+["","## The photographs","",
    "All are by Carol M. Highsmith, from her archive at the Library of Congress (1980 to today). Titles, dates and places come from the Library of Congress record of each picture, and the full record is in [`ATTRIBUTION.md`](assets/ATTRIBUTION.md). The short names below are ours.","","| Subject | Pictures | What is there |","|---|---|---|"]
    o+=[f"| [{t}](#{re.sub(r'[^a-z0-9]+','-',t.lower())}) | {len(by[c])} | {d} |" for c,t,d in CATS if by[c]]
    for c,t,d in CATS:
        if not by[c]: continue
        wide=[r for r in by[c] if r["width"]>r["height"]*1.2]; top=(wide+[r for r in by[c] if r not in wide])[:3]; rest=[r for r in by[c] if r not in top]
        o+=["",f"### {t}","","| "+" | ".join(pic("assets/"+r["file"],name(r)) for r in top)+" |","|"+"---|"*len(top),"| "+" | ".join(link(r) for r in top)+" |",""]
        if rest: o+=["<details><summary>"+f"{len(rest)} more</summary>",""]+[f"- {link(r)}. {ann[r['file']]['features']}." for r in rest]+["","</details>"]
    T=[r for r in R if "text-space" in ann[r["file"]]["tags"]]; o+=["","## With room for words","",f"{len(T)} pictures have a calm area. The [layout tool](filters/README.md) can find it and check the contrast.",""]+[f"- {link(r)}" for r in T]
    o+=["","## Lighting","","The same still life in twelve kinds of light. Each picture has a plan seen from above, with the camera, the lights and the reflectors.",""]
    for e in kit["lighting"]: o+=[f"### {e['title']}","",f"| {pic(K+e['file'],e['title'])} | {pic(K+e['plan'],'Plan: '+e['title'])} |","|---|---|","",e["use"],""]
    L=kit["lens"]; ap=[e for e in L if "aperture" in e["file"]]; ap.sort(key=lambda e: float(re.search(r"f/([\d.]+)",e["title"]).group(1))); fo=sorted((e for e in L if "focal" in e["file"]),key=lambda e:int(re.match(r"\d+",e["title"]).group()))
    row=lambda E: ["| "+" | ".join(pic(K+e["file"],e["title"]) for e in E)+" |","|"+"---|"*len(E),"| "+" | ".join(e["title"] for e in E)+" |",""]
    o+=["## Lens","","**Aperture.** A low number (f/1.4) blurs everything but the subject. A high number (f/16) keeps it all sharp.",""]+row(ap)+["**Focal length.** The camera steps back as the lens gets longer, so the subject keeps its size. What changes is the background: 24 mm shows a lot of it and pushes it away, 135 mm shows a little and pulls it close.",""]+row(fo)
    o+=["## Stages","","Empty sets for a product, a device or a title. Put your object on the plinth and match its light to the direction of the shadows.",""]
    for i in range(0,len(kit["stages"]),3): o+=row(kit["stages"][i:i+3])
    o+=["## Shadows","","White pictures with one shadow. Lay them over a flat colour or a photograph with the mode `multiply`.",""]
    for i in range(0,len(kit["shadows"]),4): o+=row(kit["shadows"][i:i+4])
    o+=["## Overlays","","| Name | What it is | Mode | Strength |","|---|---|---|---|"]+[f"| [`{os.path.basename(e['file'])[:-4]}`]({K+e['file']}) | {e['title']} | `{e['blend']}` | {e['strength']} |" for e in kit["overlays"]]
    o+=["","Lay one or more over a picture:","","```bash",f"node tools/photo_layer.mjs assets/{by['interiors'][0]['file']} out.jpg rays-window:0.6 motes grain-fine","```","","The number after the colon is the strength. In your own code, use `blend()` from [`filters/compose.js`](filters/compose.js) with the mode in the table.",""]
    if os.path.exists(A+"/photo_kit/boards/overlay-demo.jpg"): o+=[pic(K+"boards/overlay-demo.jpg","Four photographs before and after overlays"),""]
    o+=["## Mood boards","","Five photographs, six colours measured from them, and a light and overlays that go with them.",""]
    for e in kit["boards"]:
        n=os.path.basename(e["file"])[:-4]
        if n in pal: o+=[pic(K+e["file"],"Mood board: "+e["title"]),"",f"**{e['title'].capitalize()}:** "+" ".join(f"`{c}`" for c in pal[n]),""]
    o+=["## Rights","","- **Photographs:** the Library of Congress lists the Highsmith archive with \"No known restrictions on publication\". Keep the credit line: *Photographs in the Carol M. Highsmith Archive, Library of Congress, Prints and Photographs Division*.",
    "- **People:** a few pictures show people (tag `people`). There is no model release, so do not use them to suggest that someone supports a product.","- **Brands and buildings:** pictures with a readable sign or brand have the tag `brand`. Trademarks stay with their owners. Do not use them to suggest a partnership.","- **Kit:** original work for this library, free to use (CC0).","","## What is missing","",
    f"- Nearly all pictures are from the United States, and all are by one photographer. The set shows American places well and the rest of the world hardly at all.","- There are no close portraits, because we have no model releases.","- Work and modern laboratories are thin: the archive has few pictures of them that do not show faces.","- Files are 2048 px on the long side. The Library of Congress keeps much larger scans: follow the source link of a picture for print work.","",
    "## Rebuild","","```bash","python tools/photo_plans.py assets/photo_kit/plans && python tools/photo_overlays.py assets/photo_kit/overlays && python tools/photo_scenes.py assets/photo_kit","```","","```bash","python tools/photo_boards.py && python tools/photo_kit.py && python tools/photo_boards.py demo && python tools/photo_guide.py","```","","The renders need `mitsuba` and `pyoidn`, and are slow without a graphics card.",""]
    s="\n".join(o); s=re.sub(r"\n{3,}","\n\n",s); open(ROOT+"/PHOTOGRAPHY_KIT.md","w").write(s)
    miss=[p for p in re.findall(r"\]\(([^)#h][^)#]*)\)",s) if not os.path.exists(ROOT+"/"+p)]; anchors={re.sub(r"[^a-z0-9 -]","",h.lower()).replace(" ","-") for h in re.findall(r"^#+ (.+)$",s,re.M)}; bad=[a for a in re.findall(r"\]\(#([^)]+)\)",s) if a not in anchors]
    print(len(s),"characters; missing files:",miss,"missing anchors:",bad)
if __name__=="__main__": main()
