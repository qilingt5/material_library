"""Mood boards, the "one detective, every movement" sheet, detective.json and DETECTIVE_KIT.md.
usage: detective_moods.py fontcache    (run after detective_kit.py, sisyphus_render.js with KIT=detective_kit, and sisyphus_series.mjs; boards use CC0, public-domain and no-known-restrictions images already in the library)"""
import json, os, re, collections
import sisyphus_moods as SM
from sisyphus_moods import M, A, ROOT, rows, find, ratio, lum, board, sheet, name_of
OUT=SM.OUT=A+"/detective_kit"; SM.BG,SM.ACCENT="#12161F","#F4BB4E"; os.makedirs(OUT+"/boards",exist_ok=True)
MOODS=[
M("gaslight-and-fog","Gaslight and fog","The city holds its breath. Every lamp is a small room with no walls.",
 [("Lamp yellow","#F4BB4E"),("Sulphur fog","#B9AB74"),("Wet slate","#4A5560"),("Coal smoke","#2A2F33"),("Iron black","#12161F")],
 ["One warm lamp per frame. Everything beyond it is a guess.","Fog lifts the shadows: nothing distant is fully black.","Wet stones carry the light to the bottom edge."],
 "Damp wool, horse breath, coal dust, brass worn smooth by gloves.",
 ["somebody has been standing here","footsteps, then none","the fog kept his secret until nine","a cab with no number","the lamp saw everything","mind the third step","quiet for a Tuesday","follow the warm light home"],
 [("The lamplighter","Every evening the lamplighter counts the lamps. Tonight there is one more than yesterday.","Long street of small yellow halos, the last one slightly too tall."),
  ("Wrong cab","Two strangers wave for the same cab, give the same address, and stop talking.","Cab interior, two gloved hands on one door handle, fog at the glass."),
  ("Night bus, same street","The old street today. A courier's phone lights the fog exactly as the gas once did.","Blue phone glow against sodium yellow, modern coat, Victorian railings.")],
 ["art/impressionism/met_337702_","detective/night-and-clues/si_saam_Pond_in_the_Fog","detective/london-streets/met_Hansom_Cab_4129"]),
M("the-sitting-room","The sitting room","Clutter with a system. A fire, a problem, and nobody in a hurry.",
 [("Ember","#D9683A"),("Tobacco","#6E4524"),("Oxblood","#5A1F1C"),("Old paper","#EFE3C6"),("Bottle green","#22382F")],
 ["Firelight from low on one side; the far wall falls away into red-brown.","A second, cooler light at the window tells the hour.","Let glass, brass and spectacles catch the only highlights."],
 "Velvet rubbed bald, pipe ash, violin rosin, a stack of newspapers used as a table.",
 ["do sit down, you've walked from the station","the chair already knows you","tea first, then the impossible","don't move the papers; that is the filing system","begin at the beginning, then tell me what you left out","the violin means he's close","three pipes and a window","leave the door; she's coming back"],
 [("The client chair","The room is told from the chair's point of view. It can judge a liar by weight.","Low camera, worn arms of the chair, a nervous hand, blurred fire."),
  ("Flatmate wanted","Two strangers share rent. One keeps odd hours. The other starts keeping notes.","Two mugs, one table, a wall of pinned receipts, morning light."),
  ("The landlady solves it","She has carried the tea up through eleven cases. This one she solves on the stairs.","Staircase from below, tray in hand, a raised eyebrow.")],
 ["detective/tools-and-objects/si_chndm_Strawberry_Thief","detective/holmes-and-doyle/loc_William_Gillette_in_Sherlock_Holmes_the_lamp","detective/tools-and-objects/met_Violin.jpg"]),
M("the-moor","The moor","Too much sky, one bad path, and something that is not the wind.",
 [("Moon milk","#DDE3D6"),("Peat","#2B2620"),("Heather dusk","#6F5A78"),("Bog green","#4C5A3E"),("Marsh light","#9FD8B0")],
 ["Moon behind cloud: broad, weak, from above and behind.","Put the lantern far away and very small.","Silhouettes first; give away a detail only when someone steps closer."],
 "Wet granite, bracken, boots pulled out of mud, a rope going slack.",
 ["stay on the path","that was not a dog","the light on the hill has moved","we count the ponies at night","the ground is not all ground","it only howls when it's happy","keep the lantern low","somebody is living up there"],
 [("The surveyor's dog","A map office finds a path on the moor that only one dog has ever walked. They send the dog.","Aerial line of paw prints across an unmarked map."),
  ("Signal","For a week someone answers the lighthouse from the wrong side of the moor.","Two tiny lights at opposite edges of a very wide dark frame."),
  ("The hound's day off","Out of costume, the terrible hound sleeps in front of a baker's oven.","Huge black dog, flour, a cat using it as a sofa.")],
 ["art/romanticism/met_438417_","art/old-masters/met_437190_","detective/night-and-clues/si_saam_Brooding_Mystery"]),
M("the-country-house","The country house","Everyone was at dinner. Everyone is charming. Somebody has moved the clock.",
 [("Champagne","#EBD9A8"),("Peacock","#1F6A6B"),("Lipstick","#A32638"),("Ivory","#F6EFE0"),("Black tie","#17171C")],
 ["Even, flattering, expensive light, with one lamp switched off.","Mirrors and doorways: show who can see whom.","Bright garden outside, cool hall inside."],
 "Piano lacquer, cut crystal, gravel under tyres, gloves with one button gone.",
 ["nobody leaves before breakfast","the soup was perfectly ordinary","I heard it at ten past, or I was told I did","what a lovely room to lie in","the butler is insulted","count the spoons, then the guests","she only plays the piano when nervous","there were nine at the table"],
 [("Eleven alibis","Eleven guests give eleven perfect alibis. The twelfth has none and is therefore trusted.","Long table seen from above, twelve plates, one untouched."),
  ("Escape weekend","An office team books a murder-mystery weekend. The actor playing the victim does not turn up. The team is delighted.","Bright drawing room, name badges, one empty chalk outline."),
  ("The understudy","The famous detective is ill, so their young assistant puts on the hat and hopes.","Hat slightly too large, very good posture, hall mirror.")],
 ["detective/detectives-and-rogues/si_npg_Minnie","detective/tools-and-objects/si_nmaahc_Opera","detective/tools-and-objects/si_chndm_Multiplex"]),
M("after-midnight","After midnight","The private eye's hours: rain, blinds, one lamp, a story with a hole in it.",
 [("Neon red","#E5484D"),("Lamp green","#1F6B4A"),("Rain blue","#33506E"),("Cigarette paper","#E9E2D0"),("Ink","#0D1119")],
 ["Hard light through slats. Faces get half of it.","One colour of neon per scene.","Let black fill at least half the frame."],
 "Rain on glass, carbon paper, cold coffee, a hat brim still dripping.",
 ["she paid in advance; that was the first clue","the rain knew my name","the lift stopped at a floor we don't have","two sugars, no witnesses","I closed the case; it opened again","every clock in town told a different story","the neon had one letter left","I don't do divorces, or Mondays"],
 [("Lost property","The private eye only takes cases about lost umbrellas. It is always about more than the umbrella.","A hundred umbrellas hanging in green lamplight, one still wet."),
  ("Night desk","A hotel night porter keeps a ledger of what guests say in lifts.","Red carpet, brass lift gate, open ledger, a pencil on a string."),
  ("The last honest neon","A sign repairer notices that the broken letters in town spell something.","Row of dark signs, a few red letters lit, figure on a ladder.")],
 ["detective/night-and-clues/si_saam_Bright_Light","detective/night-and-clues/si_saam_Lower_New_York","detective/mystery-on-stage-and-screen/si_nmaahc_Poster_for_Dark"]),
M("the-evidence-table","The evidence table","Cool, clean, patient. Nothing is a clue until it has a label.",
 [("Bench white","#F1F3EE"),("Glass blue","#A9C9D6"),("Brass","#B98A3A"),("Reagent violet","#7B4B8C"),("Slide ink","#20242E")],
 ["Flat daylight from a north window.","Shoot straight down, with space around every object.","One coloured liquid is enough."],
 "Glass, brass, blotting paper, thread, a label tied on with string.",
 ["observe, then guess","left boot only","label it before you love it","the dust disagrees","exhibit seven is still warm","measure it again","nothing is ordinary under a lens","write down what isn't there"],
 [("Exhibit A to Z","A museum of solved cases shows only the smallest object from each one.","Grid of tiny things on white, long shadows, neat labels."),
  ("Kitchen forensics","Two children investigate the missing cake with flour, tape and great seriousness.","Counter seen from above, tiny footprints, magnifying glass, crumbs."),
  ("The wrong fingerprint","A perfect print turns up at three scenes. It belongs to the person who makes the ink pads.","Ink pad, five black ovals, a sixth in red.")],
 ["detective/tools-and-objects/si_chndm_Magnifying","detective/tools-and-objects/met_Self_Portrait","detective/notices-and-records/met_Tableau"]),
M("the-agency","The agency","Real detectives, real paperwork: badges, card files, train timetables and a good pair of boots.",
 [("Sepia","#A9825A"),("Card stock","#E8D9B5"),("Telegraph blue","#36546E"),("Stamp red","#B23A2E"),("Boot black","#1C1916")],
 ["Studio window light, plain backdrop, eyes sharp.","Daylight on paper: even, honest, slightly yellow.","Keep period photographs in their mounts; the mount is part of the story."],
 "Card index, rubber stamps, tent canvas, train smoke, a brass badge pinned inside a coat.",
 ["file it under unlikely","travelling as a salesman of combs","the reward is in gold","he sat for his photograph; that was the mistake","keep the ticket stub","one eye open","she was the best shadow in Chicago","write it down before dinner"],
 [("Card 57883","A clerk who has never left the filing room solves a train robbery by index card.","Endless drawers, one pulled out, a single lamp."),
  ("The disguise trunk","An agent opens a trunk of disguises and cannot remember which one is their own coat.","Open trunk, moustaches on a card, mirror, three hats."),
  ("Ace","A pilot comes home and takes a job finding stolen payrolls. The clue is easiest to see from the air.","Biplane shadow crossing a railway line.")],
 ["detective/detectives-and-rogues/si_npg_Allan_Pinkerton","detective/mystery-on-stage-and-screen/si_nmaahc_Poster_for_The_Flying","detective/notices-and-records/si_npm_Wanted"]),
]
TIMELINE=[
("1841","Edgar Allan Poe publishes \"The Murders in the Rue Morgue\" in Graham's Magazine, generally called the first modern detective story.","https://www.nps.gov/articles/poe-detectivefiction.htm"),
("1856","Kate Warne joins Allan Pinkerton's agency in Chicago; she is widely described as the first female detective in the United States.","https://www.nps.gov/foth/learn/historyculture/kate-warne-private-detective.htm"),
("1868","Wilkie Collins publishes *The Moonstone*.","https://en.wikipedia.org/wiki/The_Moonstone"),
("1880s","Alphonse Bertillon's measuring system and standard front-and-profile photographs are taken up by the Paris police (sources give 1882 or 1883).","https://www.nlm.nih.gov/exhibition/visibleproofs/galleries/biographies/bertillon.html"),
("1887","Sherlock Holmes and Dr Watson first appear, in *A Study in Scarlet*.","https://en.wikipedia.org/wiki/A_Study_in_Scarlet"),
("1892","Francis Galton's *Finger Prints* sorts patterns into arches, loops and whorls.","https://tsapps.nist.gov/trainingtool/FundamentalAFISSearching/PatternClassification.html"),
("1900","William Gillette plays the lead in his four-act drama *Sherlock Holmes*. Four of its posters are in this collection.","https://www.loc.gov/item/2014636693/"),
("1901","Edward Henry founds the Metropolitan Police Fingerprint Bureau. His classification was developed with Azizul Haque and Hem Chandra Bose.","https://en.wikipedia.org/wiki/Henry_Classification_System"),
("1926","Norman Studios releases *The Flying Ace*, with an all-Black cast and a railroad detective as its hero. The poster, a lobby card and a handbill are in this collection.","https://nmaahc.si.edu/object/nmaahc_2013.118.33"),
("2023","The last Holmes stories enter the public domain in the United States on 1 January.","https://en.wikipedia.org/wiki/The_Case-Book_of_Sherlock_Holmes"),
]
BOOK_OR_LATER=[
("The deerstalker","Drawn by Sidney Paget for the Strand Magazine from 1891. The text of \"The Boscombe Valley Mystery\" only says \"long grey travelling-cloak and close-fitting cloth cap\". It is country wear: put him in a top hat for town.","https://en.wikipedia.org/wiki/Sidney_Paget"),
("The curved pipe","Credited to the actor William Gillette's stage Holmes. His posters are [in this collection](#sherlock-holmes-and-his-author). The kit has the curved calabash, a long clay and a straight briar, so you can choose.","https://en.wikipedia.org/wiki/Sherlock_Holmes_(play)"),
("\"Elementary, my dear Watson\"","Not in any of Conan Doyle's stories, so it is not used here. He does say \"Elementary\" on its own, in \"The Crooked Man\".","https://quoteinvestigator.com/2016/07/14/watson/"),
("The slipper, the jack-knife and the V.R.","All in \"The Musgrave Ritual\": tobacco in the toe end of a Persian slipper, unanswered letters fixed to the mantelpiece with a jack-knife, and a patriotic V. R. shot into the wall.","https://www.gutenberg.org/ebooks/834"),
("The dancing men","Conan Doyle's cipher story uses flags to mark the ends of words, and only 18 symbols appear in it. This kit's 26-letter alphabet is our own drawing and will not decode the story.","https://en.wikipedia.org/wiki/The_Adventure_of_the_Dancing_Men"),
("The falls","Holmes and Moriarty at the Reichenbach Falls, \"The Final Problem\", 1893. He returned in \"The Empty House\", 1903.","https://en.wikipedia.org/wiki/The_Final_Problem"),
]
def main():
    kit=json.load(open(OUT+"/kit.json")); ser=json.load(open(OUT+"/series/series.json")); ser=[r for r in ser if re.match(r"\d\d-",r["file"])]; sheet(ser,"ONE DETECTIVE, MANY HANDS","one-detective-many-hands"); K="assets/detective_kit/"; by=collections.defaultdict(list); [by[r["type"]].append(r) for r in kit]
    for m in MOODS:
        refs=[find(p) for p in m.pop("refs")]; assert all(r["license"] in("CC0 1.0","Public domain") or r["license"].startswith("No known restrictions") for r in refs); board(m,refs)
        best=max(((a["hex"],b["hex"]) for a in m["palette"] for b in m["palette"]),key=lambda p:(ratio(*p),lum(p[0])<lum(p[1]))); m["readable_text_pair"]=dict(text=best[0],background=best[1],contrast=round(ratio(*best),1)); m["board"]=f"boards/{m['slug']}.jpg"
        m["references"]=[dict(file=r["file"],title=name_of(r),artist=r.get("artist") or r.get("author") or "",license=r["license"],source=r.get("source_page","")) for r in refs]
    art=[r for r in rows.values() if r["file"].startswith("detective/")]; strip=lambda s: s.replace("*","")
    json.dump(dict(casebook=[dict(plate=r["file"],title=r["description"],first_published=r["first_published"],caption=r["text"],note=r["note"]) for r in by["casebook"]],timeline=[dict(year=a,event=strip(b),source=c) for a,b,c in TIMELINE],book_or_later=[dict(item=strip(a),note=strip(b),source=c) for a,b,c in BOOK_OR_LATER],moods=MOODS,one_detective=ser),open(OUT+"/detective.json","w"),indent=1,ensure_ascii=False)
    n=collections.Counter(r["type"] for r in kit); esc=lambda s: s.replace("&","&amp;").replace('"',"&quot;")
    g=lambda items,cols,w: "<table>"+"".join("<tr>"+"".join(f'<td align="center" width="{100//cols}%"><img src="{src}" width="{w}" alt="{alt}"><br><sub>{cap}</sub></td>' for src,alt,cap in items[i:i+cols])+"</tr>" for i in range(0,len(items),cols))+"</table>\n"
    webp=lambda R,w,cols: g([(K+r["webp"],esc(r["description"]),esc(r["description"])) for r in R],cols,w); groups=list(dict.fromkeys(r["group"] for r in by["elements"]))
    md=["# Detective collection\n",f"Sherlock Holmes, the private eye, the country house and the evidence board. Original artwork: {n['casebook']} casebook plates, {n['elements']} transparent elements, a 26-letter stick-figure cipher, {n['scenes']//2} backgrounds (desktop and mobile), {n['posters']} posters, {n['patterns']} seamless patterns, {n['loops']} animated loops, one portrait in {len(ser)} art-historical looks, and {len(MOODS)} mood boards with palettes, phrases and scene ideas"+(f". Plus {len(art)} sourced historical images, from the posters of the 1900 *Sherlock Holmes* play to Pinkerton photographs and police records" if art else "")+".\n",
     f"Everything in [`{K}`]({K}) was drawn for this library. Every design is an SVG with a WebP export beside it. [`kit.json`]({K}kit.json) lists every file; [`detective.json`]({K}detective.json) holds the casebook, timeline and moods as data.\n",f"![Baker Street with drifting fog]({K}loops/lamp-in-the-fog.webp)\n",
     "## Pick by need\n","| You need | Start with |\n|---|---|","| A login or title background | [backgrounds](#backgrounds): `baker-street-fog`, `night-express` and `the-trail` leave one side calm for a form |",f"| A loading or search animation | [`searching-lens.svg`]({K}loops/searching-lens.svg) or [`follow-the-footprints.svg`]({K}loops/follow-the-footprints.svg), both transparent |",
     "| An evidence board of your own | [elements](#elements): blank photo, index card, note and scrap, plus pins, string, tags and stamps |",f"| Something under a magnifying glass | [`magnifier-ring.svg`]({K}elements/magnifier-ring.svg): the ring is empty, so place it over your own picture |",f"| A puzzle | the [cipher](#the-cipher), with [`cipher.json`]({K}cipher/cipher.json) for code |",f"| A notice to fill in | [`reward-notice.svg`]({K}posters/reward-notice.svg) |","| Words, colours, a tone | [mood boards](#mood-boards) |\n",
     "## The casebook\n","Twelve Holmes cases by first publication date, one plate each. **Captions give away endings.**\n",g([(K+r["webp"],esc(r["description"]),f"<b>{esc(r['description'])}</b>, {r['first_published']}<br>{esc(r['text'])}<br><i>{esc(r['note'])}</i>") for r in by["casebook"]],3,260),
     "## Backgrounds\n","Desktop 1920 x 1080 with the art mostly on the right; each also has a 1080 x 1920 mobile version (`--mobile`).\n",webp([r for r in by["scenes"] if r["form"]=="desktop"],400,2),
     "## Loops\n","SVG loops repeat without a jump and need no script. The WebP copies are smaller previews.\n",webp(by["loops"],400,2),"## Posters\n",webp(by["posters"],200,4),
     "## The cipher\n",f"Twenty-six small figures, one per letter, each as its own file (`a.svg`) and with a flag (`a-end.svg`). Write without spaces. The last letter of every word carries a flag, except in the last word.\n",f"![The cipher alphabet]({K}{by['cipher'][0]['webp']})\n",
     "## Elements\n","Transparent, 1000 x 1000.\n"]
    for x in groups: md+=[f"### {x[0].upper()+x[1:]}\n",webp([r for r in by["elements"] if r["group"]==x],130,6)]
    md+=["## Patterns\n",webp(by["patterns"],200,3),"## One detective, many hands\n",f"One portrait ([`00-base.svg`]({K}series/00-base.svg)) passed through {len(ser)} of this library's own [filters](filters/README.md). These are looks made by code, not historical works. Single images are in [`series/`]({K}series).\n",f"![One detective in {len(ser)} looks]({K}series/one-detective-many-hands.webp)\n"]
    if art:
        md+=["## Historical images\n","Images from the Smithsonian, The Met and the Cleveland Museum of Art are CC0. Those from the Library of Congress carry its statement \"no known restrictions on publication\"; that is the Library's finding, not a licence. Every one of them is dated before 1931. Source and date are under each picture, and also in the [catalog](CATALOG.md) and [`ATTRIBUTION.md`](assets/ATTRIBUTION.md). Police photographs and wanted notices show real people: use them as history. The film advertising of the 1920s and 1930s uses the wording of its time.\n"]
        C=dict([("holmes-and-doyle","Sherlock Holmes and his author"),("detectives-and-rogues","Detectives, spies and rogues"),("notices-and-records","Notices and records"),("tools-and-objects","Tools and objects"),("london-streets","London streets"),("mystery-on-stage-and-screen","Mystery on stage and screen"),("night-and-clues","Night and clues")])
        for c in list(C)+sorted({r["category"] for r in art}-set(C)):
            R=sorted((r for r in art if r["category"]==c),key=lambda r:-float(r["quality_score"]))
            if R: md+=[f"### {C.get(c,c)}\n",g([("assets/"+r["file"],esc(name_of(r)),f"<b>{esc(name_of(r))}</b><br>{esc(r.get('artist') or r.get('author') or 'Unidentified maker')}, {esc(r.get('date_text') or 'undated')}<br><a href=\"{r['source_page']}\">source</a>, {r['license']}") for r in R],4,200)]
    md+=["## Mood boards\n","| Mood | Feel |\n|---|---|"]+[f"| [{m['title']}](#{re.sub('[^a-z -]','',m['title'].lower()).replace(' ','-')}) | {m['mood']} |" for m in MOODS]
    for m in MOODS:
        q=m["readable_text_pair"]; md+=[f"\n### {m['title']}\n",m["mood"]+"\n",f"![{m['title']} mood board]({K}{m['board']})\n","**Palette:** "+", ".join(f"{c['name']} `{c['hex']}`" for c in m["palette"])+f". Most readable text pair: `{q['text']}` on `{q['background']}` ({q['contrast']}:1).\n","**Light:** "+" ".join(m["lighting"])+"\n",f"**Textures:** {m['textures']}\n","**Phrases:** "+" / ".join(m["phrases"])+"\n"]+[f"- **{s['title']}.** {s['concept']} *Visual:* {s['visual']}" for s in m["scenes"]]+["\n**Pictured:** "+"; ".join(f"[{r['title']}](assets/{r['file']}) ({r['artist']})" for r in m["references"])]
    md+=["\n## A short history\n","| Year | What happened |\n|---|---|"]+[f"| [{a}]({c}) | {b} |" for a,b,c in TIMELINE]
    md+=["\n## In the books, or added later\n"]+[f"- **[{a}]({c}).** {b}" for a,b,c in BOOK_OR_LATER]
    md+=["\n## Using Holmes\n","- **Copyright:** all of Conan Doyle's Holmes stories are in the public domain in the United States [since 1 January 2023](https://en.wikipedia.org/wiki/The_Case-Book_of_Sherlock_Holmes). Later films, television series, games and pastiches are not: their plots, costumes and actors belong to other people. Nothing here is based on them, and no figure is a likeness of an actor.","- **Quotations:** the lines on the posters were checked against the Project Gutenberg texts of [*The Adventures*](https://www.gutenberg.org/ebooks/1661), [*The Sign of the Four*](https://www.gutenberg.org/ebooks/2097), [*The Memoirs*](https://www.gutenberg.org/ebooks/834) and [*The Return*](https://www.gutenberg.org/ebooks/108).","- **Before you name a product after him:** we did not check trademarks. This is general information, not legal advice.","- **Everything else is invented here:** the fingerprints were grown by a program and belong to nobody, the newspaper, telegram, ransom note and film poster are fictional, and so are the young detective, the private eye, the street boy and all phrases and scene ideas in the mood boards. The *Know your prints* poster leaves out percentages because we could not confirm any.",
     "\n## Rebuild\n","```bash\npython3 tools/detective_prints.py\npython3 tools/detective_kit.py fonts/\nKIT=detective_kit node tools/sisyphus_render.js\npython3 tools/detective_kit.py fonts/ base > base.svg && node tools/sisyphus_series.mjs base.svg assets/detective_kit/series 1000\npython3 tools/detective_moods.py fonts/\n```\n","`fonts/` is any folder for the font cache. Lettering is converted to outlines from open-licence Google Fonts. The fingerprint step also needs numpy and contourpy."]
    open(ROOT+"/DETECTIVE_KIT.md","w",encoding="utf-8").write("\n".join(md)+"\n"); print(len(MOODS),"moods",sum(len(m["phrases"]) for m in MOODS),"phrases",len(ser),"looks",len(art),"images")
if __name__=="__main__": main()
