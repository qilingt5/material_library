"""CULTURE_USAGE.md: where each asset can be used in corporate-culture visuals."""
import json, collections
from culture_tags import VALUES, PHASE, PEOPLE_PHASE, PEOPLE_FIELD
R="/home/user/material_library"; A=R+"/assets"
rows=json.load(open(A+"/catalog.json"))
def L(r): return f"[`{r['file'].split('/')[-1][:48]}`](assets/{r['file']})"
out=["# Corporate-culture usage guide\n",
"These images are stock material for **corporate-culture visuals** shown in static or animated sequences (for example a login screen). Every asset carries metadata saying **where in the corporate culture it can be applied**; see `assets/catalog.csv` columns `culture_values`, `applications`, `scenarios`, `history_phase`, `login_screen_fit`, `orientation`, `aspect_ratio`, `animation_fit`, `terrain_hazard`, `culture_note` (also in `assets/culture_tags.jsonl`).\n",
"The tags are rule-generated from each image's class, subject, features and tags (`tools/culture_tags.py`) and spot-checked by viewing; they are suggestions for designers, not approved brand guidance.\n",
"## Scenarios\n",
"| Scenario | Meaning | Assets |","|---|---|---|"]
sc=collections.Counter(r["scenarios"] for r in rows)
out.append(f"| `corporate-culture` | Default: values, history, onboarding, recognition, internal communications | {sc.get('corporate-culture',0)} |")
out.append(f"| `risk-management;market-conditions` | Depicts hazardous terrain (mire, swamp, desert, precipitous cliff in fog, dangerous wetland wildlife): use for risk-management and market-condition scenes, such as risk dashboards, volatility reports and scenario planning | {sc.get('risk-management;market-conditions',0)} |")
out+=["\n## Culture values and where they apply\n","| Value | Typical applications | Assets |","|---|---|---|"]
cv=collections.Counter(v for r in rows for v in r["culture_values"].split(";") if v)
for v,apps in VALUES.items(): out.append(f"| `{v}` | {', '.join(apps)} | {cv.get(v,0)} |")
out.append("\n## Login-screen visuals: ancient Greek humanistic portraits\n")
out.append("`login_screen_fit = primary` marks a humanistic portrait, bust, herm or philosopher scene scoring 7 or more and at least 1200 px on its long edge; `candidate` is a smaller or weaker match. `orientation`/`aspect_ratio` tell which layout fits: portrait images suit a side panel or centred card, landscape images a full-bleed background or slow pan (Ken Burns). Roman-period items outside the Greek theme are excluded.\n")
prim=sorted([r for r in rows if r["login_screen_fit"]=="primary"],key=lambda r:(-r["quality_score"],-r["megapixels"]))
out+=["| Score | Orientation | Subject | Values | File |","|---|---|---|---|---|"]
for r in prim: out.append(f"| {r['quality_score']:g} | {r['orientation']} ({r['aspect_ratio']}) | {r['subject'].replace('|','/')} | {', '.join(r['culture_values'].split(';')[:3])} | {L(r)} |")
cand=[r for r in rows if r["login_screen_fit"]=="candidate"]
if cand:
    out.append("\n**Candidates** (smaller or weaker): "+"; ".join(f"{r['subject'].split(' (')[0]}" for r in cand)+"\n")
sec=[r for r in rows if r["login_screen_fit"]=="secondary"]
out.append(f"\n`secondary` ({len(sec)} assets): human-figure statues and statuettes (kouroi, Tanagra figures, athletes) that work as supporting login or banner art; filter `login_screen_fit=secondary` in the CSV.\n")
out.append("\n## Risk-management and market-condition scenes (hazardous terrain)\n")
haz=sorted([r for r in rows if r["terrain_hazard"]],key=lambda r:-r["quality_score"])
out+=["| Score | Terrain hazard | Subject | Suggested use | File |","|---|---|---|---|---|"]
for r in haz: out.append(f"| {r['quality_score']:g} | {r['terrain_hazard']} | {r['subject'].replace('|','/')} | risk dashboard, volatility report, scenario planning | {L(r)} |")
mire=[r for r in haz if r["terrain_hazard"] in("swamp","mire","bog","marsh","quicksand","wetland")]
out.append(f"\nImages of a true swamp, mire or bog: **{len(mire)}**. Some images show marsh plants (for example a marsh geranium or marsh cinquefoil) but not the terrain; these are tagged as ordinary culture assets, not hazards. Add swamp/mire scenes when sourced.\n")

