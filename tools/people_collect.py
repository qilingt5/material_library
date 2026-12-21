"""Fetch Met object records for the probed people and keep those whose title/maker names the person.
usage: people_collect.py probe.json out.jsonl"""
import json, re, sys, os
import met
SKIP={"Cantor","Turing","Harvey","Bell","Halley","Planck","Hawking","Wagner","Racine","Boyle","Lister","Mendel","Orpheus","Strauss","Mahler","Koch","Maxwell","Edison","Franklin","Fermat","Herschel","Kepler","Ptolemy","Handel"}
KEEP_EXTRA={"Franklin":"Benjamin Franklin","Edison":"Thomas Edison","Handel":"Handel","Kepler":"Johannes Kepler","Ptolemy":"Ptolemy","Mendel":"Gregor Mendel","Maxwell":"James Clerk Maxwell","Herschel":"William Herschel","Strauss":"Johann Strauss","Mahler":"Gustav Mahler","Wagner":"Richard Wagner","Racine":"Jean Racine","Lister":"Joseph Lister","Koch":"Robert Koch","Boyle":"Robert Boyle","Halley":"Edmond Halley","Planck":"Max Planck","Harvey":"William Harvey","Bell":"Alexander Graham Bell","Hawking":"Stephen Hawking","Turing":"Alan Turing","Cantor":"Georg Cantor","Fermat":"Pierre de Fermat"}
probe=json.load(open(sys.argv[1])); out=sys.argv[2]
have={}
if os.path.exists(out):
    for l in open(out): r=json.loads(l); have[r["objectID"]]=r
f=open(out,"a")
def rx(n):
    last=n.split()[-1]
    return re.compile(r"\b"+re.escape(last)+r"\b",re.I)
n_new=0
for name,v in probe.items():
    if v["total"]==0: continue
    if name in SKIP and name not in KEEP_EXTRA: continue
    if name in SKIP and v["total"]>=100: continue   # capped = keyword noise
    pat=rx(KEEP_EXTRA.get(name,name))
    for oid in v["ids"]:
        if oid in have:
            if name not in have[oid]["_people"]: pass
            continue
        o=met.obj(oid)
        if not o: continue
        hay=" ".join([o.get("title") or "",o.get("artistDisplayName") or "",o.get("tags") and " ".join(t["term"] for t in o["tags"]) or ""])
        if not pat.search(hay): continue
        o["_people"]=[name]; o["_field"]=v["field"]
        have[oid]=o; f.write(json.dumps(o,ensure_ascii=False)+"\n"); f.flush(); n_new+=1
    print(name,v["total"],"kept so far",n_new,flush=True)
