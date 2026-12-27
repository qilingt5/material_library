"""Romantic-theme reference kit: ROMANCE_KIT.md, assets/romance_kit/romance.json and one mood board per mood.
usage: romance_kit.py fontcache    (mood boards are composed from CC0 / public-domain images already in the library)"""
import sys, os, re, json, io, requests
from PIL import Image, ImageDraw, ImageFont, ImageOps
ROOT="/home/user/material_library"; A=ROOT+"/assets"; OUT=A+"/romance_kit"; FC=sys.argv[1]
os.makedirs(FC,exist_ok=True); os.makedirs(OUT+"/boards",exist_ok=True)
def font(name,fam,size):
    p=f"{FC}/{name}.ttf"
    if not os.path.exists(p):
        css=requests.get("https://fonts.googleapis.com/css2?family="+fam,timeout=60).text
        open(p,"wb").write(requests.get(re.search(r"url\((https://[^)]+\.ttf)\)",css).group(1),timeout=60).content)
    return ImageFont.truetype(p,size)
def M(slug,title,feel,palette,light,texture,phrases,scenes,refs):
    return dict(slug=slug,title=title,mood=feel,palette=[dict(name=n,hex=h) for n,h in palette],
        lighting=light,textures=texture,phrases=phrases,scenes=[dict(title=a,concept=b,visual=c) for a,b,c in scenes],refs=refs)
