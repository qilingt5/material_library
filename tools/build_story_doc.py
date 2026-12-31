"""STORY_WORLDS.md: the library arranged as infinite-flow story worlds, with roles."""
import json, collections, os
ROOT="/home/user/material_library"; A=ROOT+"/assets"
rows=json.load(open(A+"/catalog.json"))
WORLDS=[("greek-academy","Greek academy","Ancient Greek objects and sites, the Greek myths set, later works about its thinkers, and portraits of Greek figures."),
 ("courtroom","Courtroom","Justice figures, law-givers, courts, founding documents."),
 ("battlefield","Battlefield","Battle prints, war photographs, camps, medals and posters."),
 ("mathematics-maze","Mathematics maze","Instruments, calculating machines, geometric models and mathematicians."),
 ("laboratory","Laboratory","Scientists and their apparatus."),
 ("library","Library","Writers and poets, and the perspectives set: early workshops, offices, safety posters, thinkers and reformers."),
 ("concert-hall","Concert hall","Composers and musicians."),
 ("trading-floor","Trading floor","Money, banks, exchanges, insurance and the people who ran them."),
 ("street-scene","Street scene","Hip-hop culture (graffiti and murals, DJ gear, event flyers, fashion) and the detective set: foggy streets, hansom cabs, night scenes and portraits of detectives and rogues."),
 ("china-through-the-ages","China through the ages","The set after Qian Mu's Outline of National History: bronzes, stone classics, cave temples, the Tang capital, Song scholars, canals and the Qing court, in eight periods."),
 ("old-china","Old China","The pre-modern China set: rice fields, looms, markets, courtyards, teahouses, studies, festivals and rivers, from the Han to the late Qing."),
 ("winter-festival","Winter festival","Christmas artworks: nativity scenes, Santa, cards, winter landscapes and celebrations."),
 ("painted-world","Painted world","Paintings, prints and drawings to step into."),
 ("modern-world","Modern world","Photographs of our own time: streets, buildings, rooms, workshops, ships, trains, power and food."),
 ("wilderness","Wilderness","Plants, landscapes, skies and animals.")]
ROLES=["character","creature","backdrop","prop","hazard"]
def L(r): return f"[`{os.path.basename(r['file'])[:40]}`](assets/{r['file']})"
def note(r):
    n=[]
    tg=" ".join(r["tags"]) if not isinstance(r["tags"],str) else r["tags"]
    if "sensitive-content" in tg or "casualties" in tg: n.append("sensitive")
    if "nudity" in tg: n.append("nudity")
    if "museum-label" in tg or "scan-target" in tg or "color-chart" in tg: n.append("crop first")
    return ", ".join(n)
by=collections.defaultdict(lambda:collections.defaultdict(list))
for r in rows: by[r["story_world"]][r["story_role"]].append(r)
out=["# Story worlds for infinite-flow narratives\n",
"Every asset has a `story_world` (the instance it belongs to) and a `story_role`, in `assets/catalog.csv`, `assets/catalog.json` and `assets/story_tags.jsonl`. The corporate-culture fields are unchanged.\n",
"| Role | Meaning |\n|---|---|\n| character | a person or figure who can appear and speak: portraits, busts, figures |\n| creature | a living animal: companion, guide or threat |\n| backdrop | a scene or place to set the action in |\n| prop | an object, document, artifact, plant detail or item to find or use |\n| hazard | dangerous terrain or weather: swamp, desert, cliff, storm |\n",
"The tags are assigned by rules (`tools/story_tags.py`) from each image's domain, form, tags and shape, and were only spot-checked. Change them freely.\n",
"## Coverage\n","| World | "+" | ".join(ROLES)+" | Total |","|---|"+"---|"*(len(ROLES)+1)]
for k,lab,_ in WORLDS:
    out.append(f"| {lab} (`{k}`) | "+" | ".join(str(len(by[k][x])) for x in ROLES)+f" | {sum(len(v) for v in by[k].values())} |")
for k,lab,desc in WORLDS:
    out.append(f"\n## {lab}\n\n{desc}\n")
    for role in ROLES:
        rs=sorted(by[k][role],key=lambda r:(bool(note(r)),-r["quality_score"],-r["megapixels"],r["file"]))[:6]
        if not rs: continue
        out.append(f"\n**{role}** (top {len(rs)} of {len(by[k][role])})\n\n| File | Subject | Score | Note |\n|---|---|---|---|")
        for r in rs: out.append(f"| {L(r)} | {r['subject'].replace('|','/')} | {r['quality_score']:g} | {note(r)} |")
open(ROOT+"/STORY_WORLDS.md","w").write("\n".join(out)+"\n")
print("ok",len(rows),sum(1 for r in rows if r["story_world"] and r["story_role"]))