art_rows=[r for r in rows if r["domain"]=="art" and r["category"]!="painting"]
out.append("\n## Artworks: paintings, prints and drawings\n")
out.append(f"`assets/art/` holds **{len(art_rows)}** public-domain artworks by movement (see `ART_GALLERY.md`). Art is mapped by genre and tags rather than by person: landscapes feed sustainability and growth, port and city scenes feed trade and value, nocturnes and star skies feed innovation and contemplation, storm scenes feed risk and resilience. Each movement maps to a company-history phase (`ART_PHASE` in `tools/culture_tags.py`), from old masters (institutions and craft) to post-impressionism and symbolism (individual vision and legacy). Humanistic portraits remain the primary login visuals; **wide, sharp paintings are marked `login_screen_fit = secondary` and suit a full-bleed backdrop or a slow pan** (nudity, scan colour bars and duplicate impressions are excluded and flagged in `culture_note`). Storm, sea and rain scenes carry `terrain_hazard = storm-conditions` with the `risk-management` and `market-conditions` scenarios as an extension of the swamp rule.\n")
bk=sorted([r for r in art_rows if r["login_screen_fit"]=="secondary"],key=lambda r:(-r["quality_score"],-r["megapixels"]))
out+=["| Score | Work | Artist | Orientation | File |","|---|---|---|---|---|"]
for r in bk[:20]: out.append(f"| {r['quality_score']:g} | {r['subject'].replace('|','/')} | {r['artist']} | {r['orientation']} | {L(r)} |")
out.append("\n## Historical figures: mathematicians, scientists, writers, musicians\n")
out.append("Portraits in `assets/people/` follow the same metadata. Each field maps to default values (`PEOPLE_FIELD` in `tools/culture_tags.py`) and each era to a company-history phase, so a sequence can walk from antiquity to the modern day:\n")
out+=["| Field | Default culture values | Typical use |","|---|---|---|"]
use={"mathematicians":"trust, rigour and first-principles messaging; analytics and finance slides","scientists":"innovation programme, R&D page, learning portal, resilience stories","writers":"storytelling, brand voice, culture and events pages, values pages","musicians":"events, team and community pages, recognition, celebration sequences"}
for k,v in PEOPLE_FIELD.items(): out.append(f"| {k} | {', '.join(v)} (+ wisdom-and-learning) | {use[k]} |")
out+=["\n| Era | `history_phase` | Use as |","|---|---|---|"]
for k,(ph,note) in PEOPLE_PHASE.items(): out.append(f"| {k} | `{ph}` | {note.replace('company-history: ','')} |")
pp=sorted([r for r in rows if r["domain"]=="people" and r["login_screen_fit"]=="primary"],key=lambda r:(-r["quality_score"],-r["megapixels"]))
out.append(f"\n`login_screen_fit = primary` people portraits: **{len(pp)}** (clear portrait, score 7.5 or more, 1200 px or larger). Top ones:\n")
out+=["| Score | Person | Class | Orientation | File |","|---|---|---|---|---|"]
for r in pp[:30]: out.append(f"| {r['quality_score']:g} | {r['person']} | {r['class']} | {r['orientation']} | {L(r)} |")
out.append("\nFull list per person: `PEOPLE_GALLERY.md`.\n")
tc=[r for r in rows if r["domain"] in("conflict","mathematics","legal")]
out.append("\n## Conflict, mathematics and legal sets\n")
out.append(f"`assets/conflict/`, `assets/mathematics/` and `assets/legal/` hold **{len(tc)}** images (see `TOPICS_GALLERY.md`). Defaults: **conflict** maps to `risk-awareness-and-resilience` and `resilience-and-endurance` (crisis-simulation training, scenario-planning slides, change-management sequences; also `leadership-and-vision` for command and review scenes and `teamwork-and-community` for camps and logistics), **mathematics** to `wisdom-and-learning`, `innovation-and-curiosity` and `craftsmanship-and-quality` (precision instruments, models, calculators), and **legal** to `integrity-and-ethics` and `trust-and-stability` (code-of-conduct and governance pages, with `heritage-and-tradition` for founding documents and law-givers). Each theme maps to a company-history phase (`TOPIC_PHASE` in `tools/culture_tags.py`). These sets are not designated hazardous-terrain scenarios. Graphic casualty or execution subjects are tagged `sensitive-content` and noted in `culture_note`; Library of Congress items carry a no-known-restrictions rights statement rather than a CC0 dedication.\n")
out.append("\n## Christmas set\n\nHistorical images in `assets/christmas/` and original artwork in `assets/christmas_kit/` are seasonal: use them for year-end and holiday communications. The main values are `heritage-and-tradition`, `teamwork-and-community` and `creativity-and-arts`. Nativity and Saint Nicholas images carry a note that they are religious; pick the non-religious designs for a mixed audience. See `CHRISTMAS_KIT.md`.\n")
fin=[r for r in rows if r["domain"]=="finance"]
out.append(f"\n## Economics and finance set\n\n`assets/finance/` holds **{len(fin)}** images and `assets/finance_kit/` holds original SVG artwork (see `FINANCE_KIT.md`). Coins, notes and banking map to `trust-and-stability`; markets and trade to `growth-and-renewal`; insurance to `risk-awareness-and-resilience`; accounting to `integrity-and-ethics`; portraits to `leadership-and-vision`. Images on the slave trade or poll taxes are tagged `sensitive-content` and need context.\n")
sci=[r for r in rows if r["domain"]=="science_figures"]
out.append(f"\n## Scientific figure references\n\n`assets/science_figures/` holds **{len(sci)}** charts and diagrams from published articles (see `SCIENCE_FIGURES.md`). They map to `wisdom-and-learning` and `innovation-and-curiosity` and serve as design references for reports and training slides. Do not use them as login screens, always show the credit line, and do not present their data as your own.\n")
out.append("\n## AI and geometry sets\n\nHistorical images in `assets/ai/` and `assets/geometry/` and SVG artwork in `assets/ai_kit/` and `assets/geometry_kit/` map mainly to `innovation-and-curiosity`, with `transformation-and-change` for computing and robots and `wisdom-and-learning` for geometry. See `AI_GEOMETRY_KIT.md`.\n")
out.append("\n## Company-history narrative (Greek chronology)\n\nThe Greek set follows a founding-to-legacy arc that maps to a corporate-history sequence (`history_phase`):\n")
out+=["| Greek period | `history_phase` | Use as |","|---|---|---|"]
for k,(ph,note) in PHASE.items(): out.append(f"| {k} | `{ph}` | {note.replace('company-history: ','')} |")
out.append("\n## Top assets per value\n")
for v in VALUES:
    rs=sorted([r for r in rows if v in r["culture_values"].split(";")],key=lambda r:(-r["quality_score"],-r["megapixels"]))[:6]
    if not rs: continue
    out.append(f"\n**{v}**: "+"; ".join(f"{r['subject'].split(' (')[0][:48]} ({r['quality_score']:g})" for r in rs)+"\n")
open(R+"/CULTURE_USAGE.md","w",encoding="utf-8").write("\n".join(out)+"\n")
print("ok",len(prim),len(haz),len(mire))