AR="art/"
MOODS=[
M("moonlit","Moonlit devotion","Quiet, steady affection. Two people who do not need to fill the silence.",
 [("Midnight","#0E1A3A"),("Deep water","#1F3A68"),("Moon silver","#C9D3E0"),("Lamp gold","#E8B54A"),("Slate violet","#5A5478")],
 ["One cool key from high and behind, soft enough to keep faces readable.","Small warm points (windows, lamps) reflected in water, under 10% of the frame.","Lift the shadows to blue rather than black."],
 "Rippled water, damp stone, wool coats, breath in cold air.",
 ["the hour that belongs to two","silver on the water","we walked until the lamps gave up","your shoulder, my whole horizon","nothing to say and all night to say it","the tide keeps our secret","a moon we agreed to share","stay one more bridge","quiet enough to hear you smile","the long way home, on purpose"],
 [("The last ferry","They miss the last ferry on purpose, though each pretends it was an accident. The next one is at dawn.","Low horizon, two small figures, lamp reflections drawn out in long vertical strokes."),
  ("Same sky","Two people in different cities agree to look up at the same time each night. One evening a message arrives early: 'Look left.'","Split frame: matching moon, different rooftops; cool on both sides, one warm window each."),
  ("The astronomer's mistake","An amateur stargazer keeps inventing celestial events so a neighbour will come back to the roof. The neighbour has checked the almanac.","Silhouettes against a deep blue gradient, a single red torch for reading star charts.")],
 [AR+"post-impressionism/commons_Van_Gogh_Starry_Night_Over_the_Rhone.jpg",AR+"romanticism/met_438417_Two_Men_Contemplating_the_Moon.jpg",AR+"romanticism/met_439343_Copenhagen_Harbor_by_Moonlight.jpg"]),
M("garden","Garden in bloom","New love: open, bright, a little clumsy.",
 [("Petal blush","#F2C4C9"),("Poppy","#D9483B"),("Fresh leaf","#6F9A5A"),("Cream","#FBF3E4"),("Sea blue","#6FA3C7")],
 ["Late-morning sun, diffused through leaves for dappled light.","Bounce from pale paths or linen fills faces without flattening them.","Keep highlights warm and shadows green-blue."],
 "Loose petals, grass stains, sun-warmed terracotta, cotton, pollen in the air.",
 ["you arrived like a second spring","pollen on your sleeve","the roses were only an excuse","bloom first, explain later","I planted this hoping you'd ask","a whole afternoon, unpruned","sweet as the last strawberry","we grew toward each other","your laugh through the hedge","something is taking root"],
 [("Seed packet","Someone leaves an unlabelled seed packet on the shared allotment gate. Two plot holders tend the mystery plant all summer.","Close-ups of hands and soil, then a wide shot when it finally flowers."),
  ("The wrong bouquet","A florist's apprentice delivers confession flowers to the wrong door. The recipient writes back.","Saturated blooms against a plain painted door; the paper tag sharp in the foreground."),
  ("Painting day","One sets up an easel to paint the garden; the other keeps standing in the view and is eventually painted in.","Broken brushwork, high-key colour, the figure in pale clothing among red flowers.")],
 [AR+"impressionism/si_saam_ld1_1643381040022_1643381046625_0_In_the_Garden_Celia_Thaxter_in_Her_Garde",AR+"post-impressionism/met_436534_Roses.jpg",AR+"impressionism/si_saam_ld1_1643381040022_1643381046621_0_Thaxter_s_Garden.jpg"]),
M("rain","Rain and shelter","Closeness forced by weather: one umbrella, a doorway, nowhere to be.",
 [("Storm indigo","#233A5E"),("Rain slate","#6E7F91"),("Wet paper","#D9D5C8"),("Umbrella red","#B8433A"),("Window amber","#E0A458")],
 ["Flat overcast key; let one saturated object carry the colour.","Backlight the rain so it reads as fine bright lines.","At night, wet pavement doubles every warm light."],
 "Streaked glass, soaked cuffs, paper bags, the smell of wet stone, drumming on tin.",
 ["half an umbrella is enough","the rain chose for us","your coat smells of weather","let it pour a little longer","two cups, one window","we ran and then we didn't","puddles full of streetlight","stay until it eases","I hoped it wouldn't","drenched and delighted"],
 [("Borrowed umbrella","A stranger lends an umbrella and names a café for its return. It hasn't rained since, but they keep meeting.","One red umbrella in a slate-blue crowd."),
  ("Power cut","The storm takes out the lights in the laundrette. Two regulars finally talk, lit by a phone torch.","Deep shadow, one hard warm source, round machine windows behind."),
  ("Forecast","A radio weather presenter begins hiding messages in the forecast for one listener.","Night interior, dial glow, rain sheeting across the studio window.")],
 [AR+"ukiyo-e/met_36461_Sudden_Shower_over_Shin_hashi_Bridge_and_Atake_hashi_Atake_no_y_dachi_.jpg",AR+"ukiyo-e/met_36531_Night_Rain_at_Karasaki",AR+"impressionism/si_nmaa_ld1_1643390182193_1643390184116_0_Nocturne_Black_and_Red"]),
M("golden-hour","Golden hour","Warmth with an ending in sight: the best part of a day, noticed together.",
 [("Honey","#E9A13B"),("Apricot","#F3B98A"),("Burnt umber","#5B3A24"),("Olive shade","#6B6B3A"),("Faded sky","#A9BFC4")],
 ["Sun 10 degrees or less above the horizon, from the side or behind.","Rim light on hair and shoulders; expose for the sky for silhouettes.","Long shadows as leading lines toward the pair."],
 "Dry grass, dust in the light, old brick still warm, linen rolled to the elbow.",
 ["gold on everything, mostly you","the day saved its best for last","our shadows got there first","linger is a verb we practise","the light will not wait, so don't","warm as a kept promise","just until the sun is down","you, in the colour of apricots","an ordinary evening I'd keep","slow down, it's now"],
 [("The last shift","Two orchard pickers work the final row of the season, stretching it out so neither has to say goodbye yet.","Ladders, crates, figures rim-lit between the trees."),
  ("Milestone","A couple photograph the same field on the same evening each year. This year the frame has a third shadow: a dog, or a pram.","Fixed composition repeated; only the figures and foliage change."),
  ("Directions","A lost cyclist asks a gardener the way and is given a very long, very scenic route that happens to pass the gardener's porch.","Winding road, low sun, dust trail glowing behind the wheels.")],
 [AR+"american-landscape-and-realism/met_11230_Evening_at_Medfield_Massachusetts.jpg",AR+"old-masters/met_437191_Landscape_at_Sunset.jpg",AR+"ukiyo-e/met_37319_Viewing_the_Sunset_over_Ry_goku_Bridge"]),
M("lamplight","Lamplight and letters","Intimacy at a distance: what people say when they have time to choose the words.",
 [("Candle flame","#F6C56B"),("Old parchment","#E8D8B4"),("Wine","#6E1F2E"),("Walnut","#3A261C"),("Night ink","#14141C")],
 ["A single low warm source (about 1900 K) close to the subject.","Fast falloff: let the room disappear.","A faint cool window edge separates a figure from the dark."],
 "Deckled paper, wax seals, ink on fingers, pressed flowers, a ticking clock.",
 ["written and rewritten by one small flame","I kept the envelope too","your handwriting leans toward me","read it once, then slowly","ink where courage failed","the postscript said everything","wax still warm","distance is only paper thick","I left the lamp on","yours, and I mean it"],
 [("Marginalia","Two readers of the same library book answer each other in pencil across several months.","Extreme close-up of pages; two different hands; one dried violet as a bookmark."),
  ("Unsent","Moving house, someone finds a drawer of their own unsent letters, and the person they were for is carrying boxes downstairs.","One lamp on the floor among cartons, paper catching the light."),
  ("The translator","Hired to translate old love letters, a translator and the family's archivist argue over one word for weeks.","Desk seen from above, overlapping pages, two cups, lamplight pooled in the centre.")],
 [AR+"old-masters/met_437880_Young_Woman_with_a_Lute.jpg",AR+"old-masters/met_436839_The_Penitent_Magdalen.jpg"]),
M("water","Summer on the water","Playful, easy company with room to drift.",
 [("Lagoon","#2F9BA6"),("Sail white","#F6F4EC"),("Coral","#EE7D62"),("Deck wood","#B98A5A"),("Navy stripe","#1D3557")],
 ["High open sun with strong reflected fill from the water.","Moving caustic patterns on faces and hulls.","Crisp edges, clean whites, a few hard sparkles."],
 "Rope, striped canvas, salt on skin, straw hats, oars knocking.",
 ["no map, good company","you row, I'll be charming","the shore can wait","sunburnt and unbothered","drifting counts as going","salt on your smile","we took the slow boat","lean, and the whole world tips","an afternoon with no edges","anchor here"],
 [("One oar","They lose an oar in the middle of the lake and discover how much there is to talk about.","High viewpoint, small boat, wide band of turquoise around it."),
  ("The rival boatmen","Two hire-boat owners on opposite banks compete for customers and meet, by agreement, in the middle every evening.","Mirrored jetties, contrasting paint colours, one shared lantern."),
  ("Postcard painter","A vendor paints tiny views on the quay; a daily visitor buys one each morning until the postcards assemble into a map of a walk.","Grid of small paintings that resolves into one wide scene.")],
 [AR+"impressionism/met_436947_Boating.jpg",AR+"ukiyo-e/met_36517_Yodogawa.jpg",AR+"ukiyo-e/met_36515_Cherry_Blossoms_at_Arashiyama"]),
M("winter","Winter warmth","Comfort against the cold: sharing gloves, soup and silence.",
 [("Snow","#EEF2F6"),("Blue shadow","#8FA8C4"),("Pine","#264D45"),("Scarf red","#B23A48"),("Hearth","#E3944A")],
 ["Soft white overcast outdoors with blue-leaning shadows.","Warm interior spill onto snow as the single accent.","Let falling snow catch the backlight."],
 "Knit, steam, frosted glass, crunching paths, cold noses, mugs held in both hands.",
 ["your hands, then the tea","snow hushes everything but this","one scarf, two necks","come in, you're freezing","footprints side by side","the kettle knows you're here","I saved you the warm side","winter is better borrowed","red cheeks, honest words","thaw me slowly"],
 [("Skate hire","The last two pairs of skates don't match. Neither wearer can stay upright alone.","Wide pond, many small figures, one wobbling pair in red."),
  ("Snowed in","A bakery closes early in a storm with the night baker and the morning delivery driver inside.","Fogged windows, oven glow, flour in the air."),
  ("Lantern walk","Each winter a village walks with paper lanterns. Someone trims theirs a particular way so it can be found.","String of warm dots across blue snow; one star-shaped.")],
 ["christmas/winter-scenes/met_10590_Skating_on_the_Wissahickon.jpg",AR+"ukiyo-e/met_44981_Snow_on_the_Sumida_River"]),
M("longing","Longing and distance","Bittersweet: absence, waiting, the hope of a return.",
 [("Charcoal","#1B1D22"),("Sea grey","#48535C"),("Faded rose","#A8707A"),("Pale moon","#D8D6C4"),("Deep crimson","#7A1F2B")],
 ["Low-key, mostly shadow; one distant light source.","Place the figure small, or leave their space empty.","Desaturate all but one remembered object."],
 "Salt wind, an empty chair, folded ticket stubs, a coat still on its hook.",
 ["I still set out two","the sea between is patient","your chair keeps its shape","some lights stay on for a reason","the song skips where you stood","not goodbye, just very far","I speak your name to the dark","waiting is a kind of loving","the tide returns; I have checked","come home by any road"],
 [("Harbour lamp","A lighthouse keeper's partner lights a second small lamp in the cottage window, visible only from the returning boat.","Vast dark sea, one tiny warm square."),
  ("Platform seven","Someone meets the same train every month. The station clock is slow and nobody fixes it, out of kindness.","Muted platform, steam, one crimson scarf."),
  ("Voice notes","Two people on opposite time zones leave messages the other hears at breakfast. One morning there is only the sound of a doorbell.","Kitchen in grey dawn light, phone screen glow, a door off-frame.")],
 [AR+"american-landscape-and-realism/met_11127_Moonlight_Wood_Island_Light.jpg",AR+"symbolism/si_saam_ld1_1643381040022_1643381054056_1_Moonlight.jpg",AR+"impressionism/met_337702_Nocturne_Nocturne_The_Thames_at_Battersea.jpg"]),
]
rows={r["file"]:r for r in json.load(open(A+"/catalog.json"))}
def find(prefix):
    if prefix in rows: return rows[prefix]
    stem=prefix[:-4] if prefix.endswith(".jpg") else prefix
    hit=sorted(k for k in rows if k.startswith(stem[:70]))
    assert len(hit)==1,(prefix,hit); return rows[hit[0]]
