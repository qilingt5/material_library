"""Mood boards, the "same hill" sheet, sisyphus.json and SISYPHUS_KIT.md.
usage: sisyphus_moods.py fontcache    (run after sisyphus_kit.py, sisyphus_render.js and sisyphus_series.mjs; boards use CC0 / public-domain images already in the library)"""
import sys, os, re, json, collections, requests
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=ROOT+"/assets"; OUT=A+"/sisyphus_kit"; FC=sys.argv[1]; os.makedirs(FC,exist_ok=True); os.makedirs(OUT+"/boards",exist_ok=True)
def font(name,fam,size):
    p=f"{FC}/{name}.ttf"
    if not os.path.exists(p):
        css=requests.get("https://fonts.googleapis.com/css2?family="+fam,timeout=60).text; open(p,"wb").write(requests.get(re.search(r"url\((https://[^)]+\.ttf)\)",css).group(1),timeout=60).content)
    return ImageFont.truetype(p,size)
caps=lambda s: font("caps","Cinzel:wght@600",s); body=lambda s: font("body","EB+Garamond:wght@500",s)
def M(slug,title,feel,palette,light,texture,phrases,scenes,refs): return dict(slug=slug,title=title,mood=feel,palette=[dict(name=n,hex=h) for n,h in palette],lighting=light,textures=texture,phrases=phrases,scenes=[dict(title=a,concept=b,visual=c) for a,b,c in scenes],refs=refs)
MOODS=[
M("the-climb","The climb","Plain effort. No audience, no finish line in view, one good step after another.",
 [("Limestone","#E9DFC4"),("Dry clay","#C98A5C"),("Pine shade","#4F6B4A"),("Mountain blue","#6F93A8"),("Boot leather","#3E2A1E")],
 ["Hard side light, mid-morning, so every ridge and tendon has an edge.","Keep the summit slightly brighter than the figure; the eye should climb.","Dust in the air catches light behind the stone."],
 "Grit under the palm, chalk, rope burn, dry grass, sweat drying in wind.",
 ["one more, then one more","the hill has no opinion of me","shoulder first, thinking later","today's stone, today's weather","I know this gradient by heart","slow is a speed","lean in","further than yesterday looks the same as yesterday"],
 [("Night class","A cleaner studies one page a night in the stairwell of the university they clean. The stairs are numbered in pencil.","Stairwell seen from below, one lit landing far up, small figure with a book."),
  ("The surveyor","Someone is paid to measure the hill every year. It is growing, by exactly one stone's width.","Tripod, chalk marks, long slope, tiny pusher in the distance."),
  ("Allotment","A gardener clears the same bed of stones each spring. Frost brings up new ones each winter. The wall they build with them is now very fine.","Dry-stone wall in low sun, wheelbarrow, one round stone set apart.")],
 ["art/american-landscape-and-realism/met_10154_","art/post-impressionism/met_435878_","art/post-impressionism/met_459116_"]),
M("almost-there","Almost there","The last three steps before the top, every time as if it were the first.",
 [("Summit gold","#F4C65A"),("First light","#F7DFC0"),("Red slope","#A8432A"),("High sky","#2F6F9F"),("Cloud","#F4F1E6")],
 ["Sun just behind the crest: rim light on stone and forearms.","Let the peak burn out slightly; hope overexposes.","Shadow stays cool and blue below the waist."],
 "Thin air, warm rock on the sunny side, frost on the other, a pulse in the ears.",
 ["close enough to see over","don't look at it, look at the ground","this is the one","the top is smaller than I remembered","hold still, world","nearly is a place; I have lived there","breathe in at the edge","the view, for half a second"],
 [("Draft nineteen","A novelist finishes the last sentence at dawn, reads page one, and picks up a pencil.","Desk by a window, stack of paper rim-lit, sunrise the same colour as the lamp."),
  ("World record","A domino builder has one tile left to place. The cat has entered the room.","Low camera along a curving line of tiles; soft paw shape at the frame edge."),
  ("The view","For half a second at the top he sees the sea. Every day he collects one more detail of it.","Over-the-shoulder crest, thin bright line of water beyond.")],
 ["art/american-landscape-and-realism/met_10158_","art/ukiyo-e/met_36490_"]),
M("the-shameless-stone","The shameless stone","The slip. Loud, fast, a little comic, and completely indifferent to you.",
 [("Lava","#D8431F"),("Ash","#5B5550"),("Foam","#EFEDE4"),("Prussian blue","#1E4A73"),("Basalt","#1D1D21")],
 ["Backlit debris; freeze it sharp and let the stone blur.","Flash of hot colour low in the frame, darkness above.","Tilt the horizon a few degrees with the fall."],
 "Gravel skitter, torn turf, a boom you feel in the ribs, then birdsong.",
 ["there it goes","gravity sends its regards","the stone was never on my side","all that way, all at once","it rolls like it's late for something","well. that's that. again.","listen to it enjoy itself","down is also a direction"],
 [("Deploy on Friday","A small team ships at 4:58 pm. At 4:59 the graph starts to slope.","Dark office, one monitor glow, a line chart shaped like the hill."),
  ("The potter","A shelf gives way. Forty bowls, one unbroken. She drinks her tea from it.","Shards in window light, single whole bowl, steam."),
  ("From the stone's side","The stone narrates. It has always loved the way down and has never understood the man.","Rolling point of view: sky, grass, sky, grass.")],
 ["art/ukiyo-e/met_39799_","art/romanticism/met_438159_","art/ukiyo-e/met_36493_"]),
M("the-walk-down","The walk down","The work is over for now. Empty hands, evening light, time to notice things.",
 [("Wheat","#E3B65B"),("Dusk rose","#C98FA0"),("Lilac hill","#7C6C97"),("Worn leather","#7A5236"),("Evening cream","#F6E3B8")],
 ["Sun low and in front of the walker, long shadow uphill behind.","Lower contrast than the climb; let the edges soften.","One warm highlight on the hands."],
 "Loose shoelaces, crickets, warm stubble, a jacket over one shoulder.",
 ["hands free","the stone can wait; it's good at it","this part is mine","notice the thyme","nobody timed the walk","I've named every bend","lighter than I went up","home by the long side of the hill"],
 [("Last bus","A night nurse walks two stops further than needed, every morning, to have them.","Empty street, pink sky, uniform under a big coat."),
  ("Field guide","Over ten thousand descents he has catalogued the plants of the underworld. There are nine. He is fond of six.","Pressed grasses on a flat stone, charcoal labels."),
  ("Shift change","Two pushers on neighbouring hills meet halfway down each evening and never mention the stones.","Two silhouettes, a low wall, one shared orange.")],
 ["art/american-landscape-and-realism/met_11145_","art/realism/met_437097_","art/post-impressionism/met_436533_"]),
M("the-night-shift","The night shift","Below the world: still water, old rules, one lamp. Not frightening, just very quiet.",
 [("Styx","#10182E"),("Moonwater","#4C6A8F"),("Bone","#E4DAC2"),("Lamp oil","#D9973B"),("Asphodel","#A7A6C4")],
 ["Moon or a single lamp, never both at full strength.","Reflections do half the lighting.","Keep faces readable against black by rimming them in cool blue."],
 "Damp stone, oar drip, cold iron, wax, pale flowers that do not smell.",
 ["the ferryman knows my name","no clocks down here, only the hill","even the dead look up at the noise","a lamp, a stone, a long account","the queen has heard this one before","rust on the chain, none on the memory","somewhere above it is spring","quiet enough to hear moss"],
 [("The clerk","The office of the dead has one form for people who come back. It has been used once and is kept framed.","Ledger, lamp, endless pigeonholes, a gap where one file is missing."),
  ("Ferry strike","For as long as Death sits in chains, the ferryman has nothing to do. He learns to fish.","Still black river, boat, line in the water, cobweb on the oar."),
  ("Persephone's commute","Twice a year she passes the hill. They exchange one word each time. It is becoming a conversation.","Torch-lit path, pale robe, the pusher pausing, seen from behind.")],
 ["art/american-landscape-and-realism/met_11127_","art/romanticism/met_441769_","greek/06_classical/vases/met_254179_"]),
M("the-trickster","The trickster","The man before the stone: quick, charming, sure he can talk his way out of anything.",
 [("Gloss black","#17110D"),("Attic clay","#D9824A"),("Wine red","#8A241C"),("Bronze","#8C6A34"),("Silver coin","#C9CCD0")],
 ["Warm firelight from below: conspiracies are lit from the table.","Glints on metal and eyes; keep the rest matte.","Let one hand stay in shadow."],
 "Coin edges, wax seals, bronze gone green, olive oil, a smile held a second too long.",
 ["ask me what I saw","everything has a price; mine is water","after you, Death","a loophole with good manners","I only need one day","never bet against the king of Corinth","the trick is to sound offended","I'll come straight back"],
 [("The escape room","A designer of unbeatable locks is asked to demonstrate one, and talks the examiner into trying it first.","Workbench, brass mechanism, two chairs, one now occupied."),
  ("Terms and conditions","A con artist wins eternal life in a contract and reads the footnotes a century later.","Endless scroll of tiny print across a marble floor."),
  ("Spring water","A dry hill town gets its fountain overnight. Only the mayor knows what was traded, and the fountain murmurs.","Fresh water over old stone at noon, everyone celebrating, one face turned away.")],
 ["greek/05_archaic/bronze/met_254824_","greek/05_archaic/vases/met_255098_","greek/06_classical/coins/met_330165_"]),
M("the-seat","The stone as a seat","Ovid's detail: when Orpheus sang, Sisyphus sat down on his rock. Rest, and perhaps more than rest.",
 [("Warm marble","#EFE7DA"),("Old bronze","#6E5A3A"),("Olive leaf","#7F8C55"),("Night blue","#22345F"),("Lyre gold","#D9A441")],
 ["Soft, frontal, almost flat: nothing needs proving.","A warm source near the music, cool night around it.","Give the resting figure the still centre of the frame."],
 "Sun-warm stone, plucked strings, slack hands, a held breath let go.",
 ["sit; it isn't going anywhere","for one song, no hill","it makes a decent chair","I have a rock and an afternoon","rest is not the opposite of the work","play the slow one again","maybe this was always a bench","content, which surprised everyone"],
 [("Bench dedication","The city replaces a boulder with a bench. People keep asking for the boulder back.","Park at noon, round pale mark on the grass where the stone was."),
  ("Encore","A busker plays on the corner of the worst hill in town. Cyclists begin to plan their rest there.","Steep street, bicycles leaned in a row, one open violin case."),
  ("The interview","A journalist finally asks him whether he is unhappy. He thinks about it all the way down, and answers at the bottom.","Two people sitting on one large stone, notebook closed.")],
 ["greek/08_roman_greece/bronze/met_250955_","greek/08_roman_greece/sculpture/met_248473_","greek/09_reception/prints_drawings/met_354611_"]),
]
ANCIENT=[
("Homer, *Iliad* 6.153","Names Sisyphus of Ephyra, son of Aeolus, craftiest of men. Homer gives no crime.","https://www.perseus.tufts.edu/hopper/text?doc=Hom.+Il.+6.153"),
("Homer, *Odyssey* 11.593-600","The oldest description of the punishment: Odysseus sees him push, sees the stone turn back at the crest, sees sweat and dust.","https://www.greek-language.gr/digitalResources/ancient_greek/library/browse.html?page=87&text_id=133"),
("Theognis 702-712","Sisyphus came back from Hades by cleverness, winning over Persephone with words.",""),
("Pherecydes, fragment 119","The fullest early version: he tells Asopus who took Aegina; Zeus sends Death; he binds Death; Ares frees Death; he tells Merope to skip the rites, returns to scold her, stays, and dies old.",""),
("Ovid, *Metamorphoses* 10.44","While Orpheus sings in the underworld, Sisyphus sits on his stone.","https://cal.byu.edu/macfarlane/OGCMA/SisyphusANCIENT_Ovid.htm"),
("Lucretius 3.995-1002","Reads the myth as a picture of political ambition: always seeking office, always beaten back.","https://cal.byu.edu/macfarlane/OGCMA/SisyphusANCIENT_Lucretius.htm"),
("Apollodorus, *Library* 1.9.3","Short handbook version: punished for telling Asopus about Aegina.","https://www.perseus.tufts.edu/hopper/text?doc=Apollod.+1.9.3"),
("Pausanias 2.5.1","The spring on Acrocorinth was the river god's payment for the information.","https://www.perseus.tufts.edu/hopper/text?doc=Paus.+2.5.1"),
]
READINGS=[
("Persistence","Doing the work again tomorrow. The usual reading on posters; use it for training, craft, recovery and maintenance.","the-climb, once-more, endless-slope"),
("Futility","Work that undoes itself. Good for satire about meetings, inboxes and paperwork.","blueprint, net-work-zero, visit-the-hill"),
("Defiance","Albert Camus' 1942 essay *Le Mythe de Sisyphe* turns to the walk back down, when Sisyphus knows his fate and is stronger than it, and closes by asking us to picture him happy.","the-walk-down, the-walk-down-is-yours"),
("Cunning and its price","The first half of the story, usually left out: a clever king who cheated Death twice.","story panels 1-9, the-trickster"),
("Ambition","Lucretius' reading: chasing power that never stays won.","red-wedge, again"),
("Rest","Ovid's pause: music stops the stone.","orpheus-pause, for-one-song, the-seat"),
]
LANDMARKS=[
("Bucci Painter, Attic black-figure amphora, Munich","Danaids fill the leaking jar while Sisyphus pushes. Photos on Commons are CC BY-SA.","https://commons.wikimedia.org/wiki/File:Bucci_Painter_-_ABV_316_7_-_the_Danaids_and_Sisyphos_in_the_underworld_-_Herakles_and_Kerberos_-_M%C3%BCnchen_AS_1493_-_01.jpg"),
("Acheloos Painter, Attic black-figure amphora, Munich","Sisyphus between Persephone and Hades. Photos on Commons are CC BY-SA.","https://commons.wikimedia.org/wiki/File:Acheloos_Painter_-_ABV_383_12_-_Sisyphos_with_Persephone_and_Hades_-_M%C3%BCnchen_AS_1549_-_01.jpg"),
("Metope from Foce del Sele, Paestum, mid-6th c. BCE","Stone relief: a winged demon hangs on his back as he pushes. Photos on Commons are CC BY-SA.","https://commons.wikimedia.org/wiki/File:Metopa_Paestum_02.JPG"),
]
rows={r["file"]:r for r in json.load(open(A+"/catalog.json"))}
def find(prefix): hit=sorted(k for k in rows if k.startswith(prefix)); assert len(hit)==1,(prefix,hit); return rows[hit[0]]
BG,ACCENT="#17110D","#D9824A"
name_of=lambda r: r.get("commons_title") or r.get("subject") or os.path.basename(r["file"])
def lum(h): c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; c=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in c]; return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def ratio(a,b): x,y=sorted((lum(a),lum(b)),reverse=True); return (x+0.05)/(y+0.05)
def board(m,refs):
    W,H,P=1600,1000,24; S=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(S); d.text((P,18),m["title"].upper(),font=caps(46),fill=ACCENT); d.text((P,84),m["mood"],font=body(29),fill="#E4DAC2")
    ims=[Image.open(f"{A}/{r['file']}").convert("RGB") for r in refs]; asp=[i.width/i.height for i in ims]; top,bh=140,660; h=min(bh,int((W-P*(len(ims)+1))/sum(asp))); x=(W-(sum(int(h*a) for a in asp)+P*(len(ims)-1)))//2
    for im,a in zip(ims,asp): w=int(h*a); S.paste(im.resize((w,h),Image.LANCZOS),(x,top+(bh-h)//2)); x+=w+P
    cw=(W-2*P)//5
    for i,c in enumerate(m["palette"]): x=P+i*cw; d.rectangle([x,830,x+cw-8,940],fill=c["hex"],outline="#4a3c30"); d.text((x,948),f"{c['name']}  {c['hex']}",font=body(25),fill="#E4DAC2")
    S.save(f"{OUT}/boards/{m['slug']}.jpg",quality=84,optimize=True)
def sheet(ser,title="THE SAME HILL",out="the-same-hill"):
    C,T,P=6,372,20; R=-(-len(ser)//C); W=C*(T+P)+P; H=190+R*(T+74)+20; S=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(S); d.text((W/2,92),title,font=caps(92),fill=ACCENT,anchor="mm")
    for i,r in enumerate(ser):
        x,y=P+i%C*(T+P),180+i//C*(T+74); S.paste(Image.open(f"{OUT}/series/{r['file']}").convert("RGB").resize((T,T),Image.LANCZOS),(x,y)); s=23
        while d.textlength(r["movement"],font=body(s))>T: s-=1
        d.text((x,y+T+4),r["movement"],font=body(s),fill="#F1E4CB"); s=20
        while d.textlength(r["period"],font=body(s))>T: s-=1
        d.text((x,y+T+33),r["period"],font=body(s),fill=ACCENT)
    S.save(f"{OUT}/series/{out}.webp",quality=86,method=6)
def main():
    kit=json.load(open(OUT+"/kit.json")); ser=json.load(open(OUT+"/series/series.json")); sheet(ser); K="assets/sisyphus_kit/"; by=collections.defaultdict(list); [by[r["type"]].append(r) for r in kit]
    for m in MOODS:
        refs=[find(p) for p in m.pop("refs")]; assert all(r["license"] in("CC0 1.0","Public domain") for r in refs); board(m,refs)
        best=max(((a["hex"],b["hex"]) for a in m["palette"] for b in m["palette"]),key=lambda p:(ratio(*p),lum(p[0])<lum(p[1]))); m["readable_text_pair"]=dict(text=best[0],background=best[1],contrast=round(ratio(*best),1)); m["board"]=f"boards/{m['slug']}.jpg"
        m["references"]=[dict(file=r["file"],title=name_of(r),artist=r.get("artist") or r.get("author") or "",license=r["license"],source=r.get("source_page","")) for r in refs]
    art=[r for r in rows.values() if r["file"].startswith("sisyphus/")]
    strip=lambda s: s.replace("*","")
    json.dump(dict(story=[dict(panel=r["file"],title=r["description"],text=r["text"],ancient_source=r["ancient_source"]) for r in by["story"]],ancient_sources=[dict(work=strip(a),says=b,link=c) for a,b,c in ANCIENT],readings=[dict(theme=a,meaning=strip(b),use=c) for a,b,c in READINGS],landmark_artworks=[dict(work=strip(a),note=b,link=c) for a,b,c in LANDMARKS],moods=MOODS,same_hill=ser),open(OUT+"/sisyphus.json","w"),indent=1,ensure_ascii=False)
    n=collections.Counter(r["type"] for r in kit); g=lambda items,cols,w: "<table>"+"".join("<tr>"+"".join(f'<td align="center" width="{100//cols}%"><img src="{src}" width="{w}" alt="{alt}"><br><sub>{cap}</sub></td>' for src,alt,cap in items[i:i+cols])+"</tr>" for i in range(0,len(items),cols))+"</table>\n"; esc=lambda s: s.replace("&","&amp;").replace('"',"&quot;")
    webp=lambda t,w,cols,form=None: g([(K+r["webp"],esc(r["description"]),esc(r["description"])) for r in by[t] if form is None or r["form"]==form],cols,w)
    md=["# Sisyphus collection\n","The king who tricked Death, and the stone that will not stay up. This collection tells the whole story, not just the hill: "+f"{n['story']} story panels, {n['elements']} transparent elements, {n['scenes']//2} backgrounds (desktop and mobile), {n['posters']} posters, {n['patterns']} seamless patterns, {n['loops']} animated loops, one picture in {len(ser)} art-historical looks, and {len(MOODS)} mood boards with palettes, phrases and scene ideas"+(f", plus {len(art)} sourced historical artworks" if art else "")+".\n",
     f"Everything in [`{K}`]({K}) is original artwork made for this library. Every design is an SVG with a WebP export beside it. [`kit.json`]({K}kit.json) lists every file; [`sisyphus.json`]({K}sisyphus.json) holds the story, sources and moods as data.\n",
     f"![The whole labour: climb, slip, fall and walk down]({K}loops/the-whole-labour.webp)\n","## Pick by need\n","| You need | Start with |\n|---|---|",
     f"| A login or title background | [scenes](#backgrounds): `dawn-ascent`, `attic-frieze` and `moon-boulder` leave one side calm for a form |",f"| A loading animation | [`loops/little-planet.svg`]({K}loops/little-planet.svg), transparent, 8 seconds |",f"| To tell the story | [story panels](#the-story) or the [one-page poster]({K}posters/the-story.webp) |",f"| Your own scene | [elements](#elements): put any object in front of `sisyphus-brace` or `sisyphus-press` |","| Words, colours, a tone | [mood boards](#mood-boards) |\n",
     "## The story\n","Black-figure panels with names in archaic Greek letters. Ancient authors disagree on details; the version here follows Pherecydes most closely, and each caption names its source.\n",
     g([(K+r["webp"],esc(r["description"]),f"<b>{i+1}. {esc(r['description'])}</b><br>{esc(r['text'])}<br><i>{esc(r['ancient_source'])}</i>") for i,r in enumerate(by["story"])],3,260),
     "## Backgrounds\n","Desktop 1920 x 1080 with the art on the right; every one also has a 1080 x 1920 mobile version (`--mobile`) with the art on top.\n",webp("scenes",400,2,"desktop"),
     "## Loops\n","SVG loops repeat without a jump and need no script. The WebP copies are smaller previews for places that do not play animated SVG.\n",webp("loops",400,2),
     "## Posters\n",webp("posters",200,4),"## The same hill\n",f"One picture ([`00-base.svg`]({K}series/00-base.svg)) passed through {len(ser)} of this library's own [filters](filters/README.md). These are looks made by code, not historical works. Single images are in [`series/`]({K}series).\n",f"![The same hill in {len(ser)} looks]({K}series/the-same-hill.webp)\n",
     "## Elements\n","Transparent, 1000 x 1000. Black-figure pieces suit light grounds; use `sisyphus-push-red-figure` on dark ones.\n",webp("elements",130,6),"## Patterns\n",webp("patterns",200,3)]
    if art:
        md+=["## Historical artworks\n","Open-licence images of Sisyphus from museums and archives. Source, date and licence for each are in the [catalog](CATALOG.md) and [`ATTRIBUTION.md`](assets/ATTRIBUTION.md).\n",g([("assets/"+r["file"],esc(name_of(r)),f"<b>{esc(name_of(r))}</b><br>{esc(r.get('artist') or r.get('author') or 'Unknown maker')}, {esc(r.get('date_text') or r.get('date') or 'undated')}<br><a href=\"{r['source_page']}\">source</a>, {r['license']}") for r in sorted(art,key=lambda r:r["file"])],3,260)]
    md+=["## Mood boards\n","| Mood | Feel |\n|---|---|"]+[f"| [{m['title']}](#{re.sub('[^a-z -]','',m['title'].lower()).replace(' ','-')}) | {m['mood']} |" for m in MOODS]
    for m in MOODS:
        q=m["readable_text_pair"]; md+=[f"\n### {m['title']}\n",m["mood"]+"\n",f"![{m['title']} mood board]({K}{m['board']})\n","**Palette:** "+", ".join(f"{c['name']} `{c['hex']}`" for c in m["palette"])+f". Most readable text pair: `{q['text']}` on `{q['background']}` ({q['contrast']}:1).\n","**Light:** "+" ".join(m["lighting"])+"\n",f"**Textures:** {m['textures']}\n","**Phrases:** "+" / ".join(m["phrases"])+"\n"]+[f"- **{s['title']}.** {s['concept']} *Visual:* {s['visual']}" for s in m["scenes"]]+["\n**Pictured:** "+"; ".join(f"[{r['title'] or os.path.basename(r['file'])}](assets/{r['file']}) ({r['artist']})" for r in m["references"])]
    md+=["\n## What the story can mean\n","| Reading | In short | Try |\n|---|---|---|"]+[f"| {a} | {b} | {c} |" for a,b,c in READINGS]
    md+=["\n## Ancient sources\n","| Source | What it says |\n|---|---|"]+[f"| {'['+a+']('+l+')' if l else a} | {b} |" for a,b,l in ANCIENT]
    md+=["\n## Also worth looking up\n","Tantalus, Charon, Orpheus and eight more stories are in [Twelve Greek myths](MYTHS_KIT.md).\n","Not in the library: this set only takes public-domain and CC0 files, and the open photos of these three are share-alike (CC BY-SA).\n"]+[f"- **[{a}]({c})**. {b}" for a,b,c in LANDMARKS]
    md+=["\n## Facts and invention\n","- **Our additions:** the idle ferryman in panel 5, the blueprint, the travel poster, the constellation (there is no such constellation), and all captions, phrases and scene ideas.","- **Variants:** some later versions have Hermes bring Sisyphus back by force (panel 9), or say Hades gave him leave to go. The English of Homer's lines is our own translation.","- **Camus:** *Le Mythe de Sisyphe* (1942) is still in copyright in the EU and elsewhere. This kit describes the essay and does not quote it; get permission before printing passages.",
     "\n## Rebuild\n","```bash\npython3 tools/sisyphus_kit.py fonts/\nnode tools/sisyphus_render.js\npython3 tools/sisyphus_kit.py fonts/ base > base.svg && node tools/sisyphus_series.mjs base.svg assets/sisyphus_kit/series 1000\npython3 tools/sisyphus_moods.py fonts/\n```\n","`fonts/` is any folder for the font cache. Lettering is converted to outlines from Cinzel, EB Garamond, GFS Neohellenic, JetBrains Mono and Oswald (SIL Open Font License). Needs Python with fontTools, Pillow and requests, and Node with Playwright."]
    open(ROOT+"/SISYPHUS_KIT.md","w",encoding="utf-8").write("\n".join(md)+"\n"); print(len(MOODS),"moods",sum(len(m["phrases"]) for m in MOODS),"phrases",len(ser),"looks",len(art),"artworks")
if __name__=="__main__": main()
