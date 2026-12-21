"""Scan Smithsonian Open Access metadata shards for sitters in people_registry (CC0 images only).
usage: si_scan.py shards_dir unit out.jsonl"""
import json, glob, sys, re, unicodedata
import people_registry as R
def norm(s): return re.sub(r"[^a-z ]","",unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower())
ALT={"Isaac Newton":["isaac newton"],"Benjamin Franklin":["benjamin franklin"],"Thomas Edison":["thomas alva edison","thomas a edison","thomas edison"],
"Alexander Graham Bell":["alexander graham bell"],"Lord Byron":["george gordon byron","lord byron"],"Mark Twain":["samuel langhorne clemens","mark twain","samuel clemens"],
"Marie Curie":["marie curie","marie sklodowska curie"],"Albert Einstein":["albert einstein"],"Charles Darwin":["charles darwin","charles robert darwin"],
"Walt Whitman":["walt whitman"],"Edgar Allan Poe":["edgar allan poe"],"Ludwig van Beethoven":["ludwig van beethoven"],"Johann Wolfgang von Goethe":["johann wolfgang von goethe","goethe"],
"Giuseppe Verdi":["giuseppe verdi"],"Franz Liszt":["franz liszt","ferenc liszt"],"Richard Wagner":["richard wagner"],"Johannes Brahms":["johannes brahms"],"Pyotr Tchaikovsky":["peter ilich tchaikovsky","pyotr tchaikovsky","peter tchaikovsky"],
"Louis Armstrong":["louis armstrong"],"Nikola Tesla":["nikola tesla"],"Michael Faraday":["michael faraday"],"Louis Pasteur":["louis pasteur"],"Charles Dickens":["charles dickens"],
"Oscar Wilde":["oscar wilde"],"Leo Tolstoy":["leo tolstoy","count leo tolstoy"],"Victor Hugo":["victor hugo"],"Rabindranath Tagore":["rabindranath tagore"],"Frédéric Chopin":["frederic chopin","fryderyk chopin"],
"Wolfgang Amadeus Mozart":["wolfgang amadeus mozart"],"Joseph Haydn":["joseph haydn","franz joseph haydn"],"Johann Sebastian Bach":["johann sebastian bach"],"George Frideric Handel":["george frideric handel","george frederick handel"],
"Max Planck":["max planck"],"Niels Bohr":["niels bohr"],"Ernest Rutherford":["ernest rutherford"],"Ada Lovelace":["ada lovelace","ada byron"],"Charles Babbage":["charles babbage"],"Alan Turing":["alan turing"],
"Joseph Priestley":["joseph priestley"],"Alexander von Humboldt":["alexander von humboldt"],"Lord Kelvin":["lord kelvin","william thomson"],"Joseph Lister":["joseph lister"]}
shards=sys.argv[1]; unit=sys.argv[2]; out=open(sys.argv[3],"w")
want={p:[norm(a) for a in ALT.get(p,[p])] for p in R.P if p not in ("Horace","Homer","Seneca","Ovid","Cicero","Virgil","Dante Alighieri")}
n=0
for fn in sorted(glob.glob(f"{shards}/{unit}_*.txt")):
    for l in open(fn):
        d=json.loads(l); c=d["content"]; dn=c.get("descriptiveNonRepeating",{})
        media=[m for m in dn.get("online_media",{}).get("media",[]) if m.get("type")=="Images" and (m.get("usage") or {}).get("access")=="CC0"]
        if not media: continue
        names=[x["content"] for x in c.get("freetext",{}).get("name",[]) if x.get("label") in("Sitter","Subject","Person Depicted")] or [x["content"] for x in c.get("freetext",{}).get("name",[])]
        title=d.get("title","")
        hay=norm(" ".join(names))+" | "+norm(title)
        hit=[p for p,al in want.items() if any(a in hay for a in al)]
        if not hit: continue
        ft=c.get("freetext",{})
        rec={"person":hit[0],"id":d["id"],"title":title,"url":d.get("content",{}).get("descriptiveNonRepeating",{}).get("record_link") or d.get("url"),
             "media":media[0]["content"],"names":names[:4],"date":[x["content"] for x in ft.get("date",[])][:1],"type":[x["content"] for x in ft.get("objectType",[])][:1],
             "medium":[x["content"] for x in ft.get("physicalDescription",[]) if x.get("label")=="Medium"][:1],"credit":[x["content"] for x in ft.get("creditLine",[])][:1],
             "artist":[x["content"] for x in ft.get("name",[]) if x.get("label") in("Artist","Photographer","Engraver","Lithographer","Sculptor","Painter")][:2]}
        out.write(json.dumps(rec,ensure_ascii=False)+"\n"); n+=1
print("matches",n)