def lum(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]; c=[x/12.92 if x<=0.03928 else ((x+0.055)/1.055)**2.4 for x in c]
    return 0.2126*c[0]+0.7152*c[1]+0.0722*c[2]
def ratio(a,b): x,y=sorted((lum(a),lum(b)),reverse=True); return (x+0.05)/(y+0.05)
def board(m,refs):
    W,H,P=1600,1000,24; S=Image.new("RGB",(W,H),"#141216"); d=ImageDraw.Draw(S)
    d.text((P,16),m["title"],font=font("serif","Playfair+Display:wght@700",54),fill="#F4EDE4")
    small=font("caps","Cormorant+Garamond:wght@600",30); d.text((P,88),m["mood"],font=small,fill="#BFB4A8")
    n=len(refs); ims=[Image.open(f"{A}/{r['file']}").convert("RGB") for r in refs]
    aspect=[im.width/im.height for im in ims]; top,bh=140,660; avail=W-P*(n+1)
    h=min(bh,int(avail/sum(aspect))); x=(W-(sum(int(h*a) for a in aspect)+P*(n-1)))//2
    for im,a in zip(ims,aspect):
        w=int(h*a); S.paste(im.resize((w,h),Image.LANCZOS),(x,top+(bh-h)//2)); x+=w+P
    cw=(W-2*P)//5
    for i,c in enumerate(m["palette"]):
        x=P+i*cw; d.rectangle([x,830,x+cw-8,940],fill=c["hex"])
        d.text((x,948),f"{c['name']}  {c['hex']}",font=font("caps","Cormorant+Garamond:wght@600",26),fill="#E6DDD2")
    S.save(f"{OUT}/boards/{m['slug']}.jpg",quality=84,optimize=True)
md=["# Romance theme kit\n",
"Reference material for creative writing and design: eight moods, each with a palette, lighting ideas, textures, short phrases, scene concepts and a mood board. The phrases and scenes were written for this project. The same content is in `assets/romance_kit/romance.json`.\n",
"| Mood | Feel |\n|---|---|"]+[f"| [{m['title']}](#{m['title'].lower().replace(' ','-')}) | {m['mood']} |" for m in MOODS]
credits=[]
for m in MOODS:
    refs=[find(p) for p in m.pop("refs")]
    for r in refs: assert r["license"] in("CC0 1.0","Public domain"),(r["file"],r["license"])
    board(m,refs)
    best=max(((a["hex"],b["hex"]) for a in m["palette"] for b in m["palette"]),key=lambda p:(ratio(*p),lum(p[0])<lum(p[1])))
    m["readable_text_pair"]=dict(text=best[0],background=best[1],contrast=round(ratio(*best),1))
    m["references"]=[dict(file=r["file"],artist=r.get("artist") or r.get("author") or "",license=r["license"],source=r.get("source_page","")) for r in refs]
    m["board"]=f"boards/{m['slug']}.jpg"
    md+=[f"\n## {m['title']}\n",m["mood"]+"\n",f"![{m['title']} mood board](assets/romance_kit/{m['board']})\n",
      "**Palette:** "+", ".join(f"{c['name']} `{c['hex']}`" for c in m["palette"])+f". Most readable text pair: `{best[0]}` on `{best[1]}` ({ratio(*best):.1f}:1).\n",
      "**Lighting**\n"]+[f"- {x}" for x in m["lighting"]]+[f"\n**Textures and details:** {m['textures']}\n","**Phrases**\n"]+[f"- {x}" for x in m["phrases"]]+["\n**Scene concepts**\n"]
    md+=[f"- **{s['title']}.** {s['concept']} *Visual:* {s['visual']}" for s in m["scenes"]]
    md+=["\n**Mood references:** "+"; ".join(f"[{os.path.basename(r['file'])[:44]}](assets/{r['file']}) ({r['artist']})" for r in m["references"])]
md+=["\n## Mixing and using\n","- **Combine** one mood's palette with another's scene to shift the tone: rain scenes in the golden-hour palette read as hopeful.",
"- **Text:** use the listed readable pair for body copy and the other colours as accents.",
"- **Reference images** are CC0 or public domain. *The Penitent Magdalen* is included for its candlelight only; its subject is religious penitence and it shows a skull."]
open(ROOT+"/ROMANCE_KIT.md","w").write("\n".join(md)+"\n")
json.dump(MOODS,open(OUT+"/romance.json","w"),indent=1,ensure_ascii=False)
print(len(MOODS),"moods",sum(len(m["phrases"]) for m in MOODS),"phrases",sum(len(m["scenes"]) for m in MOODS),"scenes")
